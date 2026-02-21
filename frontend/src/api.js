const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export function getCameraFrameUrl(cacheBust = true) {
  const stamp = cacheBust ? `?t=${Date.now()}` : "";
  return `${API_BASE}/camera/frame${stamp}`;
}

export async function submitCalibration(pixelPoints, worldPoints) {
  const response = await fetch(`${API_BASE}/calibration`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      pixel_points: pixelPoints,
      world_points: worldPoints
    })
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "Calibration failed");
  }
  return response.json();
}

export async function fetchAlignmentHistory(limit = 20) {
  const response = await fetch(`${API_BASE}/alignment/history?limit=${limit}`);
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "History fetch failed");
  }
  return response.json();
}
