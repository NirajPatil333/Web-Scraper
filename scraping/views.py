
import requests
from django.shortcuts import render
from .services import run_scraping_job
from .models import ScrapingJob

import csv , json
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from .models import ScrapingJob, ScrapedData
from urllib.parse import urlparse
from django.core.paginator import Paginator
from openpyxl import Workbook
from datetime import datetime
from django.utils import timezone


def home(request):
    job = None
    error = None

    if request.method == "POST":

        website_url = request.POST.get("website_url", "").strip()
        parsed_url = urlparse(website_url)

        item_selector = request.POST.get("item_selector", "").strip()
        title_selector = request.POST.get("title_selector", "").strip()
        price_selector = request.POST.get("price_selector", "").strip()
        link_selector = request.POST.get("link_selector", "").strip()

        proxy_url = request.POST.get("proxy_url", "").strip()
        proxies = None

        if parsed_url.scheme not in ["http", "https"] or not parsed_url.netloc:
            error = "Please enter a valid website URL starting with http:// or https://"

        if proxy_url:
            proxy_parsed = urlparse(proxy_url)

            if proxy_parsed.scheme not in ["http", "https"] or not proxy_parsed.netloc:
                error = "Please enter a valid proxy URL starting with http:// or https://"
            else:
                proxies = {
                    "http": proxy_url,
                    "https": proxy_url
                }

        if not error:
            try:
                if request.POST.get("schedule_job") == "on":

                    scheduled_at_value = request.POST.get("scheduled_at")

                    if not scheduled_at_value:
                        raise ValueError("Please select a schedule date and time.")

                    scheduled_at = datetime.fromisoformat(scheduled_at_value)

                    if timezone.is_naive(scheduled_at):
                        scheduled_at = timezone.make_aware(scheduled_at)

                    if scheduled_at <= timezone.now():
                        raise ValueError("Scheduled time must be in the future.")

                    job = ScrapingJob.objects.create(
                        website_url=website_url,
                        item_selector=item_selector,
                        title_selector=title_selector,
                        price_selector=price_selector,
                        link_selector=link_selector,
                        scheduled_at=scheduled_at,
                        is_scheduled=True,
                        proxy_url=proxy_url,
                        status="Pending"
                    )

                else:
                    job = run_scraping_job(
                        website_url,
                        item_selector,
                        title_selector,
                        price_selector,
                        link_selector,
                        proxies=proxies,
                        proxy_url=proxy_url
                    )

            except requests.RequestException:
                error = "Unable to connect to the website. Please check the URL."

            except ValueError as e:
                error = str(e)

            except Exception:
                error = "Something went wrong while scraping. Please try again."

    elif request.GET.get("job_id"):
        job = get_object_or_404(ScrapingJob, id=request.GET.get("job_id"))

    page_obj = None

    if job:
        paginator = Paginator(job.scraped_items.all().order_by("id"), 20)
        page_obj = paginator.get_page(request.GET.get("page", 1))

    jobs = ScrapingJob.objects.order_by("-created_at")

    return render(
        request,
        "scraping/home.html",
        {
            "job": job,
            "error": error,
            "jobs": jobs,
            "page_obj": page_obj
        }
    )


def export_csv(request, job_id):

    job = get_object_or_404(ScrapingJob, id=job_id)

    data = job.scraped_items.all()

    response = HttpResponse(
        content_type="text/csv"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="scraped_data_{job.id}.csv"'
    )

    writer = csv.writer(response)

    writer.writerow(["Title", "Price", "Link"])

    for item in data:
        writer.writerow([
            item.title,
            item.price,
            item.link
        ])

    return response


def export_json(request, job_id):

    job = get_object_or_404(ScrapingJob, id=job_id)

    data = []

    for item in job.scraped_items.all():
        data.append({
            "title": item.title,
            "price": item.price,
            "link": item.link
        })

    response = HttpResponse(
        json.dumps(data, indent=4, ensure_ascii=False),
        content_type="application/json"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="scraped_data_{job.id}.json"'
    )

    return response

def export_excel(request, job_id):

    job = get_object_or_404(ScrapingJob, id=job_id)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Scraped Data"

    # Add column headings
    sheet.append(["Title", "Price", "Link"])

    # Add scraped records
    for item in job.scraped_items.all():
        sheet.append([
            item.title,
            item.price,
            item.link
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="scraped_data_{job.id}.xlsx"'
    )

    workbook.save(response)

    return response