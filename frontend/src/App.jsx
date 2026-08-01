import { useState } from "react";
import StockSearch from "./components/StockSearch";
import CandlestickChart from "./components/CandlestickChart";
import PriceTable from "./components/PriceTable";
import InsightPanel from "./components/InsightPanel";
import Watchlist from "./components/Watchlist";
import { analyzeStock } from "./api/client";
import "./styles/index.css";

function App() {
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async (symbol, exchange = null) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await analyzeStock(symbol, exchange);
      setResult(data);
    } catch (err) {
      setError(err.message);
      setResult(null);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>Stock Insight Dashboard</h1>
        <p>AI-powered anomaly detection and trend analysis</p>
      </header>

      <main className="app-main">
        <div className="top-row">
          <StockSearch onAnalyze={handleAnalyze} isLoading={isLoading} />
        </div>

        <div className="content-grid">
          <div className="main-column">
            {isLoading && <div className="loading-state"><div className="spinner" /><p>Fetching data, running models...</p></div>}

            {error && <div className="error-state"><p>⚠️ {error}</p></div>}

            {result && !isLoading && (
              <>
                <PriceTable
                  symbol={result.symbol}
                  latestPrice={result.latest_price}
                  change={result.change}
                  pctChange={result.pct_change}
                  exchange={result.exchange}
/>
                <CandlestickChart chartData={result.chart_data} anomalyDates={result.anomaly_dates} />
                <InsightPanel
                  insights={result.insights}
                  modelValidation={result.model_validation}
                  allTimeAnomalyCount={result.all_time_anomaly_count}
                />
              </>
            )}

            {!result && !isLoading && !error && (
              <div className="empty-state">
                <p>Search for a stock symbol to get started</p>
              </div>
            )}
          </div>

          <div className="side-column">
            <Watchlist onSelectSymbol={handleAnalyze} />
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;