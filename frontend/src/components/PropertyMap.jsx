export default function PropertyMap({ properties, height = 320 }) {
  const withCoords = (properties || []).filter((p) => p.latitude != null && p.longitude != null);
  if (withCoords.length === 0) {
    return (
      <div className="map-placeholder muted" style={{ height }}>
        Map available when listings include coordinates.
      </div>
    );
  }

  const avgLat = withCoords.reduce((s, p) => s + p.latitude, 0) / withCoords.length;
  const avgLng = withCoords.reduce((s, p) => s + p.longitude, 0) / withCoords.length;
  const markers = withCoords
    .slice(0, 40)
    .map((p) => `marker=${p.latitude}%2C${p.longitude}`)
    .join("&");
  const src = `https://www.openstreetmap.org/export/embed.html?bbox=${avgLng - 0.06}%2C${avgLat - 0.04}%2C${avgLng + 0.06}%2C${avgLat + 0.04}&layer=mapnik&${markers}`;

  return (
    <div className="map-frame" style={{ height }}>
      <iframe title="Property map" src={src} loading="lazy" />
      <p className="muted map-note">
        Showing {withCoords.length} listing{withCoords.length === 1 ? "" : "s"} on map.{" "}
        <a href={`https://www.openstreetmap.org/#map=13/${avgLat}/${avgLng}`} target="_blank" rel="noreferrer">
          Open larger map
        </a>
      </p>
    </div>
  );
}
