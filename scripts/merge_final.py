import pandas as pd

df = pd.read_csv("data/clean/reviews_tagged.csv")
df["themes"] = df["themes"].apply(eval)

llm_df = pd.read_csv("data/clean/llm_classified.csv")

# Keyword-tagged negative reviews (already had a theme)
keyword_tagged = df[(df["is_negative"] == True) & (df["themes"].apply(len) > 0)].copy()
keyword_exploded = keyword_tagged.explode("themes").rename(columns={"themes": "final_theme"})
keyword_exploded["source"] = "keyword"

# LLM-tagged reviews (filled the gap)
llm_final = llm_df.rename(columns={"llm_theme": "final_theme"})
llm_final["source"] = "llm"

combined = pd.concat([
    keyword_exploded[["app", "final_theme", "source"]],
    llm_final[["app", "final_theme", "source"]]
], ignore_index=True)

combined.to_csv("data/clean/final_theme_breakdown.csv", index=False)

print(f"Total theme-tagged negative reviews: {len(combined)}")
print(f"  From keyword matching: {(combined['source'] == 'keyword').sum()}")
print(f"  From LLM classification: {(combined['source'] == 'llm').sum()}")

print("\n=== FINAL COMBINED THEME RANKING (all negative reviews, keyword + LLM) ===")
print(combined["final_theme"].value_counts().to_string())

print("\n=== FINAL THEME BY APP ===")
by_app = combined.groupby(["app", "final_theme"]).size().unstack(fill_value=0)
print(by_app.to_string())