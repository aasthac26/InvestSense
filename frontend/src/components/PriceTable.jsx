function PriceTable({ symbol, latestPrice, change, pctChange, exchange }) {
  const isPositive = change >= 0;
  const currencySymbol = exchange === "NSE" || exchange === "BSE" ? "₹" : "$";

  return (
    <div className="price-table">
      <div className="price-header">
        <span className="price-symbol">{symbol}</span>
        <span className="price-value">{currencySymbol}{latestPrice.toFixed(2)}</span>
      </div>
      <div className={`price-change ${isPositive ? "positive" : "negative"}`}>
        {isPositive ? "+" : ""}{currencySymbol}{change.toFixed(2)} ({isPositive ? "+" : ""}{pctChange.toFixed(2)}%)
      </div>
    </div>
  );
}

export default PriceTable;