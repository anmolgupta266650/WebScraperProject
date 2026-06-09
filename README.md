# WebScraperProject — News Headlines Scraper & Dashboard

A Python web scraper that collects top headlines from **Hacker News**, **BBC News**, and **The Guardian**, with a **beautiful web dashboard** to scrape, visualize, filter, and export data — all in your browser.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web_App-black?logo=flask)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup4-Scraper-green)
![Chart.js](https://img.shields.io/badge/Chart.js-Visualizations-orange?logo=chartdotjs)

---

## Quick Start (Run from GitHub)

**Clone and run in 4 commands:**

```bash
# 1. Clone the repo
git clone https://github.com/anmolgupta266650/WebScraperProject.git
cd WebScraperProject

# 2. Create virtual environment
python -m venv venv

# 3. Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 4. Install dependencies & run
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser!

---

## Features

| Feature | Description |
|---------|-------------|
| **One-Click Scraping** | Hit "Scrape Now" to fetch live headlines from 3 sources |
| **Interactive Dashboard** | Dark-themed UI with glassmorphism cards & smooth animations |
| **Charts & Analytics** | Source distribution (doughnut) + word frequency (bar chart) |
| **Filter by Source** | Toggle between All, Hacker News, BBC News, The Guardian |
| **CSV Export** | Download the full dataset as a CSV file |
| **CLI Mode** | Run `python scraper.py` for command-line scraping |

---

## Project Structure

```
WebScraperProject/
├── app.py                 # Flask web server (dashboard)
├── scraper.py             # Main scraping logic
├── utils.py               # Helper functions (cleaning, saving)
├── requirements.txt       # Python dependencies
├── README.md              # You are here
│
├── templates/
│   └── index.html         # Dashboard HTML
├── static/
│   ├── css/style.css      # Dark theme styling
│   └── js/app.js          # Charts, filtering, animations
│
├── data/
│   └── headlines.csv      # Output dataset (generated after scraping)
├── notebooks/
│   └── analysis.ipynb     # Optional: EDA & visualization
└── demo_video/            # Folder for LinkedIn demo recording
```

---

## Usage

### Web Dashboard (Recommended)

```bash
python app.py
```

Opens a local server at `http://127.0.0.1:5000` with:
- **Stats cards** — total headlines, sources, avg character/word count
- **Charts** — source distribution + top 15 words
- **Headlines table** — filterable, with clickable article links
- **Download button** — export to CSV

### Command-Line Only

```bash
python scraper.py
```

Scrapes headlines and saves directly to `data/headlines.csv`.

**Sample output:**
```
>> Starting Web Scraper...

>> Scraping Hacker News...
[+] Hacker News: found 28 headlines
>> Scraping BBC News...
[+] BBC News: found 41 headlines
>> Scraping The Guardian...
[+] The Guardian: found 155 headlines

>> Total headlines collected: 224
[OK] Saved 224 records to data/headlines.csv

>> Done!
```

### Jupyter Notebook (Optional)

```bash
pip install jupyter
jupyter notebook notebooks/analysis.ipynb
```

Includes word clouds, frequency plots, and length analysis.

---

## Output Format

The CSV file contains three columns:

| Column   | Description                        |
|----------|------------------------------------|
| `title`  | Cleaned headline text              |
| `link`   | URL to the original article        |
| `source` | Name of the news source            |

---

## Tech Stack

| Tool             | Purpose                     |
|------------------|-----------------------------|
| `Flask`          | Web server & API            |
| `requests`       | HTTP requests               |
| `beautifulsoup4` | HTML parsing                |
| `pandas`         | Data manipulation & CSV     |
| `Chart.js`       | Browser-based charts        |
| `matplotlib`     | Notebook visualization      |
| `wordcloud`      | Word cloud generation       |
| `lxml`           | Fast HTML parser backend    |

---

## API Endpoints

| Method | Endpoint          | Description                          |
|--------|-------------------|--------------------------------------|
| GET    | `/`               | Dashboard page                       |
| POST   | `/api/scrape`     | Trigger scraping, returns JSON       |
| GET    | `/api/headlines`  | Get headlines (optional `?source=`)  |
| GET    | `/api/stats`      | Get statistics & word frequencies    |
| GET    | `/api/download`   | Download CSV file                    |

---

## Notes

- The scraper includes a **1-second polite delay** between requests to avoid overloading servers.
- A realistic **User-Agent header** is used to mimic browser requests.
- Output encoding is **UTF-8-sig** for smooth Excel compatibility.
- Website layouts may change over time — if a scraper returns 0 results, the HTML selectors may need updating.

---

## License

This project is for educational and portfolio purposes.
