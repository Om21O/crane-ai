import { useEffect, useState } from "react";
import { fetchAlignmentHistory } from "../api";

export default function HistoryPanel() {
  const [items, setItems] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const load = async () => {
    try {
      setLoading(true);
      setError("");
      const data = await fetchAlignmentHistory(20);
      setItems(data.items || []);
    } catch (err) {
      setError(String(err.message || err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    const id = setInterval(load, 4000);
    return () => clearInterval(id);
  }, []);

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-900 p-5">
      <div className="mb-3 flex items-center justify-between">
        <div className="text-xs uppercase tracking-widest text-slate-400">Persistent History (SQLite)</div>
        <button className="rounded border border-slate-600 px-2 py-1 text-xs hover:bg-slate-800" onClick={load}>
          Refresh
        </button>
      </div>
      {loading && <div className="mb-2 text-xs text-slate-400">Loading...</div>}
      {error && <div className="mb-2 text-xs text-rose-400">{error}</div>}
      <div className="max-h-64 overflow-auto rounded border border-slate-800">
        <table className="w-full text-xs">
          <thead className="bg-slate-800 text-slate-300">
            <tr>
              <th className="px-2 py-2 text-left">Time</th>
              <th className="px-2 py-2 text-left">Phase</th>
              <th className="px-2 py-2 text-left">Status</th>
              <th className="px-2 py-2 text-left">Dist</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item, idx) => (
              <tr key={`${item.timestamp}-${idx}`} className="border-t border-slate-800 text-slate-200">
                <td className="px-2 py-1">{new Date((item.timestamp || 0) * 1000).toLocaleTimeString()}</td>
                <td className="px-2 py-1">{item.phase}</td>
                <td className="px-2 py-1">{item.status}</td>
                <td className="px-2 py-1">{num(item.distance)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function num(v) {
  if (typeof v !== "number") return "--";
  return v.toFixed(3);
}
