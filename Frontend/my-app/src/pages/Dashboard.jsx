import { useEffect, useState } from "react";
import { getTelemetry } from "../api";
import MapView from "../components/MapView";
import TelemetryPanel from "../components/TelemetryPanel";
import ControlPanel from "../components/ControlPanel";


function Dashboard() {
  const [telemetry, setTelemetry] = useState({});

  useEffect(() => {
    const updater = setInterval(() => {
      getTelemetry().then(setTelemetry);
    }, 500);

    return () => clearInterval(updater);
  }, []);

  return (
    <div className="dashboard">

      <div className="left-panel">
        <TelemetryPanel t={telemetry} />
        <ControlPanel />
      


      </div>

      <div className="right-panel">
        <MapView telemetry={telemetry} />
       
      </div>

    </div>
  );
}

export default Dashboard;
