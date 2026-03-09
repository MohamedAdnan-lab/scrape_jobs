import time
import logging
from scrape_jobs import run_scraper

# -------------------------------
# LOGGING CONFIGURATION (ONCE)
# -------------------------------
logging.basicConfig(
    filename="scraper.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

INTERVAL_SECONDS = 60 * 30  # 30 minutes

# -------------------------------
# SCHEDULER LOOP
# -------------------------------
while True:
    try:
        logging.info("Scraper started")
        run_scraper()
        logging.info("Scraper finished successfully")

    except Exception as e:
        logging.error(f"Scraper failed: {e}")

    logging.info("Sleeping...")
    time.sleep(INTERVAL_SECONDS)

