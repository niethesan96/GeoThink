"""Run the persistent GIS queue worker: python worker.py."""
from jobs import JobWorker

if __name__ == "__main__":
    worker = JobWorker()
    worker.start()
    try:
        worker.thread.join()
    except KeyboardInterrupt:
        worker.stop()
