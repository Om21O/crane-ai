import { useMemo, useRef, useState } from "react";
import { getCameraFrameUrl, submitCalibration } from "../api";

const defaultWorldPoints = [
  { x: 0, y: 0 },
  { x: 4, y: 0 },
  { x: 4, y: 3 },
  { x: 0, y: 3 }
];

export default function CalibrationPanel() {
  const imgRef = useRef(null);
  const [pixelPoints, setPixelPoints] = useState([]);
  const [worldPoints, setWorldPoints] = useState(defaultWorldPoints);
  const [message, setMessage] = useState("Click 4 points on image in clockwise order.");
  const [submitting, setSubmitting] = useState(false);
  const [frameUrl, setFrameUrl] = useState(getCameraFrameUrl(true));

  const canSubmit = useMemo(() => pixelPoints.length === 4 && !submitting, [pixelPoints, submitting]);

  const onImageClick = (event) => {
    if (pixelPoints.length >= 4) return;
    const rect = event.currentTarget.getBoundingClientRect();
    const img = imgRef.current;
    if (!img) return;

    const scaleX = img.naturalWidth / rect.width;
    const scaleY = img.naturalHeight / rect.height;
    const x = Math.max(0, Math.min(img.naturalWidth, (event.clientX - rect.left) * scaleX));
    const y = Math.max(0, Math.min(img.naturalHeight, (event.clientY - rect.top) * scaleY));

    const next = [
      ...pixelPoints,
      {
        x: Math.round(x),
        y: Math.round(y),
        rx: (event.clientX - rect.left) / rect.width,
        ry: (event.clientY - rect.top) / rect.height
      }
    ];
    setPixelPoints(next);
    if (next.length === 4) {
      setMessage("4 points selected. Enter world points if needed, then submit calibration.");
    } else {
      setMessage(`Point ${next.length} captured.`);
    }
  };

  const resetPoints = () => {
    setPixelPoints([]);
    setMessage("Points cleared. Click 4 points in clockwise order.");
  };

  const refreshFrame = () => {
    setFrameUrl(getCameraFrameUrl(true));
  };

  const updateWorldPoint = (index, key, value) => {
    const next = [...worldPoints];
    next[index] = { ...next[index], [key]: Number(value) };
    setWorldPoints(next);
  };

  const onSubmitCalibration = async () => {
    try {
      setSubmitting(true);
      await submitCalibration(
        pixelPoints.map((p) => [p.x, p.y]),
        worldPoints.map((p) => [p.x, p.y])
      );
      setMessage("Calibration saved successfully.");
    } catch (error) {
      setMessage(`Calibration failed: ${String(error.message || error)}`);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-900 p-5">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div className="text-xs uppercase tracking-widest text-slate-400">Calibration Helper</div>
        <div className="flex gap-2">
          <button className="rounded border border-slate-600 px-3 py-1 text-xs hover:bg-slate-800" onClick={refreshFrame}>
            Refresh Frame
          </button>
          <button className="rounded border border-slate-600 px-3 py-1 text-xs hover:bg-slate-800" onClick={resetPoints}>
            Reset Points
          </button>
        </div>
      </div>

      <div className="relative overflow-hidden rounded border border-slate-700">
        <img
          ref={imgRef}
          src={frameUrl}
          alt="Calibration frame"
          className="w-full cursor-crosshair"
          onClick={onImageClick}
          onError={() => setMessage("Frame unavailable. Ensure backend camera is running.")}
        />
        {pixelPoints.map((point, idx) => (
          <Marker key={`${point.x}-${point.y}-${idx}`} point={point} index={idx} />
        ))}
      </div>

      <div className="mt-3 text-sm text-cyan-300">{message}</div>
      <div className="mt-3 grid grid-cols-2 gap-2 md:grid-cols-4">
        {worldPoints.map((point, idx) => (
          <div key={idx} className="rounded border border-slate-700 bg-slate-950 p-2">
            <div className="mb-1 text-xs text-slate-400">World P{idx + 1} (m)</div>
            <input
              className="mb-1 w-full rounded border border-slate-700 bg-slate-900 px-2 py-1 text-xs"
              type="number"
              step="0.01"
              value={point.x}
              onChange={(e) => updateWorldPoint(idx, "x", e.target.value)}
            />
            <input
              className="w-full rounded border border-slate-700 bg-slate-900 px-2 py-1 text-xs"
              type="number"
              step="0.01"
              value={point.y}
              onChange={(e) => updateWorldPoint(idx, "y", e.target.value)}
            />
          </div>
        ))}
      </div>

      <button
        className="mt-4 w-full rounded bg-cyan-700 px-3 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
        onClick={onSubmitCalibration}
        disabled={!canSubmit}
      >
        {submitting ? "Saving..." : "Submit Calibration"}
      </button>
    </div>
  );
}

function Marker({ point, index }) {
  return (
    <div
      className="pointer-events-none absolute h-5 w-5 -translate-x-1/2 -translate-y-1/2 rounded-full border border-white bg-rose-500 text-center text-[10px] font-bold leading-5 text-white"
      style={{ left: `${point.rx * 100}%`, top: `${point.ry * 100}%` }}
      title={`P${index + 1}: (${point.x}, ${point.y})`}
    >
      {index + 1}
    </div>
  );
}
