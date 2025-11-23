function VideoPanel() {
  return (
    <div className="card">
      <h3 className="panel-title">Live Video</h3>
      <div style={{ width: "100%", height: "250px", overflow: "hidden", borderRadius: "8px" }}>
        <img
          src="http://localhost:8000/video"
          alt="Drone Camera"
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      </div>
    </div>
  );
}

export default VideoPanel;
