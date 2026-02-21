import React from "react";

export default function DebugPanel({ payload, visible, onToggle, connectionStatus }) {
  return (
    <div className="rounded-xl border border-slate-700 bg-slate-900 p-5">
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs uppercase tracking-widest text-slate-400">Debug</div>
          <div className="text-sm text-slate-300">Socket: {connectionStatus}</div>
        </div>
        <button
          className="rounded-md border border-slate-600 px-3 py-2 text-sm text-slate-100 hover:bg-slate-800"
          onClick={onToggle}
        >
          {visible ? "Hide" : "Show"} JSON
        </button>
      </div>
      {visible && (
        <pre className="mt-3 max-h-64 overflow-auto rounded-md bg-slate-950 p-3 text-xs text-slate-200">
{JSON.stringify(payload, null, 2)}
        </pre>
      )}
    </div>
  );
}
