"""
Hourly and daily jobs orchestrator.
"""
from datetime import timedelta
from sqlalchemy import text
from .common.db import SessionLocal
from .common.logging import get_logger
from .pipelines import compute_hourly, compute_daily

log = get_logger("jobs")

def run_hourly():
    log.info("hourly_job_start")
    compute_hourly()
    log.info("hourly_job_done")

def run_daily():
    log.info("daily_job_start")
    compute_daily()
    log.info("daily_job_done")
