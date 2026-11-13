import Art from "../Art.jsx";
import { routeHash } from "../router.js";
import visuals from "../visuals.js";
import TopBar from "./TopBar.jsx";

export default function NotAvailable({ copy, message, onBack, onSwitchLanguage }) {
  return (
    <>
      <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
      <main className="screen">
        <div className="not-available">
          <Art slot={visuals["not-available"]} className="not-available-art" loading="lazy" />
          <p className="placeholder-text">{message}</p>
          <a className="button" href={routeHash({ name: "home" })}>
            {copy.course}
          </a>
        </div>
      </main>
    </>
  );
}
