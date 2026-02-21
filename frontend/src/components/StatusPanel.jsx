import React from "react";

export default function StatusPanel({ payload }) {
  const stop = payload?.status === "STOP";
  return (
    <div className={`rounded-xl border p-5 ${stop ? "border-emerald-500 bg-emerald-950/30" : "border-rose-500 bg-rose-950/30"}`}>
      <div className="text-xs uppercase tracking-widest text-slate-400">Alignment Status</div>
      <div className={`mt-2 text-4xl font-bold ${stop ? "text-emerald-400" : "text-rose-400"}`}>
        {stop ? "STOP" : "OUT OF RANGE"}
      </div>
      <div className="mt-3 grid grid-cols-3 gap-3 text-sm">
        <Metric title="Distance (m)" value={fmt(payload?.distance)} />
        <Metric title="DX (m)" value={fmt(payload?.dx)} />
        <Metric title="DY (m)" value={fmt(payload?.dy)} />
      </div>
    </div>
  );
}

function Metric({ title, value }) {
  return (
    <div className="rounded-lg bg-slate-900/80 p-3">
      <div className="text-xs text-slate-400">{title}</div>
      <div className="text-lg font-semibold text-slate-100">{value}</div>
    </div>
  );
}

function fmt(v) {
  if (typeof v !== "number") return "--";
  return v.toFixed(3);
}
