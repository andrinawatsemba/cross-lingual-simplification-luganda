import { useEffect, useState } from "react";

import { contentApi } from "./contentApi.js";
import { copyFor, nextLanguage, notAvailableMessage } from "./copy.js";
import { parseHash, resolveRoute, routeHash } from "./router.js";
import CourseHome from "./screens/CourseHome.jsx";
import Lesson from "./screens/Lesson.jsx";
import Lessons from "./screens/Lessons.jsx";
import Modules from "./screens/Modules.jsx";
import NotAvailable from "./screens/NotAvailable.jsx";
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

function resumeRoute(modules) {
  if (window.location.hash !== "") return null;
  const lastModule = contentApi.getProgress().lastModule;
  if (!lastModule) return null;
  const module = modules.find((entry) => entry.id.toLowerCase() === lastModule.toLowerCase());
  if (!module) return null;
  const hash = routeHash({ name: "module", id: module.id });
  window.history.replaceState(null, "", hash);
  return { name: "module", id: module.id };
}

function parentHash(route, resolved) {
  if (route.name === "lesson" && resolved.name === "lesson") {
    return routeHash({ name: "module", id: resolved.module.id });
  }
  if (route.name === "module" && resolved.name === "module") {
    return routeHash({ name: "modules" });
  }
  if (route.name === "lesson" || route.name === "module" || route.name === "notFound") {
    return routeHash({ name: "home" });
  }
  return null;
}

// A directly opened link gets its parent behind it, so Back stays inside Soma.
function seedParent(hash, course) {
  if (hash === "") return;
  const route = parseHash(hash);
  const parent = parentHash(route, resolveRoute(course, route));
  if (!parent || parent === hash) return;
  window.history.replaceState(null, "", parent);
  window.history.pushState(null, "", hash);
}

export default function App() {
  const [course, setCourse] = useState(null);
  const [route, setRoute] = useState(() => parseHash(window.location.hash));
  const [lang, setLang] = useState(() => contentApi.getLanguage());
  const [progress, setProgress] = useState(() => contentApi.getProgress());

  useEffect(() => {
    const initialHash = window.location.hash;
    contentApi.load().then((loaded) => {
      const resumed = resumeRoute(loaded.modules);
      if (resumed) setRoute(resumed);
      else seedParent(initialHash, loaded);
      setCourse(loaded);
    });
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
  const switchLanguage = () => {
    const y = window.scrollY;
    setLang(contentApi.setLanguage(nextLanguage(lang)));
    window.requestAnimationFrame(() => window.scrollTo(0, y));
  };
  const markDone = (lesson, module) => {
    setProgress(contentApi.markLessonDone(lesson.id, module.id));
  };
  const startFresh = () => {
    setProgress(contentApi.clearProgress());
    window.location.hash = routeHash({ name: "welcome" });
  };

  const resolved = resolveRoute(course, route);
  let screen = <Welcome copy={copy} />;
  if (resolved.name === "home") {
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
  } else if (resolved.name === "modules") {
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
  } else if (resolved.name === "module") {
    screen = (
      <Lessons
        copy={copy}
        lang={lang}
        module={resolved.module}
        progress={progress}
        onStartFresh={startFresh}
        onBack={goBack}
        onSwitchLanguage={switchLanguage}
      />
    );
  } else if (resolved.name === "lesson") {
    screen = (
      <Lesson
        copy={copy}
        lang={lang}
        lesson={resolved.lesson}
        module={resolved.module}
        onMarkDone={markDone}
        onBack={goBack}
        onSwitchLanguage={switchLanguage}
      />
    );
  } else if (resolved.name === "notAvailable") {
    screen = (
      <NotAvailable
        copy={copy}
        message={notAvailableMessage(lang)}
        onBack={goBack}
        onSwitchLanguage={switchLanguage}
      />
    );
  }

  return <div className="app">{screen}</div>;
}
