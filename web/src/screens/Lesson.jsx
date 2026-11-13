import { useEffect, useState } from "react";

import { routeHash } from "../router.js";
import EmptyState from "./EmptyState.jsx";
import TopBar from "./TopBar.jsx";

function paragraphs(text) {
  return text
    .split(/\n+/)
    .map((line) => line.trim())
    .filter(Boolean);
}

export default function Lesson({
  copy,
  lang,
  lesson,
  module,
  onMarkDone,
  onBack,
  onSwitchLanguage,
}) {
  const [finished, setFinished] = useState(false);

  useEffect(() => {
    if (!finished || module === null) return undefined;
    const timer = setTimeout(() => {
      window.location.hash = routeHash({ name: "module", id: module.id });
    }, 900);
    return () => clearTimeout(timer);
  }, [finished, module]);

  if (lesson === null || module === null) {
    return (
      <>
        <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
        <main className="screen">
          <EmptyState copy={copy} />
        </main>
      </>
    );
  }

  const version = lesson.versions[lang];

  function handleFinish() {
    if (finished) return;
    setFinished(true);
    onMarkDone(lesson, module);
  }

  return (
    <>
      <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
      <main className="screen screen--reading">
        <article className="reading">
          <p className="reading-module">{module.versions[lang].name}</p>
          <h2 className="reading-title">{version.title}</h2>
          {paragraphs(version.text).map((line, index) => (
            <p key={index} className="reading-text">
              {line}
            </p>
          ))}
        </article>
        <button
          type="button"
          className={finished ? "button celebrate" : "button"}
          onClick={handleFinish}
          disabled={finished}
        >
          {finished ? <span className="finish-check">✓</span> : copy.finish}
        </button>
      </main>
    </>
  );
}
