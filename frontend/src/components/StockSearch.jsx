import { useState, useEffect, useRef } from "react";
import { searchSymbols } from "../api/client";

function StockSearch({ onAnalyze, isLoading }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const [isSearching, setIsSearching] = useState(false);
  const [selectedExchange, setSelectedExchange] = useState(null);
  const [selectedSymbol, setSelectedSymbol] = useState(null);
  const debounceRef = useRef(null);
  const containerRef = useRef(null);

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);

    if (query.trim().length < 1) {
      setResults([]);
      return;
    }

    debounceRef.current = setTimeout(async () => {
      setIsSearching(true);
      try {
        const data = await searchSymbols(query.trim());
        setResults(data);
        setShowDropdown(true);
      } catch {
        setResults([]);
      } finally {
        setIsSearching(false);
      }
    }, 300);

    return () => clearTimeout(debounceRef.current);
  }, [query]);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setShowDropdown(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleSelect = (result) => {
    setQuery(`${result.symbol} - ${result.instrument_name}`);
    setSelectedSymbol(result.symbol);
    setSelectedExchange(result.exchange || null);
    setShowDropdown(false);
    onAnalyze(result.symbol, result.exchange || null);
  };

  const handleManualSubmit = (e) => {
    e.preventDefault();
    const rawSymbol = query.split(" - ")[0].trim().toUpperCase();
    if (!rawSymbol) return;
    setShowDropdown(false);

    // If this matches the last selected dropdown item, reuse its exchange.
    // Otherwise (user typed a fresh ticker manually), no exchange info.
    const exchangeToUse = rawSymbol === selectedSymbol ? selectedExchange : null;
    onAnalyze(rawSymbol, exchangeToUse);
  };

  // Reset selection tracking if the user edits the text after picking a result
  const handleChange = (e) => {
    setQuery(e.target.value);
    if (selectedSymbol) {
      setSelectedSymbol(null);
      setSelectedExchange(null);
    }
  };

  return (
    <div className="stock-search-container" ref={containerRef}>
      <form onSubmit={handleManualSubmit} className="stock-search">
        <input
          type="text"
          value={query}
          onChange={handleChange}
          onFocus={() => results.length > 0 && setShowDropdown(true)}
          placeholder="Search company name or ticker (e.g. Apple, Reliance, TCS)"
          disabled={isLoading}
        />
        <button type="submit" disabled={!query.trim() || isLoading}>
          {isLoading ? "Analyzing..." : "Analyze"}
        </button>
      </form>

      {showDropdown && results.length > 0 && (
        <ul className="search-dropdown">
          {results.map((r) => (
            <li key={`${r.symbol}-${r.exchange}`} onClick={() => handleSelect(r)}>
              <span className="dropdown-symbol">{r.symbol}</span>
              <span className="dropdown-name">{r.instrument_name}</span>
              <span className="dropdown-exchange">{r.exchange}</span>
            </li>
          ))}
        </ul>
      )}

      {isSearching && <p className="search-loading">Searching...</p>}
    </div>
  );
}

export default StockSearch;