import requests
from bs4 import BeautifulSoup
import time
import random
import pandas as pd
import os
import json
from requests.exceptions import ConnectionError, RequestException

# ------------------- CONFIG -------------------
URL = "https://www.jobbank.gc.ca/jobsearch/job_search_loader.xhtml"
OUTPUT_FILE = "jobbank_jobs.csv"
SEEN_IDS_FILE = "seen_article_ids.json"

# Session ID pool
SESSION_IDS = [
    "FB08C4189BBECDF9BEC469E58973C185.jobsearch74",
    "D8834FA025FE59450CAA805A209FCAB3.jobsearch76",
    "7F6388C6F9A6E2973CE0A2E2AD19E2F1.jobsearch75"
]

session = requests.Session()

cookies = {
    '_ga': 'GA1.1.2022696502.1767080667',
    '__utmz': '20577571.1767080667.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none)',
    'JSESSIONID': 'FB08C4189BBECDF9BEC469E58973C185.jobsearch74',
    'at_check': 'true',
    's_plt': '5.99',
    's_pltp': 'undefined',
    '__utma': '20577571.2022696502.1767080667.1767086216.1767158655.3',
    '__utmc': '20577571',
    '__utmt': '1',
    'gpv_pt': 'Search%20results%20-%20Search%20-%20Job%20Bank',
    'gpv_pthl': 'blank%20theme',
    'gpv_pc': 'Employment%20and%20Social%20Development%20Canada',
    'gpv_pqs': 'undefined',
    'gpv_url': 'www.jobbank.gc.ca/',
    'AMCVS_A90F2A0D55423F537F000101%40AdobeOrg': '1',
    'AMCV_A90F2A0D55423F537F000101%40AdobeOrg': '179643557%7CMCIDTS%7C20453%7CMCMID%7C29975221881114436063206400317387032419%7CMCAAMLH-1767763455%7C12%7CMCAAMB-1767763455%7C6G1ynYcLPuiQxYZrsz_pkqfLG9yMXBpb2zX5dvJdYQJzPXImdj0y%7CMCOPTOUT-1767165855s%7CNONE%7CMCAID%7CNONE%7CMCSYNCSOP%7C411-20460%7CvVersion%7C5.5.0',
    's_cc': 'true',
    'mbox': 'PC#85d3247b8158412b9ef4a33af70f708d.41_0#1830403646|session#aa7bb203a19844208ffedd5ee0518bfa#1767160706',
    '__utmb': '20577571.3.10.1767158655',
    's_ips': '585',
    'DomComplete': '7116',
    '_ga_JRXJ08B5TZ': 'GS2.1.s1767158655$o4$g1$t1767158858$j47$l0$h0',
    's_tp': '13530',
    's_ppv': 'Search%2520results%2520-%2520Search%2520-%2520Job%2520Bank%2C4%2C100%2C99%2C13530%2C27%2C27',
    'oam.Flash.RENDERMAP.TOKEN': 'fiy8nqqtm',
}

headers = {
    'Accept': 'text/html, */*; q=0.01',
    'Accept-Language': 'en-GB,en-US;q=0.9,en;q=0.8',
    'Connection': 'keep-alive',
    'Referer': 'https://www.jobbank.gc.ca/jobsearch/',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'User-Agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36',
    'X-Requested-With': 'XMLHttpRequest',
    'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
    'sec-ch-ua-mobile': '?1',
    'sec-ch-ua-platform': '"Android"',
    # 'Cookie': '_ga=GA1.1.2022696502.1767080667; __utmz=20577571.1767080667.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); JSESSIONID=FB08C4189BBECDF9BEC469E58973C185.jobsearch74; at_check=true; s_plt=5.99; s_pltp=undefined; __utma=20577571.2022696502.1767080667.1767086216.1767158655.3; __utmc=20577571; __utmt=1; gpv_pt=Search%20results%20-%20Search%20-%20Job%20Bank; gpv_pthl=blank%20theme; gpv_pc=Employment%20and%20Social%20Development%20Canada; gpv_pqs=undefined; gpv_url=www.jobbank.gc.ca/; AMCVS_A90F2A0D55423F537F000101%40AdobeOrg=1; AMCV_A90F2A0D55423F537F000101%40AdobeOrg=179643557%7CMCIDTS%7C20453%7CMCMID%7C29975221881114436063206400317387032419%7CMCAAMLH-1767763455%7C12%7CMCAAMB-1767763455%7C6G1ynYcLPuiQxYZrsz_pkqfLG9yMXBpb2zX5dvJdYQJzPXImdj0y%7CMCOPTOUT-1767165855s%7CNONE%7CMCAID%7CNONE%7CMCSYNCSOP%7C411-20460%7CvVersion%7C5.5.0; s_cc=true; mbox=PC#85d3247b8158412b9ef4a33af70f708d.41_0#1830403646|session#aa7bb203a19844208ffedd5ee0518bfa#1767160706; __utmb=20577571.3.10.1767158655; s_ips=585; DomComplete=7116; _ga_JRXJ08B5TZ=GS2.1.s1767158655$o4$g1$t1767158858$j47$l0$h0; s_tp=13530; s_ppv=Search%2520results%2520-%2520Search%2520-%2520Job%2520Bank%2C4%2C100%2C99%2C13530%2C27%2C27; oam.Flash.RENDERMAP.TOKEN=fiy8nqqtm',
}

