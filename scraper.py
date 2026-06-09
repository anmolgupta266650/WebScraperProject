"""
scraper.py — Main scraping logic for the Web Scraper Project.

Fetches top headlines from BBC News, Hacker News, and The Guardian,
then saves the combined results to a CSV file.
"""

import time
import requests
# pyrefly: ignore [missing-import]
from bs4 import BeautifulSoup

from utils import clean_text, save_to_csv


# ─── Configuration ──────────────────────────────────────────────────────────────

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    )
}

REQUEST_TIMEOUT = 15  # seconds
DELAY_BETWEEN_REQUESTS = 1  # polite delay between sites

OUTPUT_FILE = "data/headlines.csv"


# ─── Scraper Functions ──────────────────────────────────────────────────────────


def fetch_page(url: str) -> BeautifulSoup | None:
    """
    Fetch a web page and return a BeautifulSoup object.

    Args:
        url: The URL to fetch.

    Returns:
        Parsed BeautifulSoup object, or None if the request failed.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return BeautifulSoup(response.text, "lxml")
    except requests.RequestException as e:
        print(f"[WARNING] Failed to fetch {url}: {e}")
        return None


def scrape_hacker_news() -> list[dict]:
    """
    Scrape the top 30 headlines from Hacker News (news.ycombinator.com).
    """
    url = "https://news.ycombinator.com/"
    soup = fetch_page(url)
    if not soup:
        return []

    headlines = []
    for item in soup.select(".titleline > a"):
        title = clean_text(item.get_text())
        link = item.get("href", "")

        # Skip empty titles or non-http links
        if not title or not link.startswith("http"):
            continue

        headlines.append({
            "title": title,
            "link": link,
            "source": "Hacker News",
        })

    print(f"[+] Hacker News: found {len(headlines)} headlines")
    return headlines


def scrape_bbc_news() -> list[dict]:
    """
    Scrape headlines from BBC News homepage.
    """
    url = "https://www.bbc.com/news"
    soup = fetch_page(url)
    if not soup:
        return []

    headlines = []
    seen_titles = set()

    # BBC uses data-testid attributes for headline links
    for tag in soup.find_all("h2", attrs={"data-testid": True}):
        title = clean_text(tag.get_text())
        if not title or title in seen_titles:
            continue

        # Try to find the parent <a> tag for the link
        parent_a = tag.find_parent("a")
        link = ""
        if parent_a and parent_a.get("href"):
            href = parent_a["href"]
            link = href if href.startswith("http") else f"https://www.bbc.com{href}"

        seen_titles.add(title)
        headlines.append({
            "title": title,
            "link": link,
            "source": "BBC News",
        })

    # Fallback: also grab <h3> headlines if <h2> yield was low
    if len(headlines) < 5:
        for tag in soup.find_all("h3"):
            title = clean_text(tag.get_text())
            if not title or len(title) < 10 or title in seen_titles:
                continue

            parent_a = tag.find_parent("a")
            link = ""
            if parent_a and parent_a.get("href"):
                href = parent_a["href"]
                link = href if href.startswith("http") else f"https://www.bbc.com{href}"

            seen_titles.add(title)
            headlines.append({
                "title": title,
                "link": link,
                "source": "BBC News",
            })

    print(f"[+] BBC News: found {len(headlines)} headlines")
    return headlines


def scrape_guardian() -> list[dict]:
    """
    Scrape headlines from The Guardian homepage.
    """
    url = "https://www.theguardian.com"
    soup = fetch_page(url)
    if not soup:
        return []

    headlines = []
    seen_titles = set()

    # Guardian uses h3 tags for headline text inside card links
    for h3 in soup.find_all("h3"):
        title = clean_text(h3.get_text())

        if not title or len(title) < 10 or title in seen_titles:
            continue

        # Try to find the parent <a> tag for the link
        parent_a = h3.find_parent("a")
        href = ""
        if parent_a and parent_a.get("href"):
            href = parent_a["href"]
            if not href.startswith("http"):
                href = f"https://www.theguardian.com{href}"

        seen_titles.add(title)
        headlines.append({
            "title": title,
            "link": href,
            "source": "The Guardian",
        })

    print(f"[+] The Guardian: found {len(headlines)} headlines")
    return headlines


# ─── Main ────────────────────────────────────────────────────────────────────────


def main():
    """
    Run all scrapers, combine results, and save to CSV.
    """
    print(">> Starting Web Scraper...\n")

    all_headlines = []

    scrapers = [
        ("Hacker News", scrape_hacker_news),
        ("BBC News", scrape_bbc_news),
        ("The Guardian", scrape_guardian),
    ]

    for name, scraper_fn in scrapers:
        print(f">> Scraping {name}...")
        results = scraper_fn()
        all_headlines.extend(results)
        time.sleep(DELAY_BETWEEN_REQUESTS)

    print(f"\n>> Total headlines collected: {len(all_headlines)}")

    if all_headlines:
        save_to_csv(all_headlines, OUTPUT_FILE)
    else:
        print("[ERROR] No headlines were scraped. Check your internet connection or site selectors.")

    print("\n>> Done!")


if __name__ == "__main__":
    main()
