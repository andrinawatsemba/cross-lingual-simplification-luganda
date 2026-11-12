import { useEffect, useState } from "react";

import { contentApi } from "./contentApi.js";
import { DEFAULT_LANGUAGE, copyFor, nextLanguage } from "./copy.js";
import { parseHash } from "./router.js";
import CourseHome from "./screens/CourseHome.jsx";
import Lessons from "./screens/Lessons.jsx";
import Modules from "./screens/Modules.jsx";
import Welcome from "./screens/Welcome.jsx";

function continueTarget(modules, progress) {
  if (progress.completed.length === 0) return null;
  const named = progress.lastModule
    ? modules.find((module) => module.id.toLowerCase() === progress.lastModule.toLowerCase())
    : null;
  if (named) return named;
  const done = new Set(progress.completed.map((id) => id.toLowerCase()));
  const touched = modules.filter((module) =>
    module.lessons.some((lesson) => done.has(lesson.id.toLowerCase())),
  );
  return touched.length > 0 ? touched[touched.length - 1] : null;
}

export default function App() {
  const [course, setCourse] = useState(null);
  const [route, setRoute] = useState(() => parseHash(window.location.hash));
  const [lang, setLang] = useState(DEFAULT_LANGUAGE);

  useEffect(() => {
    contentApi.load().then(setCourse);
  }, []);

  useEffect(() => {
    const onHashChange = () => setRoute(parseHash(window.location.hash));
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  useEffect(() => {
    document.documentElement.lang = lang === "lug" ? "lg" : "en";
  }, [lang]);

  if (course === null) return <main className="app" aria-busy="true" />;

  const copy = copyFor(lang);
  const progress = contentApi.getProgress();
  const goBack = () => window.history.back();
  const switchLanguage = () => setLang((current) => nextLanguage(current));

  let screen = <Welcome copy={copy} />;
  if (route.name === "home") {
    screen = (
      <CourseHome
        copy={copy}
        lang={lang}
        progress={progress}
        continueModule={continueTarget(course.modules, progress)}
        onBack={goBack}
        onSwitchLanguage={switchLanguage}
      />
    );
  } else if (route.name === "modules") {
    screen = (
      <Modules
        copy={copy}
        lang={lang}
        modules={course.modules}
        progress={progress}
        onBack={goBack}
        onSwitchLanguage={switchLanguage}
      />
    );
  } else if (route.name === "module") {
    screen = (
      <Lessons
        copy={copy}
        lang={lang}
        module={contentApi.getModuleById(route.id)}
        onBack={goBack}
        onSwitchLanguage={switchLanguage}
      />
    );
  }

  return <div className="app">{screen}</div>;
}
