import os
import json
import time
import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

df = pd.read_csv("data/clean/reviews_tagged.csv")
df["themes"] = df["themes"].apply(eval)

unmatched = df[(df["is_negative"] == True) & (df["themes"].apply(len) == 0)].copy()
print(f"Unmatched negative reviews to classify: {len(unmatched)}")

THEME_LIST = ["Delivery delay", "Product quality", "Fake/counterfeit", "Refund/return issues",
              "Customer service", "App/payment bugs", "Fraud/scam", "Overpricing/deceptive pricing", "Other"]

MODEL_NAME = "gemini-flash-latest"  # confirmed working in test_gemini.py
BATCH_SIZE = 15
results = []

for start in range(0, len(unmatched), BATCH_SIZE):
    batch = unmatched.iloc[start:start + BATCH_SIZE]
    numbered_reviews = "\n".join([f"{i}: {row['text']}" for i, (_, row) in enumerate(batch.iterrows())])

    prompt = f"""Classify each numbered customer review below into exactly one category from this list: {THEME_LIST}.
Reviews may be in English, Hindi, or Hinglish (mixed). Return ONLY a JSON object mapping each number to one category, nothing else.

Reviews:
{numbered_reviews}"""

    success = False
    attempts = 0
    while not success and attempts < 3:
        attempts += 1
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            text = response.text.strip()
            if text.startswith("```"):
                text = text.split("```")[1].replace("json", "", 1).strip()
            classifications = json.loads(text)

            for i, (idx, row) in enumerate(batch.iterrows()):
                results.append({
                    "app": row["app"],
                    "text": row["text"],
                    "llm_theme": classifications.get(str(i), "Other")
                })
            print(f"Batch {start}-{start+len(batch)}: classified successfully")
            success = True
        except Exception as e:
            error_str = str(e)
            if "429" in error_str:
                print(f"Batch {start}-{start+len(batch)}: rate limited, waiting 30s before retry {attempts}/3")
                time.sleep(30)
            else:
                print(f"Batch {start}-{start+len(batch)}: failed ({error_str[:150]})")
                break

    time.sleep(13)  # stay under the confirmed 5 RPM limit

llm_df = pd.DataFrame(results)
llm_df.to_csv("data/clean/llm_classified.csv", index=False)

if len(llm_df) > 0:
    print(f"\nTotal classified: {len(llm_df)}")
    print("\n=== LLM-CLASSIFIED THEME DISTRIBUTION ===")
    print(llm_df["llm_theme"].value_counts().to_string())
else:
    print("\nNo reviews were successfully classified — check the errors above.")