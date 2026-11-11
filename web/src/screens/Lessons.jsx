import EmptyState from "./EmptyState.jsx";
import TopBar from "./TopBar.jsx";

export default function Lessons({ copy, lang, module, onBack, onSwitchLanguage }) {
  return (
    <>
      <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
      <main className="screen">
        {module === null ? (
          <EmptyState copy={copy} />
        ) : (
          <>
            <h2 className="section">{module.versions[lang].name}</h2>
            <ul className="card-list">
              {module.lessons.map((lesson) => (
                <li key={lesson.id} className="card lesson-preview">
                  {lesson.versions[lang].title}
                </li>
              ))}
            </ul>
          </>
        )}
      </main>
    </>
  );
}
