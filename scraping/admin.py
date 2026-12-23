
from django.contrib import admin
from .models import ScrapingJob, ScrapedData


@admin.register(ScrapingJob)
class ScrapingJobAdmin(admin.ModelAdmin):
    list_display = ('id', 'website_url', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('website_url',)


@admin.register(ScrapedData)
class ScrapedDataAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'price', 'job')
    search_fields = ('title',)

