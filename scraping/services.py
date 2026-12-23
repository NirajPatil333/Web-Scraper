
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from .models import ScrapingJob, ScrapedData

def scrape_website(url):

    response = requests.get(
        url,
        timeout=15,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    response.raise_for_status()
    response.encoding = "utf-8"

    soup = BeautifulSoup(response.text, "html.parser")

    books = soup.find_all("article", class_="product_pod")

    scraped_items = []

    for book in books:

        title = book.find("h3").find("a")["title"]

        price = book.find(
            "p",
            class_="price_color"
        ).text

        link = book.find("h3").find("a")["href"]

        full_link = urljoin(url, link)

        scraped_items.append({
            "title": title,
            "price": price,
            "link": full_link
        })

    return scraped_items


def run_scraping_job(url):

    # Create a new scraping job
    job = ScrapingJob.objects.create(
        website_url=url,
        status="Running"
    )

    try:
        # Scrape website
        items = scrape_website(url)

        if not items:
            raise ValueError("No supported data found on this website.")
        # Save each scraped item
        for item in items:
            ScrapedData.objects.create(
                job=job,
                title=item["title"],
                price=item["price"],
                link=item["link"]
            )

        # Update job status
        job.status = "Completed"
        job.save()

        return job

    except Exception:
        job.status = "Failed"
        job.save()
        raise
