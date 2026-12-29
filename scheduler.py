from apscheduler.schedulers.blocking import BlockingScheduler

from ingest import run_ingestion

scheduler = BlockingScheduler()
scheduler.add_job(run_ingestion, "interval", hours=6)

if __name__ == "__main__":
    print("Scheduler started. Ingesting every 6 hours. Ctrl+C to stop.")
    run_ingestion()  # run once immediately
    scheduler.start()