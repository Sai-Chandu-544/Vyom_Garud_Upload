// frontend/src/App.js
import React, { useEffect, useState } from "react";
import axios from "axios";
import { io } from "socket.io-client";
import { MapContainer, TileLayer, Marker, useMapEvents } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import "./App.css";

import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";

const API_BASE = "http://localhost:5000";

function MapClick({ onClick }) {
  useMapEvents({
    click(e) {
      onClick(e.latlng);
    },
  });
  return null;
}

export default function App() {
  const [connected, setConnected] = useState(false);
  const [gotoMarker, setGotoMarker] = useState(null);


  const [telemetry, setTelemetry] = useState({
    lat: 0, lon: 0, alt: 0,
    speed: 0,
    roll: 0, pitch: 0, yaw: 0,
    battery: 0,
    voltage: 0,
    heading: 0,
    mode: "",
    gps_fix: 0,
    satellites: 0
  });

  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const socket = io(API_BASE, { transports: ["websocket"] });

    socket.on("connect", () => {
      console.log("socket connected");
      setConnected(true);
      toast.success("Connected to backend");
    });

    socket.on("disconnect", () => {
      console.log("socket disconnected");
      setConnected(false);
      toast.error("Disconnected from backend");
    });

    socket.on("telemetry", (d) => {
      console.log("telemetry received:", d);
      setTelemetry(prev => ({ ...prev, ...d }));
    });

    socket.on("connected", (d) => {
      console.log("backend event connected:", d);
    });

    return () => socket.disconnect();
  }, []);

  const callApi = async (path, body) => {
    setBusy(true);
    toast.info(`Sending ${path}`);
    try {
     const res = await axios.post(API_BASE + path, body || {}, { timeout: 20000 });

      toast.success(`${path} OK`);
      console.log(res.data);
    } catch (err) {
      const text = err.response ? `${err.response.status} ${JSON.stringify(err.response.data)}` : err.message;
      toast.error(`${path} failed: ${text}`);
      console.error(err);
    } finally {
      setBusy(false);
    }
  };

  const handleGoto = (latlng) => {
     setGotoMarker(latlng);
  toast.info(
    `Sending GOTO → ${latlng.lat.toFixed(6)}, ${latlng.lng.toFixed(6)}`,
    { position: "top-right" }
  );

  axios.post(API_BASE + "/goto", {
    lat: latlng.lat,
    lon: latlng.lng,
    alt: 10
  })
  .then(() => {
    toast.success("GOTO command sent", { position: "top-right" });
  })
  .catch(() => {
    toast.error("GOTO failed", { position: "top-right" });
  });
};




  return (
    <div className="wrap">
      <ToastContainer position="top-right" />
      <aside className="left">
        <div className="brand">
          <h1>Drone Control</h1>
          <div className={`conn ${connected ? "ok" : "bad"}`}>{connected ? "Connected" : "Disconnected"}</div>
        </div>

        <div className="controls">
          <button className="btn arm" onClick={() => callApi("/arm")} disabled={!connected || busy}>ARM</button>
          <button className="btn disarm" onClick={() => callApi("/disarm")} disabled={!connected || busy}>DISARM</button>
          <button className="btn takeoff" onClick={() => callApi("/takeoff", { altitude: 5 })} disabled={!connected || busy}>TAKEOFF</button>
          <button className="btn land" onClick={() => callApi("/land")} disabled={!connected || busy}>LAND</button>
          <button className="btn rtl" onClick={() => callApi("/rtl")} disabled={!connected || busy}>RTL</button>
        </div>

        

      

  <div className="telemetry-grid">

  <div className="t-card">
    <div className="t-icon">📍</div>
    <div>
      <div className="t-label">Latitude</div>
      <div className="t-value">{(telemetry.lat || 0).toFixed(4)}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">📍</div>
    <div>
      <div className="t-label">Longitude</div>
      <div className="t-value">{(telemetry.lon || 0).toFixed(4)}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">🛰️</div>
    <div>
      <div className="t-label">GPS Fix</div>
      <div className="t-value">{telemetry.gps_fix || 0}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">📶</div>
    <div>
      <div className="t-label">Satellites</div>
      <div className="t-value">{telemetry.satellites || 0}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">📡</div>
    <div>
      <div className="t-label">Altitude (m)</div>
      <div className="t-value">{(telemetry.alt || 0).toFixed(4)}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">🚀</div>
    <div>
      <div className="t-label">Speed (m/s)</div>
      <div className="t-value">{(telemetry.speed || 0).toFixed(4)}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">🧭</div>
    <div>
      <div className="t-label">Heading (°)</div>
      <div className="t-value">{(telemetry.heading || 0).toFixed(4)}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">🔋</div>
    <div>
      <div className="t-label">Battery (%)</div>
      <div className="t-value">{telemetry.battery || 0}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">⚡</div>
    <div>
      <div className="t-label">Voltage (V)</div>
      <div className="t-value">{(telemetry.voltage || 0).toFixed(4)}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">🎛️</div>
    <div>
      <div className="t-label">Roll (°)</div>
      <div className="t-value">{(telemetry.roll || 0).toFixed(4)}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">🎚️</div>
    <div>
      <div className="t-label">Pitch (°)</div>
      <div className="t-value">{(telemetry.pitch || 0).toFixed(4)}</div>
    </div>
  </div>

  <div className="t-card">
    <div className="t-icon">🎯</div>
    <div>
      <div className="t-label">Mode</div>
      <div className="t-value">{telemetry.mode}</div>
    </div>
  </div>

</div>


      </aside>

      <main className="mapArea">
        <MapContainer center={[telemetry.lat || 0, telemetry.lon || 0]} zoom={15} style={{ height: "100%", width: "100%" }}>
          <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
          <Marker position={[telemetry.lat || 0, telemetry.lon || 0]} />
          <MapClick onClick={handleGoto} />
          {gotoMarker && <Marker position={gotoMarker} />}

        </MapContainer>
      </main>
    </div>
  );
}
