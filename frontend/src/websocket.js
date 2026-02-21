const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws";
const PING_INTERVAL_MS = 5000;

export function createAlignmentSocket({ onMessage, onStatus }) {
  let socket = null;
  let reconnectTimer = null;
  let pingTimer = null;
  let manualClose = false;

  const connect = () => {
    onStatus("connecting");
    socket = new WebSocket(WS_URL);

    socket.onopen = () => {
      onStatus("connected");
      pingTimer = setInterval(() => {
        if (socket && socket.readyState === WebSocket.OPEN) {
          socket.send("ping");
        }
      }, PING_INTERVAL_MS);
    };

    socket.onmessage = (event) => {
      try {
        onMessage(JSON.parse(event.data));
      } catch (err) {
        console.error("Invalid socket payload", err);
      }
    };

    socket.onclose = () => {
      if (pingTimer) clearInterval(pingTimer);
      onStatus("disconnected");
      if (!manualClose) {
        reconnectTimer = setTimeout(connect, 1500);
      }
    };

    socket.onerror = () => {
      onStatus("error");
      socket?.close();
    };
  };

  connect();

  return {
    close: () => {
      manualClose = true;
      if (reconnectTimer) clearTimeout(reconnectTimer);
      if (pingTimer) clearInterval(pingTimer);
      socket?.close();
    }
  };
}
