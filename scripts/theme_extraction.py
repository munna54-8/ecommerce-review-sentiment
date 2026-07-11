import pandas as pd
import re

df = pd.read_csv("data/clean/reviews_clean.csv")

# Complaint categories, English + common Hinglish/code-mixed phrasing
THEMES = {
    "Delivery delay": ["late delivery", "delivery late", "not delivered", "delay", "der se", "abhi tak nahi aaya", "not received", "still not delivered"],
    "Product quality": ["damaged", "kharab", "defective", "poor quality", "bad quality", "not working", "broken"],
    "Fake/counterfeit": ["fake product", "duplicate", "nakli", "not original", "counterfeit"],
    "Refund/return issues": ["refund", "paisa wapas", "return nahi", "refund nahi mila", "money back", "return policy"],
    "Customer service": ["customer care", "customer service", "no response", "support nahi", "rude behaviour", "koi reply nahi"],
    "App/payment bugs": ["app crash", "payment failed", "app hang", "not opening", "bug", "error aa raha", "login issue"],
    "Fraud/scam": ["scam", "fraud", "cheating", "dhoka", "paisa le liya"],
    "Overpricing/deceptive pricing": ["overpriced", "price zyada", "fake discount", "price cheating"],
}

def tag_themes(text):
    if not isinstance(text, str):
        return []
    text_lower = text.lower()
    matched = [theme for theme, keywords in THEMES.items() if any(kw in text_lower for kw in keywords)]
    return matched

df["themes"] = df["text"].apply(tag_themes)
df["is_negative"] = df["rating"] <= 2

negative_df = df[df["is_negative"]].copy()
print(f"Negative reviews (1-2 stars): {len(negative_df)}")
print(f"Negative reviews matched to at least one theme: {(negative_df['themes'].str.len() > 0).sum()}")

exploded = negative_df.explode("themes").dropna(subset=["themes"])

theme_by_app = exploded.groupby(["app", "themes"]).size().unstack(fill_value=0)
print("\n=== COMPLAINT THEMES BY APP (count of negative reviews mentioning each) ===")
print(theme_by_app.to_string())

theme_overall = exploded["themes"].value_counts()
print("\n=== OVERALL COMPLAINT THEME RANKING ===")
print(theme_overall.to_string())

# Bimodal rating pattern, quantified
rating_counts = df["rating"].value_counts().sort_index()
extreme_pct = round(100 * (rating_counts.get(1, 0) + rating_counts.get(5, 0)) / len(df), 1)
print(f"\n=== RATING POLARIZATION ===")
print(f"Reviews that are 1-star or 5-star (vs. 2/3/4): {extreme_pct}%")

df.to_csv("data/clean/reviews_tagged.csv", index=False)
theme_by_app.to_csv("data/clean/theme_by_app.csv")