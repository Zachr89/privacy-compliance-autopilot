from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import logging

from app.services.breach_monitor import check_breaches_for_all_users
from app.services.tos_monitor import check_tos_changes_for_all_users

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler()

def start_scheduler():
    """Initialize and start background tasks"""
    
    # Check for breaches every 6 hours
    scheduler.add_job(
        check_breaches_for_all_users,
        trigger=CronTrigger(hour="*/6"),
        id="breach_check",
        name="Check Have I Been Pwned for new breaches",
        replace_existing=True
    )
    
    # Check for ToS changes every 24 hours
    scheduler.add_job(
        check_tos_changes_for_all_users,
        trigger=CronTrigger(hour="2"),  # 2 AM daily
        id="tos_check",
        name="Monitor privacy policy changes",
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Background scheduler started successfully")
