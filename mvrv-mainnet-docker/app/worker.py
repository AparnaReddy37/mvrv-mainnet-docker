"""
Worker with APScheduler to run hourly + daily jobs.
"""
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from .common.logging import get_logger
from .jobs import run_hourly, run_daily
from .common.db import init_schema

log = get_logger("worker")

def main():
    init_schema()
    sched = BlockingScheduler(timezone="UTC")
    # Hourly: every hour at minute 0
    sched.add_job(run_hourly, trigger=CronTrigger(minute=0))
    # Daily: every day at 02:00 UTC
    sched.add_job(run_daily, trigger=CronTrigger(hour=2, minute=0))
    log.info("scheduler_started")
    sched.start()

if __name__ == "__main__":
    main()
