/* Shared Chart.js helpers for the European Bank churn dashboard. */

const PALETTE = {
  red: '#c0392b',
  darkRed: '#6b0a0a',
  orange: '#e67e22',
  gold: '#b8860b',
  green: '#1a6b3c',
  blue: '#2563eb',
  muted: '#5c5549',
  paper: '#f5f0e8',
  grid: '#ede8dc',
};

const BASE_OPTIONS = { responsive: true, maintainAspectRatio: false };

const LOG_PREFIX = '[churn-dashboard]';

function logError(context, error) {
  console.error(`${LOG_PREFIX} ${context}:`, error);
}

/** Replaces a chart's canvas with a visible, screen-reader announced failure notice. */
function showChartError(canvasId, error) {
  const canvas = document.getElementById(canvasId);
  const wrap = canvas && canvas.parentElement;
  if (!wrap) {
    // Without a canvas there is nowhere to anchor the notice, so fall back to
    // the page banner rather than leaving the failure invisible.
    showPageError(`A chart could not be rendered: ${error.message}`);
    return;
  }
  canvas.style.display = 'none';
  const box = document.createElement('div');
  box.className = 'chart-error';
  box.setAttribute('role', 'alert');
  const title = document.createElement('strong');
  title.textContent = 'Chart could not be rendered';
  const detail = document.createElement('span');
  detail.textContent = error.message;
  box.append(title, detail);
  wrap.appendChild(box);
}

/** Adds a page-level alert banner at the top of <main>. */
function showPageError(message) {
  const main = document.querySelector('main');
  if (!main) return;
  const banner = document.createElement('div');
  banner.className = 'page-error';
  banner.setAttribute('role', 'alert');
  banner.textContent = message;
  main.prepend(banner);
}

/**
 * Builds a chart, isolating failures: one broken chart must neither abort the
 * remaining charts on the page nor leave a blank canvas with no explanation.
 */
function renderChart(canvasId, config) {
  try {
    if (typeof Chart === 'undefined') {
      throw new Error('Chart.js library is unavailable.');
    }
    const canvas = document.getElementById(canvasId);
    if (!canvas) {
      throw new Error(`Canvas element "#${canvasId}" is missing from the page.`);
    }
    const ctx = canvas.getContext('2d');
    if (!ctx) {
      throw new Error(`2D rendering context unavailable for "#${canvasId}".`);
    }
    return new Chart(ctx, config);
  } catch (error) {
    logError(`failed to render chart "${canvasId}"`, error);
    showChartError(canvasId, error);
    return null;
  }
}

function reportChartLibraryAvailability() {
  if (!window.chartLibraryLoadFailed && typeof Chart !== 'undefined') return;
  const message = 'Chart.js could not be loaded, so the visualisations on this page are unavailable. '
    + 'The KPI cards and tables below are unaffected.';
  logError('chart library load', new Error(message));
  showPageError(message);
}

window.addEventListener('error', event => {
  logError('uncaught error', event.error || event.message);
});
window.addEventListener('unhandledrejection', event => {
  logError('unhandled promise rejection', event.reason);
});

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', reportChartLibraryAvailability);
} else {
  reportChartLibraryAvailability();
}

function legend({ position = 'top', size = 11, padding } = {}) {
  const labels = { font: { size } };
  if (padding !== undefined) labels.padding = padding;
  return { display: true, position, labels };
}

function tooltip(labelFn) {
  return { callbacks: { label: labelFn } };
}

function percentTooltip(prefix, decimals = 1) {
  return tooltip(ctx => `  ${prefix}: ${ctx.parsed.y.toFixed(decimals)}%`);
}

function seriesPercentTooltip(decimals = 1) {
  return tooltip(ctx => `  ${ctx.dataset.label}: ${ctx.parsed.y.toFixed(decimals)}%`);
}

function seriesCountTooltip() {
  return tooltip(ctx => `  ${ctx.dataset.label}: ${ctx.parsed.y.toLocaleString()}`);
}

