"""
utils.py — Helper functions for the Web Scraper Project.

Contains reusable utilities for text cleaning and CSV saving.
"""

import os
import re
import pandas as pd


def clean_text(text: str) -> str:
    """
    Strip unwanted characters and normalize whitespace in scraped text.

    Args:
        text: Raw text extracted from HTML elements.

    Returns:
        Cleaned, single-line string with normalized whitespace.
    """
    if not text:
        return ""

    # Remove non-breaking spaces, zero-width chars, and other unicode junk
    text = text.replace("\xa0", " ")
    text = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", text)

    # Collapse all whitespace (tabs, newlines, multiple spaces) into single spaces
    text = re.sub(r"\s+", " ", text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text


def save_to_csv(data: list[dict], filename: str) -> str:
    """
    Convert a list of dictionaries to a CSV file using pandas.

    Args:
        data: List of dicts, each representing one scraped record.
              Expected keys: 'title', 'link', 'source'.
        filename: Path to the output CSV file (e.g. 'data/headlines.csv').

    Returns:
        Absolute path of the saved CSV file.

    Raises:
        ValueError: If data is empty.
    """
    if not data:
        raise ValueError("No data to save — the scraped results list is empty.")

    # Ensure the parent directory exists
    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)

    df = pd.DataFrame(data)
    df.to_csv(filename, index=False, encoding="utf-8-sig")

    abs_path = os.path.abspath(filename)
    print(f"[OK] Saved {len(df)} records to {abs_path}")
    return abs_path
