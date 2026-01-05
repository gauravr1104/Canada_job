import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import json
import os

BASE_URL = "https://www.jobbank.gc.ca"
SEARCH_URL = "https://www.jobbank.gc.ca/jobsearch/job_search_loader.xhtml"

OUTPUT_FILE = "jobbank_jobs.csv"
SEEN_IDS_FILE = "seen_article_ids.json"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/143.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html, */*; q=0.01",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": "https://www.jobbank.gc.ca/jobsearch/",
}

def create_session():
    s = requests.Session()
    s.headers.update(HEADERS)

    r = s.get("https://www.jobbank.gc.ca/jobsearch/", timeout=30)
    r.raise_for_status()

    return s
def safe_get(session, url, params=None, retries=3):
    for _ in range(retries):
        r = session.get(url, params=params, timeout=30)
        if r.status_code == 200 and r.text.strip():
            return r
        time.sleep(2)

    return None

def get_extra_data(session, job_url):
    r = safe_get(session, job_url)
    if not r:
        return None, None, None, None, None

    soup = BeautifulSoup(r.text, "html.parser")

    def extract_list(block_id):
        block = soup.find("div", id=block_id)
        if not block:
            return None
        data = []
        for h, ul in zip(block.find_all("h4"), block.find_all("ul")):
            items = ", ".join(li.get_text(strip=True) for li in ul.find_all("li"))
            data.append(f"{h.get_text(strip=True)}: {items}")
        return " | ".join(data) if data else None

    language = soup.select_one("p[property='qualification']")
    language = language.get_text(strip=True) if language else None

    education = extract_list("jobOverview-1")
    tasks = extract_list("jobOverview-2")
    experience = extract_list("jobOverview-4")
    additional = extract_list("jobOverview-5")

    return language, education, tasks, additional, experience

def main():
    session = create_session()

    seen_ids = set()
    if os.path.exists(SEEN_IDS_FILE):
        with open(SEEN_IDS_FILE, "r") as f:
            seen_ids = set(json.load(f))

    start = 0
    PAGE_SIZE = 25
    first_write = not os.path.exists(OUTPUT_FILE)

    while True:
        params = {
            "searchstring": "",
            "locationstring": "",
            "start": start,
        }

        r = safe_get(session, SEARCH_URL, params=params)
        if not r:
            break

        soup = BeautifulSoup(r.text, "lxml")
        articles = soup.find_all("article", class_="action-buttons")

        if not articles:
            break

        rows = []

        for article in articles:
            article_id = article.get("id")
            if not article_id or article_id in seen_ids:
                continue

            link = article.select_one("a.resultJobItem")
            if not link:
                continue

            job_url = BASE_URL + link["href"]
            title = article.select_one("span.noctitle")
            salary = article.select_one("li.salary")

            language, education, tasks, additional, experience = get_extra_data(
                session, job_url
            )

            rows.append({
                "Article_id": article_id,
                "Title": title.get_text(strip=True) if title else None,
                "URL": job_url,
                "Salary": salary.get_text(" ", strip=True) if salary else None,
                "Language": language,
                "Education": education,
                "Tasks": tasks,
                "Additional_info": additional,
                "Experience": experience,
            })

            seen_ids.add(article_id)

        if rows:
            print(f"Inserting {len(rows)} new records to {OUTPUT_FILE}")
            pd.DataFrame(rows).to_csv(
                OUTPUT_FILE,
                mode="a",
                index=False,
                header=first_write,
            )
            first_write = False

            with open(SEEN_IDS_FILE, "w") as f:
                json.dump(list(seen_ids), f,indent=2)

        start += PAGE_SIZE

    print("Scraping completed successfully")

if __name__ == "__main__":
    main()
