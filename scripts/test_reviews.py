from google_play_scraper import reviews, Sort

result, continuation_token = reviews(
    "com.flipkart.android",
    lang="en",
    country="in",
    sort=Sort.NEWEST,
    count=20
)

print(f"Reviews pulled: {len(result)}")
for r in result[:5]:
    print(f"\nRating: {r['score']}")
    print(f"Text: {r['content'][:150]}")