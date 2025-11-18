# scheduler.py
# Run this in a separate process (e.g., on a server or with systemd) to fetch daily and save CSV.
from apscheduler.schedulers.blocking import BlockingScheduler
from sources import get_bbc_top, get_hindustantimes_top, get_indiatoday_top, get_indianexpress_top
from datetime import datetime
import pandas as pd

SOURCES = {
    "BBC": get_bbc_top,
    "Hindustan Times": get_hindustantoday_top if False else get_hindustantimes_top,  # ensure correct import
    "India Today": get_indiatoday_top,
    "Indian Express": get_indianexpress_top,
}

def run_once():
    rows = []
    for src, fn in SOURCES.items():
        try:
            items = fn(5)
        except Exception as e:
            items = []
        for title, url in items:
            rows.append({"source": src, "title": title, "url": url, "fetched_at": datetime.utcnow().isoformat()})
    df = pd.DataFrame(rows)
    fname = f"headlines_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(fname, index=False)
    print("Wrote", fname)

if __name__ == "__main__":
    scheduler = BlockingScheduler(timezone="Asia/Kolkata")
    # schedule daily at 07:00 IST
    scheduler.add_job(run_once, "cron", hour=7, minute=0)
    print("Scheduler started — will run daily at 07:00 IST")
    scheduler.start()
