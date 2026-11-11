export default function TopBar({ copy, onBack, onSwitchLanguage }) {
  return (
    <div className="topbar">
      <button type="button" className="quiet" onClick={onBack}>
        {copy.back}
      </button>
      <button type="button" className="quiet" onClick={onSwitchLanguage}>
        {copy.switchTo}
      </button>
    </div>
  );
}
