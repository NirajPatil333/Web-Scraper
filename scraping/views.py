
import requests
from django.shortcuts import render
from .services import run_scraping_job
from .models import ScrapingJob

import csv , json
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from .models import ScrapingJob, ScrapedData

def home(request):

    job = None
    error = None

    if request.method == "POST":

        website_url = request.POST.get("website_url", "").strip()

        try:
            job = run_scraping_job(website_url)

        except requests.RequestException:
            error = "Unable to connect to the website. Please check the URL."

        except ValueError as e:
            error = str(e)

    jobs = ScrapingJob.objects.order_by("-created_at")

    return render(request, "scraping/home.html", {
        "job": job,
        "error": error,
        "jobs": jobs
    })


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
