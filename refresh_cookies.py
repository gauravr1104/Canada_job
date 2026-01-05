from selenium import webdriver
import json
import time

URL = "https://www.jobbank.gc.ca"
OUTPUT_FILE = "cookies.json"
SESSION_COUNT = 4  # fetch 3–4 fresh session ids

def fetch_session_data():
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(options=options)
    driver.get(URL)
    time.sleep(8)

    selenium_cookies = driver.get_cookies()

    cookies_dict = {c["name"]: c["value"] for c in selenium_cookies}

    session_id = cookies_dict.get("JSESSIONID")

    headers = {
        "Accept": "text/html, */*; q=0.01",
        "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
        "Connection": "keep-alive",
        "Referer": URL,
        "User-Agent": driver.execute_script("return navigator.userAgent"),
        "X-Requested-With": "XMLHttpRequest",
    }

    driver.quit()
    return session_id, cookies_dict, headers

session_ids = []
cookies = {}
headers = {}

for _ in range(SESSION_COUNT):
    sid, ck, hdr = fetch_session_data()
    if sid and sid not in session_ids:
        session_ids.append(sid)
        cookies = ck
        headers = hdr

data = {
    "session_id": session_ids,
    "cookies": cookies,
    "headers": headers
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4)

print("Saved fresh session IDs, cookies & headers successfully.")
