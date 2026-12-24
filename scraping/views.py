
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


def home(request):
    job = None
    error = None

    if request.method == "POST":

        website_url = request.POST.get("website_url", "").strip()
        parsed_url = urlparse(website_url)

        if parsed_url.scheme not in ["http", "https"] or not parsed_url.netloc:
            error = "Please enter a valid website URL starting with http:// or https://"

        item_selector = request.POST.get("item_selector", "").strip()
        title_selector = request.POST.get("title_selector", "").strip()
        price_selector = request.POST.get("price_selector", "").strip()
        link_selector = request.POST.get("link_selector", "").strip()

        if not error:
            try:
                job = run_scraping_job(
                    website_url,
                    item_selector,
                    title_selector,
                    price_selector,
                    link_selector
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
