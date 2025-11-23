function TelemetryPanel({ t }) {
  return (
    <div className="card">
      <h3 className="panel-title">Telemetry</h3>

      <p><b>Mode:</b> {t.flight_mode || "UNKNOWN"}</p>
      <p><b>Latitude:</b> {t.lat?.toFixed(6) || "-"}</p>
      <p><b>Longitude:</b> {t.lon?.toFixed(6) || "-"}</p>
      <p><b>Relative Alt:</b> {t.rel_alt_m?.toFixed(1) || "-"} m</p>
      <p><b>Speed:</b> {t.speed?.toFixed(1) || "-"} m/s</p>
      <p><b>Battery:</b> {t.battery || "-"}%</p>
      <p><b>Heading:</b> {t.heading?.toFixed(1) || "-"}</p>
    </div>
  );
}

export default TelemetryPanel;
