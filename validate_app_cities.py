"""Exercise the UI analysis generator and map rendering under Windows encoding.

Run with PYTHONIOENCODING=cp1252:strict to reproduce the reported environment.
"""
import json
from pathlib import Path
import sys
import time

from app import run_geothink
from map_workbench import render_world_map
from validate_cities import inspect_result


def main():
    records = []
    cities = ["Mysuru", "Bengaluru", "Hyderabad", "Kochi", "Coimbatore",
              "Vijayawada", "Trichy", "Chennai"]
    report_path = Path(__file__).parent / "reports" / "app_city_validation.json"
    for city in cities:
        started = time.monotonic()
        row = {"city": city, "console_encoding": sys.stdout.encoding,
               "console_errors": sys.stdout.errors}
        try:
            final = None
            for event in run_geothink("Find flood-prone areas near rivers and drainage", city):
                final = event
            if not final or not final[2]:
                raise RuntimeError(final[1] if final else "No UI result")
            run_dir = Path(final[2]).parent
            result = json.loads((run_dir / "analysis.json").read_text(encoding="utf-8"))
            row.update(inspect_result(result))
            html, notes, maps = render_world_map(run_dir.name)
            row["map_rendered"] = bool(html and maps and all(Path(p).is_file() for p in maps))
            row["unicode_ui_log_preserved"] = "\u2713" in final[0]
            row["status"] = "passed" if row["passed"] and row["map_rendered"] and row["unicode_ui_log_preserved"] else "failed"
            row["output_dir"] = str(run_dir)
        except Exception as exc:
            row.update(status="failed", error=f"{type(exc).__name__}: {exc}")
        row["seconds"] = round(time.monotonic() - started, 2)
        records.append(row)
        report_path.write_text(json.dumps({"purpose": "App generator and map regression under legacy Windows console encoding; not flood accuracy", "runs": records}, indent=2), encoding="utf-8")
        print("APP_CITY_RESULT " + json.dumps(row), flush=True)
    return all(row["status"] == "passed" for row in records)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
