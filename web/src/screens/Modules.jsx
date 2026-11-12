import Art from "../Art.jsx";
import { readingMinutes } from "../contentApi.js";
import { cardFacts, progressFacts } from "../copy.js";
import { routeHash } from "../router.js";
import { moduleCover } from "../visuals.js";
import EmptyState from "./EmptyState.jsx";
import TopBar from "./TopBar.jsx";

function doneCount(module, completed) {
  const done = new Set(completed.map((id) => id.toLowerCase()));
  return module.lessons.filter((lesson) => done.has(lesson.id.toLowerCase())).length;
}

export default function Modules({ copy, lang, modules, progress, onBack, onSwitchLanguage }) {
  return (
    <>
      <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
      <main className="screen">
        <h2 className="section">{copy.modulesHeading}</h2>
        {modules.length === 0 ? (
          <EmptyState copy={copy} />
        ) : (
          <ul className="module-list">
            {modules.map((module) => {
              const total = module.lessons.length;
              const done = doneCount(module, progress.completed);
              const percent = total === 0 ? 0 : Math.round((done / total) * 100);
              return (
                <li key={module.id}>
                  <a
                    className="module-card"
                    href={routeHash({ name: "module", id: module.id })}
                  >
                    <Art
                      slot={moduleCover(module.id)}
                      className="module-cover"
                      loading="lazy"
                    />
                    <div className="module-body">
                      <h3 className="module-title">{module.versions[lang].name}</h3>
                      <p className="module-facts">
                        {cardFacts(lang, total, readingMinutes(module.lessons, lang))}
                      </p>
                      <div
                        className="progress"
                        role="progressbar"
                        aria-valuemin={0}
                        aria-valuemax={total}
                        aria-valuenow={done}
                        aria-valuetext={progressFacts(lang, done, total)}
                      >
                        <span className="progress-fill" style={{ width: `${percent}%` }} />
                      </div>
                      <p className="progress-text">{progressFacts(lang, done, total)}</p>
                    </div>
                  </a>
                </li>
              );
            })}
          </ul>
        )}
      </main>
    </>
  );
}
