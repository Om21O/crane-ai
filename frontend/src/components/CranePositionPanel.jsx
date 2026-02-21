import React from "react";

export default function CranePositionPanel({ payload }) {
  return (
    <div className="rounded-xl border border-slate-700 bg-slate-900 p-5">
      <div className="text-xs uppercase tracking-widest text-slate-400">Crane Position (Phase 2)</div>
      <div className="mt-3 grid grid-cols-2 gap-3 text-sm">
        <Metric title="Crane X (m)" value={fmt(payload?.crane_x)} />
        <Metric title="Crane Y (m)" value={fmt(payload?.crane_y)} />
        <Metric title="Global X (m)" value={fmt(payload?.vehicle_global_x)} />
        <Metric title="Global Y (m)" value={fmt(payload?.vehicle_global_y)} />
      </div>
    </div>
  );
}

function Metric({ title, value }) {
  return (
    <div className="rounded-lg bg-slate-800 p-3">
      <div className="text-xs text-slate-400">{title}</div>
      <div className="text-lg font-semibold text-slate-100">{value}</div>
    </div>
  );
}

function fmt(v) {
  if (typeof v !== "number") return "--";
  return v.toFixed(3);
}
