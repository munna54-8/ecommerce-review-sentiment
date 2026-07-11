# What Indian Shoppers Actually Complain About: Cross-App Review Analysis

## Problem
Star ratings tell you *how* users feel, not *why*. This project pulls real Google Play reviews across India's top shopping apps and extracts genuine complaint themes — including Hinglish (code-mixed Hindi-English) text that standard English-only sentiment tools typically misread or ignore entirely.

## Data source & collection method
1,434 Google Play Store reviews collected via the `google-play-scraper` Python library across 4 apps: Flipkart, Amazon Shopping, Meesho, and Blinkit — not scraped from a website, not a static dataset.

## Approach
- `google-play-scraper` (Python) to pull reviews with pagination
- Pandas for cleaning and deduplication
- A hybrid two-stage theme-extraction pipeline:
  1. Keyword matching (English + common Hinglish phrasing) — tagged 277 of 532 negative reviews directly
  2. Gemini API (free tier) classification on the 325 reviews the keyword pass missed — including genuinely Hinglish text — successfully classifying 300 of them
- Normalized complaint shares per app (not raw counts) so apps with different review volumes are fairly comparable

## Key findings
- **Flipkart's complaints are unusually concentrated: 30% are delivery delay** — a sharper, more specific weak point than any other app shows in a single category
- **Amazon Shopping's top complaint is customer service (23%), not delivery — and Amazon accounts for 67% of all fraud/scam-tagged complaints** across the 4 apps, a real counter-narrative given its trust-focused reputation
- **Blinkit shows delivery delay and product quality roughly tied as top issues** — consistent with the operational strain of a quick-commerce, perishables-heavy model
- Delivery delay, customer service, and refund/return issues together account for 58% of all tagged complaints platform-wide
- 85% of all reviews are 1-star or 5-star — reviews mostly happen at emotional extremes

## Methodology honesty
577 negative reviews were theme-tagged; 86 (15%) remained in "Other" even after LLM classification — genuine complaints that don't cleanly fit a predefined category, reported as-is rather than forced into a bucket that doesn't fit.

## Tools
Python, Pandas, google-play-scraper, Gemini API, Chart.js

## Dashboard
https://munna54-8.github.io/ecommerce-review-sentiment/dashboard/ecommerce_review_dashboard.html