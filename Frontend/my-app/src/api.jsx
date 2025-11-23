const API = "http://localhost:8000";

export const getTelemetry = async () => {
  const res = await fetch(`${API}/telemetry`);
  return await res.json();
};

export const arm = async () => fetch(`${API}/arm`, { method: "POST" });
export const disarm = async () => fetch(`${API}/disarm`, { method: "POST" });
export const takeoff = async () => fetch(`${API}/takeoff`, { method: "POST" });
export const land = async () => fetch(`${API}/land`, { method: "POST" });
export const rtl = async () => fetch(`${API}/rtl`, { method: "POST" });

export const gotoLocation = async (lat, lon, alt) => {
  const res = await fetch(`${API}/goto`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ lat, lon, alt }),
  });
  return await res.json();
};
