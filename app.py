"""
app.py — Flask web server for the Web Scraper Dashboard.

Provides API endpoints for scraping, viewing, filtering, and downloading headlines.
"""

import os
import re
from collections import Counter

import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file

from scraper import scrape_hacker_news, scrape_bbc_news, scrape_guardian
from utils import clean_text, save_to_csv

app = Flask(__name__)

DATA_FILE = "data/headlines.csv"

# ─── Stop words for word frequency analysis ──────────────────────────────────────

STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "has", "have", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "it", "its", "this", "that", "these", "those",
    "i", "you", "he", "she", "we", "they", "my", "your", "his", "her",
    "our", "their", "not", "no", "as", "how", "what", "who", "which",
    "when", "where", "why", "all", "can", "up", "out", "about", "over",
    "after", "new", "says", "said", "more", "than", "into", "just", "us",
    "been", "being", "also", "other", "some", "any", "each", "every",
}


# ─── Routes ──────────────────────────────────────────────────────────────────────


@app.route("/")
def index():
    """Serve the main dashboard page."""
    return render_template("index.html")


@app.route("/api/scrape", methods=["POST"])
def api_scrape():
    """
    Run all scrapers, save results, and return JSON summary.
    """
    all_headlines = []

    scrapers = [
        ("Hacker News", scrape_hacker_news),
        ("BBC News", scrape_bbc_news),
        ("The Guardian", scrape_guardian),
    ]

    source_counts = {}
    for name, scraper_fn in scrapers:
        results = scraper_fn()
        source_counts[name] = len(results)
        all_headlines.extend(results)

    if all_headlines:
        save_to_csv(all_headlines, DATA_FILE)

    return jsonify({
        "success": True,
        "total": len(all_headlines),
        "sources": source_counts,
    })


@app.route("/api/headlines")
def api_headlines():
    """
    Return headlines as JSON. Supports ?source= filter.
    """
    if not os.path.exists(DATA_FILE):
        return jsonify({"headlines": [], "total": 0})

    df = pd.read_csv(DATA_FILE)

    # Optional source filter
    source_filter = request.args.get("source", "").strip()
    if source_filter:
        df = df[df["source"] == source_filter]

    # Replace NaN with empty strings for JSON serialization
    df = df.fillna("")

    headlines = df.to_dict(orient="records")
    return jsonify({
        "headlines": headlines,
        "total": len(headlines),
    })


@app.route("/api/stats")
def api_stats():
    """
    Return statistics: counts per source, top words, average lengths.
    """
    if not os.path.exists(DATA_FILE):
        return jsonify({
            "total": 0,
            "sources": {},
            "top_words": [],
            "avg_title_length": 0,
            "avg_word_count": 0,
        })

    df = pd.read_csv(DATA_FILE)

    # Source counts
    source_counts = df["source"].value_counts().to_dict()

    # Word frequency
    all_words = []
    for title in df["title"].dropna():
        words = re.findall(r"[a-zA-Z']+", title.lower())
        all_words.extend(
            w for w in words if w not in STOP_WORDS and len(w) > 2
        )
    top_words = Counter(all_words).most_common(15)

    # Length stats
    df["title_length"] = df["title"].str.len()
    df["word_count"] = df["title"].str.split().str.len()

    return jsonify({
        "total": len(df),
        "sources": source_counts,
        "top_words": [{"word": w, "count": c} for w, c in top_words],
        "avg_title_length": round(df["title_length"].mean(), 1),
        "avg_word_count": round(df["word_count"].mean(), 1),
    })


@app.route("/api/download")
def api_download():
    """
    Download the headlines CSV file.
    """
    if not os.path.exists(DATA_FILE):
        return jsonify({"error": "No data file found. Run a scrape first."}), 404

    return send_file(
        os.path.abspath(DATA_FILE),
        mimetype="text/csv",
        as_attachment=True,
        download_name="headlines.csv",
    )


# ─── Main ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    app.run(debug=True, port=5000)