session.headers.update(headers)
session.cookies.update(cookies)



def rotate_jsession():
    """Randomly select a session ID from pool and set cookie"""
    new_id = random.choice(SESSION_IDS)
    session.cookies.set("JSESSIONID", new_id, domain="www.jobbank.gc.ca")

def safe_request(url, params=None, timeout=30, retries=5):
    for attempt in range(retries):
        try:
            rotate_jsession()  # rotate session ID before request
            r = session.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            return r
        except (ConnectionError, RequestException):
            print(f"[Warning] Connection failed. Rotating session and retrying ({attempt + 1}/{retries})...")
            
    return None

def get_extra_data(job_url):
    r = safe_request(job_url)
    if not r:
        return None, None, None, None, None

    soup = BeautifulSoup(r.text, "html.parser")

    language = education = tasks = additional = experience = None

    tag = soup.find("p", property="qualification")
    if tag:
        language = tag.get_text(strip=True)

    edu = soup.find("ul", attrs={"property": lambda x: x and "educationRequirements" in x})
    if edu:
        education = ", ".join(li.get_text(strip=True) for li in edu.find_all("li"))

    block = soup.find("div", id="jobOverview-2")
    if block:
        ul = block.find("ul", class_="csvlist")
        if ul:
            tasks = ", ".join(li.get_text(strip=True) for li in ul.find_all("li"))

    block = soup.find("div", id="jobOverview-5")
    if block:
        parts, current = [], None
        for el in block.find_all(["h4", "ul"]):
            if el.name == "h4":
                current = el.get_text(strip=True)
            elif el.name == "ul" and current:
                vals = ", ".join(li.get_text(strip=True) for li in el.find_all("li"))
                parts.append(f"{current}: {vals}")
        additional = " | ".join(parts)

    block = soup.find("div", id="jobOverview-4")
    if block:
        parts, current = [], None
        for el in block.find_all(["h4", "ul"]):
            if el.name == "h4":
                current = el.get_text(strip=True)
            elif el.name == "ul" and current:
                vals = ", ".join(li.get_text(strip=True) for li in el.find_all("li"))
                parts.append(f"{current}: {vals}")
        experience = " | ".join(parts)

    return language, education, tasks, additional, experience

def main():
    if os.path.exists(SEEN_IDS_FILE):
        with open(SEEN_IDS_FILE, "r", encoding="utf-8") as f:
            seen_ids = set(json.load(f))
    else:
        seen_ids = set()

    first_write = not os.path.exists(OUTPUT_FILE)
    start = 0
    PAGE_SIZE = 25

    while True:
        r = safe_request(URL, params={"start": start})
        if not r:
            print("[Error] Failed to fetch listing page. Stopping.")
            break

        soup = BeautifulSoup(r.text, "lxml")
        articles = soup.find_all("article", class_="action-buttons")
        if not articles:
            break

        batch = []

        for article in articles:
            article_id = article.get("id")
            if not article_id or article_id in seen_ids:
                continue

            a = article.find("a", class_="resultJobItem")
            job_url = "https://www.jobbank.gc.ca" + a["href"] if a else None
            if not job_url:
                continue

            title = article.select_one("span.noctitle")
            salary = article.find("li", class_="salary")
            money = salary.get_text(" ", strip=True).replace("Salary", "") if salary else None

            language, education, tasks, additional, experience = get_extra_data(job_url)

            job = {
                "Article_id": article_id,
                "Title": title.get_text(strip=True) if title else None,
                "Url": job_url,
                "Salary": money,
                "Language": language,
                "Education": education,
                "Tasks": tasks,
                "Additional_info": additional,
                "Experience and Specialization": experience
            }

            batch.append(job)
            seen_ids.add(article_id)

        if batch:
            pd.DataFrame(batch).to_csv(
                OUTPUT_FILE, mode="a", index=False, header=first_write
            )
            first_write = False
            with open(SEEN_IDS_FILE, "w", encoding="utf-8") as f:
                json.dump(list(seen_ids), f, indent=2)

        start += PAGE_SIZE

    print("Scraping completed.")

if __name__ == "__main__":
    main()
