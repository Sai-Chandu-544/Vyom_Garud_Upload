import { arm, disarm, takeoff, land, rtl } from "../api";

function ControlPanel() {
  return (
    <div className="card">
      <h3 className="panel-title">Controls</h3>

      <div className="button-row">
        <button onClick={arm}>ARM</button>
        <button className="danger" onClick={disarm}>DISARM</button>
      </div>

      <div className="button-row">
        <button onClick={takeoff}>TAKEOFF</button>
        <button className="danger" onClick={land}>LAND</button>
      </div>

      <button className="warning" style={{ width: "100%" }} onClick={rtl}>
        RTL4G Lite
      </button>
    </div>
  );
}

export default ControlPanel;
