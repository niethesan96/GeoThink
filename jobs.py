"""Durable queue with bounded local workers and cooperative cancellation."""
import asyncio
import os
from threading import Event, Lock, Thread
from storage import get_repository


class JobWorker:
    def __init__(self, repository=None, run=None):
        self.repository = repository or get_repository()
        self.run = run
        self.stop_event = Event()
        self.thread = None
        self.lock = Lock()

    def run_one(self):
        job = self.repository.claim_job()
        if job is None:
            return False

        def log(message):
            if self.stop_event.is_set():
                raise asyncio.CancelledError("Worker stopped between GIS operations")
            state = self.repository.job(job["job_id"])
            if state["cancel_requested"]:
                raise asyncio.CancelledError("Cancellation requested between GIS operations")
            self.repository.heartbeat(job["job_id"])

        try:
            if self.run is None:
                from agents import GeoThinkOrchestrator
                run = GeoThinkOrchestrator().run
            else:
                run = self.run
            result = asyncio.run(run(job["query"], job["region"], log_callback=log))
            state = self.repository.job(job["job_id"])
            self.repository.finish_job(job["job_id"], "cancelled" if state["cancel_requested"] else "succeeded", result)
        except asyncio.CancelledError as exc:
            self.repository.finish_job(job["job_id"], "interrupted" if self.stop_event.is_set() else "cancelled", error=str(exc))
        except Exception as exc:
            self.repository.finish_job(job["job_id"], "failed", error=str(exc))
        return True

    def _loop(self):
        while not self.stop_event.is_set():
            try:
                if not self.run_one():
                    self.stop_event.wait(1)
            except Exception:
                self.stop_event.wait(2)

    def start(self):
        with self.lock:
            if self.thread is None or not self.thread.is_alive():
                self.repository.recover_stale_jobs()
                self.stop_event.clear()
                self.thread = Thread(target=self._loop, daemon=True, name="geothink-jobs")
                self.thread.start()

    def stop(self):
        self.stop_event.set()


_worker = None


def start_worker():
    global _worker
    repository = get_repository()
    if _worker is None or _worker.repository is not repository:
        _worker = JobWorker(repository)
    _worker.start()
    return _worker


def submit_job(query, region):
    global _worker
    repository = get_repository()
    job_id = repository.create_job(query, region)
    if os.getenv("GEOTHINK_EMBEDDED_WORKER", "1") == "0":
        return repository.job(job_id)
    start_worker()
    return repository.job(job_id)
