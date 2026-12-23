from django.db import models

class ScrapingJob(models.Model):

    website_url = models.URLField()

    status = models.CharField(
        max_length=20,
        default="Pending"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.website_url


class ScrapedData(models.Model):

    job = models.ForeignKey(
        ScrapingJob,
        on_delete=models.CASCADE,
        related_name="scraped_items"
    )

    title = models.CharField(max_length=255)

    price = models.CharField(
        max_length=50,
        blank=True
    )

    link = models.URLField(max_length=500)

    def __str__(self):
        return self.title
