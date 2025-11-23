function SpeedHeadingCard({ speed, heading }) {
  const spd = speed != null ? speed.toFixed(2) : "-";
  const hdg = heading != null ? heading.toFixed(0) : "-";

  return (
    <div className="panel speed-heading-panel">
      <h2>Speed & Heading</h2>

      <div className="speed-line">
        <span className="label">Speed:</span>
        <span className="value">{spd} m/s</span>
      </div>

      <div className="heading-line">
        <span className="label">Heading:</span>
        <span className="value">{hdg}°</span>
      </div>

      <div className="direction-arrow-wrapper">
        <div
          className="direction-arrow"
          style={{ transform: `rotate(${heading || 0}deg)` }}
        />
      </div>
    </div>
  );
}

export default SpeedHeadingCard;
