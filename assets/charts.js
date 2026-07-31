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

function ctxFor(canvasId) {
  return document.getElementById(canvasId).getContext('2d');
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
  return new Chart(ctxFor(canvasId), {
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
  return new Chart(ctxFor(canvasId), {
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
  return new Chart(ctxFor(canvasId), {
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
  return new Chart(ctxFor(canvasId), {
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
  return new Chart(ctxFor(canvasId), {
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
  return new Chart(ctxFor(canvasId), {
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
