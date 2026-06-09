# 📰 WebScraperProject — News Headlines Scraper

A Python web scraper that collects top headlines from **Hacker News**, **BBC News**, and **The Guardian**, saves them to a structured CSV dataset, and provides optional exploratory data analysis.

---

## 🗂 Project Structure

```
WebScraperProject/
├── README.md              # You are here
├── requirements.txt       # Python dependencies
├── scraper.py             # Main scraping logic
├── utils.py               # Helper functions (cleaning, saving)
├── data/
│   └── headlines.csv      # Output dataset (generated after running)
├── notebooks/
│   └── analysis.ipynb     # EDA & visualization notebook
└── demo_video/            # Folder for LinkedIn demo recording
```

---

## ⚙️ Setup

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd WebScraperProject
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🚀 Usage

### Run the Scraper

```bash
python scraper.py
```

This will:
1. Fetch headlines from three news sources
2. Clean and deduplicate the results
3. Save everything to `data/headlines.csv`

**Sample output:**

```
🚀 Starting Web Scraper...

🔍 Scraping Hacker News...
📰 Hacker News: found 30 headlines
🔍 Scraping BBC News...
📰 BBC News: found 22 headlines
🔍 Scraping The Guardian...
📰 The Guardian: found 18 headlines

📊 Total headlines collected: 70
✅ Saved 70 records to data/headlines.csv

✨ Done!
```

### Output Format

The CSV file contains three columns:

| Column   | Description                        |
|----------|------------------------------------|
| `title`  | Cleaned headline text              |
| `link`   | URL to the original article        |
| `source` | Name of the news source            |

---

## 📊 Optional Analysis

Open `notebooks/analysis.ipynb` in Jupyter to explore the scraped data:

```bash
jupyter notebook notebooks/analysis.ipynb
```

The notebook includes:
- Headline count by source
- Word frequency analysis
- Bar charts and word clouds

---

## 🛠 Tech Stack

| Tool             | Purpose                  |
|------------------|--------------------------|
| `requests`       | HTTP requests            |
| `beautifulsoup4` | HTML parsing             |
| `pandas`         | Data manipulation & CSV  |
| `matplotlib`     | Visualization            |
| `wordcloud`      | Word cloud generation    |
| `lxml`           | Fast HTML parser backend |

---

## 📌 Notes

- The scraper includes a **1-second polite delay** between requests to avoid overloading servers.
- A realistic **User-Agent header** is used to mimic browser requests.
- Output encoding is **UTF-8-sig** for smooth Excel compatibility.
- Website layouts may change over time — if a scraper returns 0 results, the HTML selectors may need updating.

---

## 📄 License

This project is for educational and portfolio purposes.
