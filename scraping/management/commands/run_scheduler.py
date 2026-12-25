
import time

from django.core.management.base import BaseCommand
from django.utils import timezone

from scraping.models import ScrapingJob, ScrapedData
from scraping.services import scrape_website


class Command(BaseCommand):

    help = "Run scheduled scraping jobs"

    def handle(self, *args, **options):

        self.stdout.write("Scheduler started...")

        while True:

            jobs = ScrapingJob.objects.filter(
                is_scheduled=True,
                scheduled_at__lte=timezone.now(),
                status="Pending"
            )

            for job in jobs:

                self.stdout.write(
                    f"Running scheduled job: {job.website_url}"
                )

                try:
                    job.status = "Running"
                    job.save()

                    proxies = None

                    if job.proxy_url:
                        proxies = {
                            "http": job.proxy_url,
                            "https": job.proxy_url
                        }

                    items = scrape_website(
                        job.website_url,
                        job.item_selector,
                        job.title_selector,
                        job.price_selector,
                        job.link_selector,
                        proxies=proxies
                    )

                    if not items:
                        raise ValueError("No data found.")

                    for item in items:
                        ScrapedData.objects.create(
                            job=job,
                            title=item["title"],
                            price=item["price"],
                            link=item["link"]
                        )

                    job.status = "Completed"

                except Exception as error:
                    job.status = "Failed"
                    self.stdout.write(str(error))

                job.is_scheduled = False
                job.save()

            time.sleep(10)
