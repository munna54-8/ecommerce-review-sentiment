import json
import time
import os
from google_play_scraper import reviews, Sort

APPS = {
    "Flipkart": "com.flipkart.android",
    "Amazon Shopping": "in.amazon.mShop.android.shopping",
    "Meesho": "com.meesho.supply",
    "Blinkit": "com.grofers.customerapp",
}

REVIEWS_PER_APP = 500

def fetch_app_reviews(app_id, app_name, count=500):
    all_reviews = []
    token = None
    batch_size = 100

    while len(all_reviews) < count:
        result, token = reviews(
            app_id,
            lang="en",
            country="in",
            sort=Sort.NEWEST,
            count=batch_size,
            continuation_token=token
        )
        if not result:
            print(f"  No more reviews available for {app_name} — stopping at {len(all_reviews)}")
            break

        for r in result:
            all_reviews.append({
                "app": app_name,
                "rating": r["score"],
                "text": r["content"],
                "date": str(r["at"]),
                "thumbs_up": r["thumbsUpCount"],
            })

        print(f"  {app_name}: {len(all_reviews)} reviews collected so far")
        if token is None:
            break
        time.sleep(1)

    return all_reviews[:count]

def main():
    os.makedirs("data/raw", exist_ok=True)
    all_data = []

    for app_name, app_id in APPS.items():
        print(f"\nFetching: {app_name}")
        app_reviews = fetch_app_reviews(app_id, app_name, REVIEWS_PER_APP)
        all_data.extend(app_reviews)

    with open("data/raw/all_reviews.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print(f"\nTotal reviews collected: {len(all_data)}")

if __name__ == "__main__":
    main()