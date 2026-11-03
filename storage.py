"""Persistent runs/jobs, with SQLite locally or PostgreSQL/PostGIS in deployment."""
from contextlib import contextmanager
from datetime import datetime, timezone
from datetime import timedelta
from functools import lru_cache
import json
import os
from pathlib import Path
import sqlite3
from uuid import uuid4
from project_paths import DATA_DIR


def now():
    return datetime.now(timezone.utc).isoformat()


class RunRepository:
    def __init__(self, path=None, database_url=None):
        self.database_url = database_url
        self.path = Path(path or DATA_DIR / "geothink.sqlite3")
        self.postgres = bool(database_url)
        if not self.postgres:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            if self.postgres:
                db.execute("SELECT pg_advisory_xact_lock(4365841)")
                db.execute("CREATE EXTENSION IF NOT EXISTS postgis")
            db.execute("""CREATE TABLE IF NOT EXISTS analyses (
                run_id TEXT PRIMARY KEY, created TEXT NOT NULL, region TEXT NOT NULL,
                query TEXT NOT NULL, payload TEXT NOT NULL,
                west DOUBLE PRECISION, south DOUBLE PRECISION, east DOUBLE PRECISION, north DOUBLE PRECISION)""")
            db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY, created TEXT NOT NULL, updated TEXT NOT NULL,
                status TEXT NOT NULL, query TEXT NOT NULL, region TEXT NOT NULL,
                result TEXT, error TEXT, cancel_requested INTEGER NOT NULL DEFAULT 0)""")
            if self.postgres:
                db.execute("ALTER TABLE analyses ADD COLUMN IF NOT EXISTS footprint geometry(Polygon,4326)")
                db.execute("CREATE INDEX IF NOT EXISTS analyses_footprint_gist ON analyses USING GIST (footprint)")
            else:
                db.execute("CREATE INDEX IF NOT EXISTS analyses_bounds ON analyses(west, east, south, north)")

    @contextmanager
    def connection(self):
        if self.postgres:
            import psycopg
            from psycopg.rows import dict_row
            db = psycopg.connect(self.database_url, row_factory=dict_row, connect_timeout=10)
        else:
            db = sqlite3.connect(self.path, timeout=30)
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA journal_mode=WAL")
        try:
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def execute(self, db, sql, parameters=()):
        return db.execute(sql.replace("?", "%s") if self.postgres else sql, parameters)

    def save_analysis(self, result):
        import rasterio
        from rasterio.warp import transform_bounds
        with rasterio.open(result["outputs"]["final_output"]) as src:
            bounds = transform_bounds(src.crs, "EPSG:4326", *src.bounds, densify_pts=21)
        run_id = Path(result["outputs"]["output_dir"]).name
        with self.connection() as db:
            self.execute(db, """INSERT INTO analyses(run_id,created,region,query,payload,west,south,east,north)
                VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(run_id) DO UPDATE SET payload=excluded.payload""",
                (run_id, now(), result["region"], result["workflow"]["query"], json.dumps(result), *bounds))
            if self.postgres:
                self.execute(db, "UPDATE analyses SET footprint=ST_MakeEnvelope(?,?,?,?,4326) WHERE run_id=?", (*bounds, run_id))
        return run_id

    def analyses(self, bounds=None, limit=50):
        sql = "SELECT run_id,created,region,query,west,south,east,north FROM analyses"
        parameters = []
        if bounds:
            west, south, east, north = bounds
            if self.postgres:
                sql += " WHERE footprint && ST_MakeEnvelope(?,?,?,?,4326)"
                parameters.extend(bounds)
            else:
                sql += " WHERE east>=? AND west<=? AND north>=? AND south<=?"
                parameters.extend((west, east, south, north))
        parameters.append(min(200, max(1, int(limit))))
        with self.connection() as db:
            return [dict(row) for row in self.execute(db, sql + " ORDER BY created DESC LIMIT ?", parameters).fetchall()]

    def create_job(self, query, region):
        job_id = uuid4().hex
        with self.connection() as db:
            self.execute(db, "INSERT INTO jobs(job_id,created,updated,status,query,region) VALUES(?,?,?,?,?,?)",
                         (job_id, now(), now(), "queued", query, region))
        return job_id

    def job(self, job_id):
        with self.connection() as db:
            row = self.execute(db, "SELECT * FROM jobs WHERE job_id=?", (job_id,)).fetchone()
        if row is None:
            return None
        result = dict(row)
        if result["result"]:
            result["result"] = json.loads(result["result"])
        return result

    def jobs(self, limit=30):
        with self.connection() as db:
            rows = self.execute(db, "SELECT job_id,created,updated,status,query,region,error FROM jobs ORDER BY created DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

    def claim_job(self):
        with self.connection() as db:
            if not self.postgres:
                db.execute("BEGIN IMMEDIATE")
            sql = "SELECT * FROM jobs WHERE status='queued' ORDER BY created LIMIT 1"
            if self.postgres:
                sql += " FOR UPDATE SKIP LOCKED"
            row = db.execute(sql).fetchone()
            if row is None:
                return None
            self.execute(db, "UPDATE jobs SET status='running',updated=? WHERE job_id=?", (now(), row["job_id"]))
            return dict(row)

    def finish_job(self, job_id, status, result=None, error=None):
        if status not in {"succeeded", "failed", "cancelled", "interrupted"}:
            raise ValueError("Invalid terminal job status")
        with self.connection() as db:
            self.execute(db, "UPDATE jobs SET status=?,updated=?,result=?,error=? WHERE job_id=?",
                (status, now(), json.dumps(result) if result else None, error, job_id))

    def cancel_job(self, job_id):
        with self.connection() as db:
            self.execute(db, """UPDATE jobs SET cancel_requested=1,updated=?,
                status=CASE WHEN status='queued' THEN 'cancelled' ELSE status END
                WHERE job_id=? AND status IN ('queued','running')""", (now(), job_id))
        return self.job(job_id)

    def heartbeat(self, job_id):
        with self.connection() as db:
            self.execute(db, "UPDATE jobs SET updated=? WHERE job_id=? AND status='running'", (now(), job_id))

    def recover_stale_jobs(self, seconds=900):
        cutoff = (datetime.now(timezone.utc) - timedelta(seconds=seconds)).isoformat()
        with self.connection() as db:
            self.execute(db, """UPDATE jobs SET status='interrupted',error=?,updated=?
                WHERE status='running' AND updated<?""", ("Worker heartbeat expired; retry as a new job", now(), cutoff))


@lru_cache(maxsize=8)
def _repository(path, url):
    return RunRepository(path, url or None)


def get_repository():
    return _repository(os.getenv("GEOTHINK_DB_PATH", str(DATA_DIR / "geothink.sqlite3")), os.getenv("DATABASE_URL", ""))
