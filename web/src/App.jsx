import { useEffect, useState } from "react";

import { contentApi } from "./contentApi.js";
import { DEFAULT_LANGUAGE, copyFor, nextLanguage } from "./copy.js";
import { parseHash } from "./router.js";
import CourseHome from "./screens/CourseHome.jsx";
import Lessons from "./screens/Lessons.jsx";
import Modules from "./screens/Modules.jsx";
import Welcome from "./screens/Welcome.jsx";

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
  const goBack = () => window.history.back();
  const switchLanguage = () => setLang((current) => nextLanguage(current));

  let screen = <Welcome copy={copy} />;
  if (route.name === "home") {
    screen = <CourseHome copy={copy} onBack={goBack} onSwitchLanguage={switchLanguage} />;
  } else if (route.name === "modules") {
    screen = (
      <Modules
        copy={copy}
        lang={lang}
        modules={course.modules}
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
