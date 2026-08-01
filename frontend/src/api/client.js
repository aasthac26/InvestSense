/**
 * client.js
 *
 * Single place that knows how to talk to the FastAPI backend for the
 * stock insight dashboard.
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

/**
 * Fetches the full analysis for a stock symbol: chart data, anomaly
 * detection results, model validation metrics, and AI-generated insights.
 */
export async function analyzeStock(symbol, exchange = null) {
  const url = exchange
    ? `${API_BASE_URL}/stocks/${symbol}/analyze?exchange=${exchange}`
    : `${API_BASE_URL}/stocks/${symbol}/analyze`;
  const response = await fetch(url);
  const data = await response.json();

  if (!response.ok) {
    const message = typeof data.detail === "string" ? data.detail : "Analysis failed";
    throw new Error(message);
  }

  return data;
}

export async function getWatchlist() {
  const response = await fetch(`${API_BASE_URL}/watchlist/`);
  if (!response.ok) throw new Error("Failed to fetch watchlist");
  return response.json();
}

export async function addToWatchlist(symbol) {
  const response = await fetch(`${API_BASE_URL}/watchlist/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ symbol }),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Failed to add to watchlist");
  }
  return data;
}

export async function removeFromWatchlist(symbol) {
  const response = await fetch(`${API_BASE_URL}/watchlist/${symbol}`, {
    method: "DELETE",
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Failed to remove from watchlist");
  }
  return data;
}

export async function checkHealth() {
  try {
    const response = await fetch(`${API_BASE_URL}/health`);
    return response.ok;
  } catch {
    return false;
  }
}

export async function searchSymbols(query) {
  if (!query || query.trim().length < 1) return [];
  const response = await fetch(`${API_BASE_URL}/stocks/search?query=${encodeURIComponent(query)}`);
  if (!response.ok) return [];
  const data = await response.json();
  return data.results || [];
}