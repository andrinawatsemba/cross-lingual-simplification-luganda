import { useState } from "react";

import { progressFacts } from "../copy.js";
import { routeHash } from "../router.js";
import EmptyState from "./EmptyState.jsx";
import TopBar from "./TopBar.jsx";

function doneCount(module, completed) {
  const done = new Set(completed.map((id) => id.toLowerCase()));
  return module.lessons.filter((lesson) => done.has(lesson.id.toLowerCase())).length;
}

export default function Lessons({
  copy,
  lang,
  module,
  progress,
  onStartFresh,
  onBack,
  onSwitchLanguage,
}) {
  const [confirmFresh, setConfirmFresh] = useState(false);

  if (module === null) {
    return (
      <>
        <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
        <main className="screen">
          <EmptyState copy={copy} />
        </main>
      </>
    );
  }

  const total = module.lessons.length;
  const done = doneCount(module, progress.completed);
  const percent = total === 0 ? 0 : Math.round((done / total) * 100);
  const completed = new Set(progress.completed.map((id) => id.toLowerCase()));

  return (
    <>
      <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
      <main className="screen screen--reading">
        <h2 className="section">{module.versions[lang].name}</h2>
        <p className="list-progress-text">{progressFacts(lang, done, total)}</p>
        <div
          className="progress progress--light"
          role="progressbar"
          aria-valuemin={0}
          aria-valuemax={total}
          aria-valuenow={done}
          aria-valuetext={progressFacts(lang, done, total)}
        >
          <span className="progress-fill" style={{ width: `${percent}%` }} />
        </div>
        <ul className="card-list">
          {module.lessons.map((lesson) => {
            const ticked = completed.has(lesson.id.toLowerCase());
            return (
              <li key={lesson.id}>
                <a
                  className={ticked ? "lesson-row lesson-row--done" : "lesson-row"}
                  href={routeHash({ name: "lesson", id: lesson.id })}
                >
                  <span className="tick" aria-hidden="true">
                    {ticked ? "✓" : ""}
                  </span>
                  <span className="lesson-title">{lesson.versions[lang].title}</span>
                </a>
              </li>
            );
          })}
        </ul>
        {progress.completed.length > 0 ? (
          <section className="fresh">
            {confirmFresh ? (
              <>
                <p className="fresh-note">{copy.clearNote}</p>
                <div className="fresh-row">
                  <button type="button" className="button" onClick={onStartFresh}>
                    {copy.confirmFresh}
                  </button>
                  <button
                    type="button"
                    className="fresh-button"
                    onClick={() => setConfirmFresh(false)}
                  >
                    {copy.cancel}
                  </button>
                </div>
              </>
            ) : (
              <button
                type="button"
                className="fresh-button"
                onClick={() => setConfirmFresh(true)}
              >
                {copy.startFresh}
              </button>
            )}
          </section>
        ) : null}
      </main>
    </>
  );
}
