import { useEffect, useMemo, useState } from "react";
import DirectionIndicator from "./components/DirectionIndicator";
import StatusPanel from "./components/StatusPanel";
import CranePositionPanel from "./components/CranePositionPanel";
import DebugPanel from "./components/DebugPanel";
import CalibrationPanel from "./components/CalibrationPanel";
import HistoryPanel from "./components/HistoryPanel";
import { createAlignmentSocket } from "./websocket";

const initialPayload = {
  status: "SEARCHING",
  phase: 1,
  distance: 0,
  dx: 0,
  dy: 0
};

export default function App() {
  const [payload, setPayload] = useState(initialPayload);
  const [socketStatus, setSocketStatus] = useState("connecting");
  const [showDebug, setShowDebug] = useState(false);

  useEffect(() => {
    const ws = createAlignmentSocket({
      onMessage: (msg) => setPayload(msg),
      onStatus: (status) => setSocketStatus(status)
    });
    return () => ws.close();
  }, []);

  const phaseLabel = useMemo(() => (payload?.phase === 2 ? "PHASE 2 (MOVING CRANE)" : "PHASE 1 (FIXED CRANE)"), [payload]);

  return (
    <main className="min-h-screen bg-slate-950 px-4 py-5 text-slate-100 md:px-8">
      <header className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold tracking-wide">Crane Vehicle Alignment Console</h1>
        <div className="rounded-md border border-slate-700 bg-slate-900 px-3 py-2 text-sm">
          <span className="text-slate-400">Connection:</span>{" "}
          <span className={socketStatus === "connected" ? "text-emerald-400" : "text-amber-300"}>{socketStatus}</span>
        </div>
      </header>

      <div className="mb-4 rounded-lg border border-cyan-800 bg-cyan-950/20 px-4 py-2 text-sm font-medium text-cyan-300">
        {phaseLabel}
      </div>

      <section className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <DirectionIndicator status={payload?.status} />
        <StatusPanel payload={payload} />
        <CranePositionPanel payload={payload} />
        <DebugPanel
          payload={payload}
          visible={showDebug}
          onToggle={() => setShowDebug((v) => !v)}
          connectionStatus={socketStatus}
        />
        <CalibrationPanel />
        <HistoryPanel />
      </section>
    </main>
  );
}
