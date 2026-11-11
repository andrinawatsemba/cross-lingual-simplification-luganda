import { routeHash } from "../router.js";
import EmptyState from "./EmptyState.jsx";
import TopBar from "./TopBar.jsx";

export default function Modules({ copy, lang, modules, onBack, onSwitchLanguage }) {
  return (
    <>
      <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
      <main className="screen">
        <h2 className="section">{copy.modulesHeading}</h2>
        {modules.length === 0 ? (
          <EmptyState copy={copy} />
        ) : (
          <ul className="card-list">
            {modules.map((module) => (
              <li key={module.id}>
                <a className="button button--card" href={routeHash({ name: "module", id: module.id })}>
                  {module.versions[lang].name}
                </a>
              </li>
            ))}
          </ul>
        )}
      </main>
    </>
  );
}
