
import requests , time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from .models import ScrapingJob, ScrapedData
from soupsieve import SelectorSyntaxError
from urllib.parse import urljoin, urlparse

def scrape_website(url, item_selector, title_selector, price_selector, link_selector, proxies=None):

    current_url = url
    scraped_data = []
    visited_pages = set()
    seen_links = set()

    while current_url and current_url not in visited_pages and len(visited_pages) < 50:

        visited_pages.add(current_url)

        response = requests.get(
            current_url,
            timeout=15,
            proxies=proxies if proxies else None
        )
        response.raise_for_status()
        response.encoding = "utf-8"

        soup = BeautifulSoup(response.text, "html.parser")

        try:
            items = soup.select(item_selector)

            # Validate CSS selectors
            for item in items:
                item.select(title_selector)
                item.select(link_selector)

                if price_selector:
                    item.select(price_selector)

            next_page = soup.select_one("li.next a")

        except SelectorSyntaxError:
            raise ValueError(
                "Invalid CSS selector. Please check all selector fields."
            )

        for item in items:

            title_element = item.select_one(title_selector)
            price_element = item.select_one(price_selector) if price_selector else None
            link_element = item.select_one(link_selector)

            if not title_element or not link_element:
                continue

            title = (
                title_element.get("title")
                or title_element.get_text(strip=True)
            )

            price = (
                price_element.get_text(strip=True)
                if price_element else ""
            )

            link = link_element.get("href")

            # Validate title
            if not title or not title.strip():
                continue

            # Validate link
            if not link:
                continue

            full_link = urljoin(current_url, link)
            parsed_link = urlparse(full_link)

            if parsed_link.scheme not in ["http", "https"] or not parsed_link.netloc:
                continue

            # Avoid duplicate records
            if full_link in seen_links:
                continue

            seen_links.add(full_link)

            scraped_data.append({
                "title": title.strip(),
                "price": price.strip(),
                "link": full_link
            })

        if next_page:
            current_url = urljoin(current_url, next_page.get("href"))
            time.sleep(1)
        else:
            current_url = None

    return scraped_data

def run_scraping_job(url, item_selector, title_selector, price_selector, link_selector, proxies=None, proxy_url=None):

    job = ScrapingJob.objects.create(
        website_url=url,
        item_selector=item_selector,
        title_selector=title_selector,
        price_selector=price_selector,
        link_selector=link_selector,
        status="Running"
    )

    try:
        scraped_items = scrape_website(
            url,
            item_selector,
            title_selector,
            price_selector,
            link_selector,
            proxies=proxies
        )

        if not scraped_items:
            raise ValueError("No supported data found on this website.")

        for item in scraped_items:
            ScrapedData.objects.create(
                job=job,
                title=item["title"],
                price=item["price"],
                link=item["link"]
            )

        job.status = "Completed"
        job.save()

    except Exception:
        job.status = "Failed"
        job.save()
        raise

    return job