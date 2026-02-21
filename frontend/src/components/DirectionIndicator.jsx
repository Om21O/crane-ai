import React from "react";

const map = {
  STOP: { arrow: "■", label: "ALIGNED - STOP", color: "text-emerald-400" },
  MOVE_FORWARD: { arrow: "↑", label: "MOVE FORWARD", color: "text-amber-300" },
  MOVE_BACKWARD: { arrow: "↓", label: "MOVE BACKWARD", color: "text-amber-300" },
  MOVE_LEFT: { arrow: "←", label: "MOVE LEFT", color: "text-amber-300" },
  MOVE_RIGHT: { arrow: "→", label: "MOVE RIGHT", color: "text-amber-300" },
  SEARCHING: { arrow: "?", label: "SEARCHING VEHICLE", color: "text-slate-300" }
};

export default function DirectionIndicator({ status = "SEARCHING" }) {
  const data = map[status] || map.SEARCHING;
  return (
    <div className="rounded-xl border border-slate-700 bg-slate-900 p-6 text-center">
      <div className={`text-8xl font-bold ${data.color}`}>{data.arrow}</div>
      <div className={`mt-2 text-2xl font-semibold tracking-wide ${data.color}`}>{data.label}</div>
    </div>
  );
}
