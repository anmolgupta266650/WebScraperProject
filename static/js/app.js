/**
 * app.js — Client-side logic for the Web Scraper Dashboard.
 *
 * Handles API calls, table rendering, chart rendering, filtering,
 * animated counters, and toast notifications.
 */

// ─── State ──────────────────────────────────────────────────────────────────────

let allHeadlines = [];
let currentFilter = "";
let sourceChart = null;
let wordsChart = null;

// ─── Init ───────────────────────────────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
  loadData();
});

/**
 * Load headlines and stats on page load.
 */
async function loadData() {
  try {
    const [headlinesRes, statsRes] = await Promise.all([
      fetch("/api/headlines"),
      fetch("/api/stats"),
    ]);

    const headlinesData = await headlinesRes.json();
    const statsData = await statsRes.json();

    allHeadlines = headlinesData.headlines || [];
    renderTable(allHeadlines);
    renderStats(statsData);
    renderCharts(statsData);
  } catch (err) {
    console.error("Failed to load data:", err);
  }
}

// ─── Scrape ─────────────────────────────────────────────────────────────────────

async function startScrape() {
  const btn = document.getElementById("scrapeBtn");
  const heroSection = document.querySelector(".hero");

  // Set loading state
  btn.classList.add("loading");
  btn.disabled = true;
  heroSection.classList.add("scraping");

  showToast("info", "Scraping in progress... This may take a few seconds.");

  try {
    const res = await fetch("/api/scrape", { method: "POST" });
    const data = await res.json();

    if (data.success) {
      showToast(
        "success",
        `Scraped ${data.total} headlines from ${Object.keys(data.sources).length} sources!`
      );
      // Reload data
      await loadData();
    } else {
      showToast("error", "Scraping failed. Check server logs.");
    }
  } catch (err) {
    showToast("error", `Network error: ${err.message}`);
  } finally {
    btn.classList.remove("loading");
    btn.disabled = false;
    heroSection.classList.remove("scraping");
  }
}

// ─── Stats ──────────────────────────────────────────────────────────────────────

function renderStats(stats) {
  animateCounter("statTotal", stats.total || 0);
  animateCounter("statSources", Object.keys(stats.sources || {}).length);
  animateCounter("statAvgLength", stats.avg_title_length || 0, true);
  animateCounter("statAvgWords", stats.avg_word_count || 0, true);
}

/**
 * Animate a number counting up from 0.
 */
function animateCounter(elementId, target, isFloat = false) {
  const el = document.getElementById(elementId);
  if (!el) return;

  const duration = 800;
  const steps = 40;
  const stepDuration = duration / steps;
  let current = 0;
  const increment = target / steps;

  const timer = setInterval(() => {
    current += increment;
    if (current >= target) {
      current = target;
      clearInterval(timer);
    }
    el.textContent = isFloat
      ? current.toFixed(1)
      : Math.round(current).toLocaleString();
  }, stepDuration);
}

// ─── Table ──────────────────────────────────────────────────────────────────────

