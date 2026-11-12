import Art from "../Art.jsx";
import visuals from "../visuals.js";

export default function TopBar({ copy, onBack, onSwitchLanguage }) {
  return (
    <header className="topbar">
      <span className="topbar-brand">
        <Art slot={visuals["logo-topbar"]} className="topbar-logo" />
      </span>
      <div className="topbar-actions">
        <button type="button" className="quiet" onClick={onBack}>
          {copy.back}
        </button>
        <button type="button" className="quiet" onClick={onSwitchLanguage}>
          {copy.switchTo}
        </button>
      </div>
    </header>
  );
}
