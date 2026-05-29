import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import SCHEDULE_MORNING, SCHEDULE_NIGHT, TIMEZONE
from app.pipeline import run_pipeline


logger = logging.getLogger(__name__)
_scheduler: BackgroundScheduler | None = None


def start_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler and _scheduler.running:
        return _scheduler

    _scheduler = BackgroundScheduler(timezone=TIMEZONE)
    _scheduler.add_job(
        run_pipeline,
        CronTrigger.from_crontab(_as_cron(SCHEDULE_MORNING), timezone=TIMEZONE),
        id="coleta_manha",
        replace_existing=True,
    )
    _scheduler.add_job(
        run_pipeline,
        CronTrigger.from_crontab(_as_cron(SCHEDULE_NIGHT), timezone=TIMEZONE),
        id="coleta_noite",
        replace_existing=True,
    )
    _scheduler.start()
    logger.info("APScheduler ativo: manha=%s noite=%s", SCHEDULE_MORNING, SCHEDULE_NIGHT)
    return _scheduler


def _as_cron(value: str) -> str:
    hour, minute = value.split(":")
    return f"{int(minute)} {int(hour)} * * *"