function slicePercentTooltip(decimals = 1) {
  return tooltip(ctx => `  ${ctx.label}: ${ctx.parsed.toFixed(decimals)}%`);
}

function percentScales({ max, min = 0, beginAtZero = true, stacked = false } = {}) {
  return {
    y: {
      beginAtZero,
      min,
      max,
      stacked,
      ticks: { callback: v => v + '%' },
      grid: { color: PALETTE.grid },
    },
    x: { stacked, grid: { display: false } },
  };
}

/** Single-series bar chart of percentages, one colour per bar. */
function percentBarChart(canvasId, { labels, data, colors, max, tooltipPrefix = 'Churn', decimals = 1 }) {
  return renderChart(canvasId, {
    type: 'bar',
    data: { labels, datasets: [{ data, backgroundColor: colors, borderRadius: 4 }] },
    options: {
      ...BASE_OPTIONS,
      scales: percentScales({ max }),
      plugins: { legend: { display: false }, tooltip: percentTooltip(tooltipPrefix, decimals) },
    },
  });
}

/** Multi-series grouped bar chart of percentages. */
function groupedPercentBarChart(canvasId, { labels, datasets, max, legendSize = 10 }) {
  return renderChart(canvasId, {
    type: 'bar',
    data: {
      labels,
      datasets: datasets.map(d => ({ ...d, borderRadius: 3 })),
    },
    options: {
      ...BASE_OPTIONS,
      scales: percentScales({ max }),
      plugins: { legend: legend({ size: legendSize }), tooltip: seriesPercentTooltip() },
    },
  });
}

/** Stacked bar chart of absolute customer counts. */
function stackedCountBarChart(canvasId, { labels, datasets }) {
  return renderChart(canvasId, {
    type: 'bar',
    data: {
      labels,
      datasets: datasets.map(d => ({ ...d, borderRadius: 4, stack: 's' })),
    },
    options: {
      ...BASE_OPTIONS,
      scales: {
        y: { stacked: true, ticks: { callback: v => v.toLocaleString() }, grid: { color: PALETTE.grid } },
        x: { stacked: true, grid: { display: false } },
      },
      plugins: { legend: legend(), tooltip: seriesCountTooltip() },
    },
  });
}

/** Doughnut chart whose slices are percentages. */
function percentDoughnutChart(canvasId, { labels, data, colors, legendPadding = 8 }) {
  return renderChart(canvasId, {
    type: 'doughnut',
    data: { labels, datasets: [{ data, backgroundColor: colors, borderWidth: 0 }] },
    options: {
      ...BASE_OPTIONS,
      plugins: {
        legend: legend({ position: 'bottom', size: 10, padding: legendPadding }),
        tooltip: slicePercentTooltip(),
      },
    },
  });
}

/** Single-series filled line chart of percentages. */
function percentLineChart(canvasId, { labels, data, color, min, max, tooltipPrefix = 'Churn', decimals = 2 }) {
  return renderChart(canvasId, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        data,
        borderColor: color,
        backgroundColor: 'rgba(192,57,43,0.08)',
        borderWidth: 2.5,
        pointBackgroundColor: color,
        pointRadius: 6,
        fill: true,
        tension: 0.3,
      }],
    },
    options: {
      ...BASE_OPTIONS,
      scales: percentScales({ min, max, beginAtZero: false }),
      plugins: { legend: { display: false }, tooltip: percentTooltip(tooltipPrefix, decimals) },
    },
  });
}

/** Radar chart comparing normalized profiles. */
function profileRadarChart(canvasId, { labels, series }) {
  return renderChart(canvasId, {
    type: 'radar',
    data: {
      labels,
      datasets: series.map(s => ({
        label: s.label,
        data: s.data,
        borderColor: s.color,
        backgroundColor: s.fill,
        borderWidth: 2,
        pointBackgroundColor: s.color,
      })),
    },
    options: {
      ...BASE_OPTIONS,
      plugins: { legend: legend() },
      scales: { r: { grid: { color: PALETTE.grid }, ticks: { display: false } } },
    },
  });
}
