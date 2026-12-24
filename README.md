# Web Scraper & Data Collector

A Python Django-based web scraping application that collects structured data from websites and stores it in a MySQL database.

## Features

- Scrape website data using configurable CSS selectors.
- Extract titles, prices, and product links.
- Support multi-page scraping with pagination.
- Store scraped records in MySQL.
- View scraping jobs and their status in a dashboard.
- Export collected data as CSV and JSON.
- Validate website URLs and CSS selectors.
- Handle scraping errors with user-friendly messages.

## Technology Stack

- Python
- Django
- MySQL
- HTML, CSS
- Requests
- BeautifulSoup

## Project Structure

```text
Web Scraper/
├── config/
├── scraping/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   └── services.py
├── manage.py
├── scraper.py
├── requirements.txt
└── README.md
```

## Setup Instructions

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies:

   `pip install -r requirements.txt`

4. Create a `.env` file in the project root with:

   ```env
   DJANGO_SECRET_KEY=your-secret-key
   DB_PASSWORD=your-mysql-password
   ```

5. Configure your MySQL database in Django settings.
6. Run migrations:

   `python manage.py migrate`

7. Start the development server:

   `python manage.py runserver`

8. Open `http://127.0.0.1:8000/` in your browser.

## Usage

1. Enter a website URL.
2. Provide CSS selectors for the items, title, price, and link.
3. Click **Start Scraping**.
4. View the collected records in the dashboard.
5. Export the results as CSV or JSON.

## Example Website

[Books to Scrape](https://books.toscrape.com/)

## Note

This project is developed for educational purposes. Always respect website terms of service and scraping policies.