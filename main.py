import asyncio
import time
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from agent.graph import run_agent
from storage.store import init_db, save_briefing
from delivery.notify import send_email, send_slack
from config import COMPETITORS, SCHEDULE_HOUR


async def run_daily_job():
    print("Agent starting run...")
    try:
        briefing = await run_agent(COMPETITORS)
        print("\n--- BRIEFING ---")
        print(briefing)
        print("----------------\n")
        save_briefing(briefing)
        send_email(briefing)
        send_slack(briefing)
        print("Done.")
    except Exception as e:
        print(f"Agent failed: {e}")
        raise


def job():
    asyncio.run(run_daily_job())


if __name__ == "__main__":
    init_db()

    print("Waiting 60 seconds before first run...")
    time.sleep(60)

    print("Running agent once immediately...")
    job()

    scheduler = BlockingScheduler()
    scheduler.add_job(
        job,
        CronTrigger(hour=SCHEDULE_HOUR, minute=0),
        id="daily_intel"
    )
    print(f"Scheduler running — agent fires daily at {SCHEDULE_HOUR}:00.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped.")