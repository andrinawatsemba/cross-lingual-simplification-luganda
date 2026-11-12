import Art from "../Art.jsx";
import { readingMinutes } from "../contentApi.js";
import { cardFacts, continueLabel, progressFacts } from "../copy.js";
import { routeHash } from "../router.js";
import visuals from "../visuals.js";
import TopBar from "./TopBar.jsx";

function doneCount(module, completed) {
  const done = new Set(completed.map((id) => id.toLowerCase()));
  return module.lessons.filter((lesson) => done.has(lesson.id.toLowerCase())).length;
}

export default function CourseHome({ copy, lang, progress, continueModule, onBack, onSwitchLanguage }) {
  const minutes = continueModule ? readingMinutes(continueModule.lessons, lang) : 0;

  return (
    <>
      <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
      <main className="screen">
        <section className="hero-card">
          <Art slot={visuals["course-home"]} className="hero hero--card" loading="eager" />
          <p className="tagline tagline--light">{copy.homeTagline}</p>
        </section>
        {continueModule ? (
          <a
            className="continue-card"
            href={routeHash({ name: "module", id: continueModule.id })}
          >
            <span className="continue-label">{continueLabel(lang)}</span>
            <span className="continue-title">{continueModule.versions[lang].name}</span>
            <span className="continue-facts">
              {cardFacts(lang, continueModule.lessons.length, minutes)} ·{" "}
              {progressFacts(lang, doneCount(continueModule, progress.completed), continueModule.lessons.length)}
            </span>
          </a>
        ) : null}
        <h2 className="section">{copy.modulesHeading}</h2>
        <a className="button" href={routeHash({ name: "modules" })}>
          {copy.course}
        </a>
      </main>
    </>
  );
}
