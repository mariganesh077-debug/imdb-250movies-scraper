import argparse
import csv
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from tabulate import tabulate

def scrape_imdb_top(n_movies=10, headless=False, delay=10):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")  # modern headless mode

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get("https://www.imdb.com/chart/top/")

    # Wait until either the old (td.titleColumn) or new (h3.ipc-title__text) structure appears
    WebDriverWait(driver, delay).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "td.titleColumn, h3.ipc-title__text"))
    )

    # IMDb new layout: movie titles are inside <h3 class="ipc-title__text">
    titles = driver.find_elements(By.CSS_SELECTOR, "h3.ipc-title__text")
    ratings = driver.find_elements(By.CSS_SELECTOR, "span.ipc-rating-star--rating")

    movies = []
    for i in range(min(n_movies, len(titles))):
        title = titles[i].text.strip()
        rating = ratings[i].text.strip() if i < len(ratings) else "N/A"
        movies.append({"Rank": i + 1, "Title": title, "Rating": rating})

    driver.quit()
    return movies

def save_to_csv(movies, filename="imdb_top_movies.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Rank", "Title", "Rating"])
        writer.writeheader()
        writer.writerows(movies)

def main():
    parser = argparse.ArgumentParser(description="IMDb Top Movies Scraper")
    parser.add_argument("--number", type=int, default=10, help="Number of top movies to fetch")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--delay", type=int, default=10, help="Wait time for page load")
    args = parser.parse_args()

    movies = scrape_imdb_top(args.number, headless=args.headless, delay=args.delay)

    if not movies:
        print("⚠️ No data found. Try increasing --delay or disable --headless.")
        return

    # Print in table format
    print("\nIMDb Top Movies:\n")
    print(tabulate(movies, headers="keys", tablefmt="pretty"))

    # Save CSV with timestamp
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"imdb_top_movies_{ts}.csv"
    save_to_csv(movies, filename)
    print(f"\n✅ Data saved to {filename}")

if __name__ == "__main__":
    main()
