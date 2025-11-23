import { MapContainer, TileLayer, Marker } from "react-leaflet";
import "leaflet/dist/leaflet.css";

function MapView({ telemetry }) {

  const pos = telemetry.lat && telemetry.lon
    ? [telemetry.lat, telemetry.lon]
    : [17.385, 78.486]; // Default Hyderabad

  return (
    <div className="map-wrapper">
      <MapContainer
        center={pos}
        zoom={18}
        style={{ height: "100%", width: "100%" }}
      >
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
        <Marker position={pos}></Marker>
      </MapContainer>
    </div>
  );
}

export default MapView;
