
import requests
import csv
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin

url = "https://books.toscrape.com/"

all_books = []

while url:

    print("Scraping:", url)

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    books = soup.find_all("article", class_="product_pod")

    for book in books:
        title = book.find("h3").find("a")["title"]
        price = book.find("p", class_="price_color").text
        link = book.find("h3").find("a")["href"]

        full_link = urljoin(url, link)

        book_data = {
            "title": title,
            "price": price,
            "link": full_link
        }

        all_books.append(book_data)

    # Find the next page
    next_button = soup.find("li", class_="next")

    if next_button:
        next_link = next_button.find("a")["href"]
        url = urljoin(url, next_link)
    else:
        url = None

time.sleep(1)

# Export all books into CSV
with open("books.csv", "w", newline="", encoding="utf-8") as file:
    

    fieldnames = ["title", "price", "link"]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(all_books)

print("-------------------------")
print("Total Books Collected:", len(all_books))
print("Data exported to books.csv")

