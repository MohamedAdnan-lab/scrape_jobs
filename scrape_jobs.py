from playwright.sync_api import sync_playwright
import csv
import os
import logging
from datetime import datetime, timezone

def run_scraper():

    existing_urls = set()

    # -------------------------------
    # LOAD EXISTING URLS
    # -------------------------------
    if os.path.exists("jobs.csv"):
        with open("jobs.csv", "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing_urls.add(row["url"])

    logging.info(f"Existing URLs loaded: {len(existing_urls)}")

    # -------------------------------
    # SCRAPING
    # -------------------------------
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=100)
        page = browser.new_page(viewport={"width": 1366, "height": 900})

        page.goto("https://weworkremotely.com/remote-jobs", timeout=60000)
        page.wait_for_load_state("networkidle")

        page.mouse.wheel(0, 2000)
        page.wait_for_timeout(1000)

        os.makedirs("evidence", exist_ok=True)
        page.screenshot(path="evidence/site.png", full_page=True)
        logging.info("Site screenshot saved to evidence/site.png")

        page.wait_for_selector("section.jobs")

        jobs = page.query_selector_all("li.new-listing-container")
        raw_jobs_count = len(jobs)

        if raw_jobs_count == 0:
            raise RuntimeError(
                "No job listings found — site layout may have changed"
            )

        logging.info(f"Raw jobs found: {raw_jobs_count}")

        scraped_job = []

        for job in jobs:
            title_element = job.query_selector("h3.new-listing__header__title")
            company_element = job.query_selector("p.new-listing__company-name")
            url_element = job.query_selector("a.listing-link--unlocked")

            title = title_element.inner_text().strip() if title_element else "No title"
            company = company_element.inner_text().strip() if company_element else "No company"
            url = url_element.get_attribute("href") if url_element else None

            if url and url.startswith("/"):
                url = "https://weworkremotely.com" + url

            if not url or url in existing_urls:
                continue

            scraped_job.append({
                "title": title,
                "company": company,
                "url": url,
                "scraped_at": datetime.now(timezone.utc).isoformat()
            })

        logging.info(f"New jobs added: {len(scraped_job)}")

        # -------------------------------
        # SAVE TO CSV
        # -------------------------------
        file_exists = os.path.exists("jobs.csv")

        with open("jobs.csv", "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["title", "company", "url", "scraped_at"]
            )

            if not file_exists:
                writer.writeheader()

            writer.writerows(scraped_job)

        browser.close()