function renderTable(headlines) {
  const tbody = document.getElementById("headlinesBody");
  const countBadge = document.getElementById("headlineCount");

  if (!tbody) return;

  countBadge.textContent = headlines.length;

  if (headlines.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="4">
          <div class="empty-state">
            <div class="empty-state-icon">&#128240;</div>
            <div class="empty-state-text">No headlines yet</div>
            <div class="empty-state-sub">Click "Scrape Now" to fetch the latest news headlines</div>
          </div>
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = headlines
    .map(
      (h, i) => `
    <tr>
      <td class="td-index">${i + 1}</td>
      <td class="td-title">${escapeHtml(h.title)}</td>
      <td>
        <span class="source-badge" data-source="${escapeHtml(h.source)}">
          ${escapeHtml(h.source)}
        </span>
      </td>
      <td class="td-link">
        ${
          h.link
            ? `<a href="${escapeHtml(h.link)}" target="_blank" rel="noopener">
                Visit &#x2197;
              </a>`
            : '<span style="color: var(--text-muted)">--</span>'
        }
      </td>
    </tr>
  `
    )
    .join("");
}

/**
 * Filter headlines by source.
 */
function filterBySource(source, btnElement) {
  currentFilter = source;

  // Update active tab
  document.querySelectorAll(".filter-tab").forEach((tab) => {
    tab.classList.remove("active");
  });
  btnElement.classList.add("active");

  // Filter data
  const filtered = source
    ? allHeadlines.filter((h) => h.source === source)
    : allHeadlines;

  renderTable(filtered);
}

// ─── Charts ─────────────────────────────────────────────────────────────────────

function renderCharts(stats) {
  renderSourceChart(stats.sources || {});
  renderWordsChart(stats.top_words || []);
}

function renderSourceChart(sources) {
  const ctx = document.getElementById("sourceChart");
  if (!ctx) return;

  const labels = Object.keys(sources);
  const data = Object.values(sources);
  const colors = ["#f59e0b", "#ef4444", "#00d4ff", "#8b5cf6", "#10b981"];

  if (sourceChart) sourceChart.destroy();

  sourceChart = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels,
      datasets: [
        {
          data,
          backgroundColor: colors.slice(0, labels.length),
          borderColor: "rgba(10, 10, 20, 0.8)",
          borderWidth: 3,
          hoverOffset: 8,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      cutout: "65%",
      plugins: {
        legend: {
          position: "bottom",
          labels: {
            color: "#8888aa",
            font: { family: "Inter", size: 12, weight: 500 },
            padding: 16,
            usePointStyle: true,
            pointStyleWidth: 10,
          },
        },
        tooltip: {
          backgroundColor: "rgba(15, 15, 30, 0.95)",
          titleColor: "#f0f0f8",
          bodyColor: "#8888aa",
          borderColor: "rgba(255,255,255,0.06)",
          borderWidth: 1,
          cornerRadius: 8,
          padding: 12,
          titleFont: { family: "Inter", weight: 600 },
          bodyFont: { family: "Inter" },
        },
      },
    },
  });
}

function renderWordsChart(topWords) {
  const ctx = document.getElementById("wordsChart");
  if (!ctx || topWords.length === 0) return;

  const labels = topWords.map((w) => w.word);
  const data = topWords.map((w) => w.count);

  if (wordsChart) wordsChart.destroy();

  // Create gradient colors for bars
  const barColors = data.map((_, i) => {
    const ratio = i / data.length;
    const r = Math.round(0 + ratio * 139);
    const g = Math.round(212 - ratio * 120);
    const b = Math.round(255 - ratio * 9);
    return `rgba(${r}, ${g}, ${b}, 0.8)`;
  });

  wordsChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Frequency",
          data,
          backgroundColor: barColors,
          borderColor: barColors.map((c) => c.replace("0.8", "1")),
          borderWidth: 1,
          borderRadius: 6,
          borderSkipped: false,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "rgba(15, 15, 30, 0.95)",
          titleColor: "#f0f0f8",
          bodyColor: "#8888aa",
          borderColor: "rgba(255,255,255,0.06)",
          borderWidth: 1,
          cornerRadius: 8,
          padding: 12,
          titleFont: { family: "Inter", weight: 600 },
          bodyFont: { family: "Inter" },
        },
      },
      scales: {
        x: {
          grid: { color: "rgba(255,255,255,0.04)", drawBorder: false },
          ticks: {
            color: "#555570",
            font: { family: "Inter", size: 11 },
          },
        },
        y: {
          grid: { display: false },
          ticks: {
            color: "#8888aa",
            font: { family: "Inter", size: 12, weight: 500 },
          },
        },
      },
    },
  });
}

// ─── Download ───────────────────────────────────────────────────────────────────

function downloadCSV() {
  if (allHeadlines.length === 0) {
    showToast("error", "No data to download. Run a scrape first.");
    return;
  }
  window.open("/api/download", "_blank");
  showToast("success", "Download started!");
}

// ─── Toast Notifications ────────────────────────────────────────────────────────

function showToast(type, message) {
  const container = document.getElementById("toastContainer");
  if (!container) return;

  const icons = {
    success: "&#10003;",
    error: "&#10007;",
    info: "&#8505;",
  };

  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.innerHTML = `
    <span class="toast-icon">${icons[type] || icons.info}</span>
    <span class="toast-message">${message}</span>
    <button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
  `;

  container.appendChild(toast);

  // Auto-remove after 4s
  setTimeout(() => {
    if (toast.parentElement) {
      toast.style.animation = "slideOut 0.3s forwards";
      setTimeout(() => toast.remove(), 300);
    }
  }, 4000);
}

// ─── Utilities ──────────────────────────────────────────────────────────────────

function escapeHtml(text) {
  if (!text) return "";
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
