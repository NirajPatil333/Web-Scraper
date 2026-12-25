from django.db import models

class ScrapingJob(models.Model):

    website_url = models.URLField()
    item_selector = models.CharField(max_length=255, blank=True)
    title_selector = models.CharField(max_length=255, blank=True)
    price_selector = models.CharField(max_length=255, blank=True)
    link_selector = models.CharField(max_length=255, blank=True)
    proxy_url = models.URLField(blank=True, null=True)

    status = models.CharField(
        max_length=20,
        default="Pending"
    )

    scheduled_at = models.DateTimeField(
        null=True,
        blank=True
    )

    is_scheduled = models.BooleanField(
        default=False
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
