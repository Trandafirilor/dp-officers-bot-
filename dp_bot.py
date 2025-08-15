python
import os
import time
import requests
from bs4 import BeautifulSoup
import telebot

# ========= Settings =========
TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "1800"))  # seconds; default 30 min
KEYWORDS = ["dp officer", "dpo", "dynamic positioning officer"]
HISTORY_FILE = "sent_jobs.txt"

if not TOKEN or not CHAT_ID:
    raise RuntimeError("Environment variables TOKEN and CHAT_ID must be set.")

bot = telebot.TeleBot(TOKEN)

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return set()
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f if line.strip())

def save_history(history: set):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        for link in sorted(history):
            f.write(link + "\n")

sent_links = load_history()

# ------- Helpers -------
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; DPJobsBot/1.0; +https://example.com/bot)"
}

def match_keywords(text: str) -> bool:
    tl = (text or "").lower()
    return any(k in tl for k in KEYWORDS)

def get_soup(url: str, timeout: int = 15):
    r = requests.get(url, headers=HEADERS, timeout=timeout)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")

# ------- Parsers -------
def parse_maritime_zone():
    url = "https://maritime-zone.com/vacancies?position=dp-officer"
    jobs = []
    try:
        soup = get_soup(url)
        items = soup.select(".vacancy-item")
        for item in items:
            title_el = item.select_one(".vacancy-title")
            link_el = item.select_one("a")
            if not title_el or not link_el:
                continue
            title = title_el.get_text(strip=True)
            link = link_el.get("href", "")
            if link and not link.startswith("http"):
                link = "https://maritime-zone.com" + link
            if link and link not in sent_links and match_keywords(title):
                sent_links.add(link)
                jobs.append(f"{title}\n{link}")
    except Exception as e:
        print("Maritime Zone error:", e)
    return jobs

def parse_maritime_union():
    url = "https://maritime-union.com/jobs?search=dp%20officer"
    jobs = []
    try:
        soup = get_soup(url)
        items = soup.select(".job")
        for item in items:
            title_el = item.select_one("h2")
            link_el = item.select_one("a")
            if not title_el or not link_el:
                continue
            title = title_el.get_text(strip=True)
            link = link_el.get("href", "")
            if link and not link.startswith("http"):
                link = "https://maritime-union.com" + link
            if link and link not in sent_links and match_keywords(title):
                sent_links.add(link)
                jobs.append(f"{title}\n{link}")
    except Exception as e:
        print("Maritime Union error:", e)
    return jobs

def parse_crewchange():
    url = "https://crewchange.ru/vacancies?search=dp%20officer"
    jobs = []
    try:
        soup = get_soup(url)
        items = soup.select(".vacancy")
        for item in items:
            title_el = item.select_one(".vacancy-title")
            link_el = item.select_one("a")
            if not title_el or not link_el:
                continue
            title = title_el.get_text(strip=True)
            link = link_el.get("href", "")
            if link and not link.startswith("http"):
                link = "https://crewchange.ru" + link
            if link and link not in sent_links and match_keywords(title):
                sent_links.add(link)
                jobs.append(f"{title}\n{link}")
    except Exception as e:
        print("CrewChange error:", e)
    return jobs

PARSERS = [
    ("Maritime Zone", parse_maritime_zone),
    ("Maritime Union", parse_maritime_union),
    ("CrewChange", parse_crewchange),
]

# ------- Bot logic -------
def check_jobs():
    found = []
    for name, fn in PARSERS:
        jobs = fn()
        if jobs:
            print(f"[+] {name}: {len(jobs)} new")
            found.extend(jobs)
        else:
            print(f"[ ] {name}: no new")
    if found:
        for job in found:
            try:
                bot.send_message(CHAT_ID, job)
            except Exception as e:
                print("Telegram send error:", e)
        save_history(sent_links)
    else:
        print("No new jobs.")

@bot.message_handler(commands=["start", "ping"])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привет! Я отправляю свежие вакансии DP Officers. Проверяю источники каждые "
        f"{CHECK_INTERVAL} секунд."
    )

if __name__ == "__main__":
    # First check immediately
    try:
        check_jobs()
    except Exception as e:
        print("Initial check error:", e)

    # Periodic loop
    while True:
        try:
            check_jobs()
            time.sleep(CHECK_INTERVAL)
        except Exception as e:
            print("Loop error:", e)
            time.sleep(60)
