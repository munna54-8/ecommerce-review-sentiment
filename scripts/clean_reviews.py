import json
import pandas as pd

with open("data/raw/all_reviews.json", "r", encoding="utf-8") as f:
    data = json.load(f)

df = pd.DataFrame(data)
print(f"Raw rows: {len(df)}")

df = df.drop_duplicates(subset=["app", "text"])
df = df.dropna(subset=["text"])
df = df[df["text"].str.strip().str.len() > 3]  # drop near-empty reviews like "ok" isn't excluded, just truly blank/junk ones

df.to_csv("data/clean/reviews_clean.csv", index=False)

print(f"Cleaned rows: {len(df)}")
print(f"\nReviews per app:\n{df['app'].value_counts().to_string()}")
print(f"\nRating distribution:\n{df['rating'].value_counts().sort_index().to_string()}")