import Art from "../Art.jsx";
import visuals from "../visuals.js";

export default function EmptyState({ copy }) {
  return (
    <div className="empty-state" role="status">
      <Art slot={visuals["not-available"]} className="empty-art" loading="lazy" />
      <p className="empty-text">{copy.preparing}</p>
    </div>
  );
}
