import { useEffect, useState } from "react";
import { getWatchlist, addToWatchlist, removeFromWatchlist } from "../api/client";

function Watchlist({ onSelectSymbol }) {
  const [items, setItems] = useState([]);
  const [newSymbol, setNewSymbol] = useState("");
  const [error, setError] = useState(null);

  const loadWatchlist = async () => {
    try {
      const data = await getWatchlist();
      setItems(data);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadWatchlist();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!newSymbol.trim()) return;
    try {
      await addToWatchlist(newSymbol.trim().toUpperCase());
      setNewSymbol("");
      loadWatchlist();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleRemove = async (symbol) => {
    try {
      await removeFromWatchlist(symbol);
      loadWatchlist();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="card watchlist-card">
      <h3>Watchlist</h3>

      <form onSubmit={handleAdd} className="watchlist-add-form">
        <input
          type="text"
          value={newSymbol}
          onChange={(e) => setNewSymbol(e.target.value)}
          placeholder="Add symbol..."
        />
        <button type="submit">Add</button>
      </form>

      {error && <p className="watchlist-error">{error}</p>}

      {items.length === 0 ? (
        <p className="empty-note">No stocks in watchlist yet</p>
      ) : (
        <ul className="watchlist-items">
          {items.map((item) => (
            <li key={item.symbol}>
              <button className="watchlist-symbol" onClick={() => onSelectSymbol(item.symbol)}>
                {item.symbol}
              </button>
              <button className="watchlist-remove" onClick={() => handleRemove(item.symbol)}>
                ✕
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default Watchlist;