export const DATA_URL = "/data/approved.json";
export const DEFAULT_LANGUAGE = "lug";
export const LANGUAGES = ["lug", "eng"];
export const PROGRESS_KEY = "soma.progress";
export const LANGUAGE_KEY = "soma.language";

export function emptyCourse() {
  return {
    schemaVersion: 1,
    defaultLanguage: DEFAULT_LANGUAGE,
    languages: [...LANGUAGES],
    modules: [],
  };
}

function text(value) {
  return typeof value === "string" && value.trim() !== "" ? value : null;
}

function approvedField(version, field) {
  if (!version || version.stage !== "approved") return null;
  return text(version[field]);
}

function order(value) {
  const number = Number(value);
  return Number.isFinite(number) ? number : Number.MAX_SAFE_INTEGER;
}

function byOrder(a, b) {
  return a.order - b.order;
}

function keyTerms(value) {
  return Array.isArray(value) ? value.filter((term) => typeof term === "string" && term.trim() !== "") : [];
}

function keyTermEntries(value) {
  if (!Array.isArray(value)) return [];
  return value
    .map((entry) => ({
      term: text(entry?.term),
      explanation: text(entry?.explanation),
    }))
    .filter((entry) => entry.term && entry.explanation);
}

function versionTerms(version) {
  return version && version.stage === "approved" ? keyTermEntries(version.keyTerms) : [];
}

function normalizeLesson(raw, moduleId) {
  const id = text(raw?.id);
  const versions = raw?.versions ?? {};
  const engTitle = approvedField(versions.eng, "title");
  const engText = approvedField(versions.eng, "text");
  const lugTitle = approvedField(versions.lug, "title");
  const lugText = approvedField(versions.lug, "text");
  if (!id || !engTitle || !engText || !lugTitle || !lugText) return null;
  return {
    id,
    moduleId,
    order: order(raw.order),
    keyTerms: keyTerms(raw.keyTerms),
    versions: {
      eng: {
        title: engTitle,
        text: engText,
        stage: "approved",
        keyTerms: versionTerms(versions.eng),
      },
      lug: {
        title: lugTitle,
        text: lugText,
        stage: "approved",
        keyTerms: versionTerms(versions.lug),
      },
    },
  };
}

function normalizeModule(raw) {
  const id = text(raw?.id);
  const versions = raw?.versions ?? {};
  const engName = approvedField(versions.eng, "name");
  const lugName = approvedField(versions.lug, "name");
  if (!id || !engName || !lugName) return null;
  const lessons = (Array.isArray(raw.lessons) ? raw.lessons : [])
    .map((lesson) => normalizeLesson(lesson, id))
    .filter(Boolean)
    .sort(byOrder);
  if (lessons.length === 0) return null;
  return {
    id,
    order: order(raw.order),
    versions: {
      eng: { name: engName, stage: "approved" },
      lug: { name: lugName, stage: "approved" },
    },
    lessons,
  };
}

export function normalizeCourse(raw) {
  if (!raw || typeof raw !== "object" || !Array.isArray(raw.modules)) return emptyCourse();
  const modules = raw.modules.map(normalizeModule).filter(Boolean).sort(byOrder);
  return {
    schemaVersion: 1,
    defaultLanguage: DEFAULT_LANGUAGE,
    languages: [...LANGUAGES],
    modules,
  };
}

function sameId(a, b) {
  return typeof a === "string" && typeof b === "string" && a.toLowerCase() === b.toLowerCase();
}

export function emptyProgress() {
  return { completed: [], lastModule: null };
}

export function normalizeProgress(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return emptyProgress();
  const completed = Array.isArray(raw.completed)
    ? [...new Set(raw.completed.filter((id) => typeof id === "string" && id.trim() !== ""))]
    : [];
  const lastModule = text(raw.lastModule)?.trim() ?? null;
  return { completed, lastModule };
}

// Words per minute used for the "about X min" facts.
export const WORDS_PER_MINUTE = 60;

export function readingMinutes(lessons, lang) {
  return (Array.isArray(lessons) ? lessons : []).reduce((total, lesson) => {
    const body = lesson?.versions?.[lang]?.text ?? "";
    const words = body.trim() === "" ? 0 : body.trim().split(/\s+/).length;
    return total + Math.max(1, Math.ceil(words / WORDS_PER_MINUTE));
  }, 0);
}

function defaultStorage() {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}

export function createContentApi({ fetchImpl, url = DATA_URL, storage } = {}) {
  let current = emptyCourse();
  let pending = null;
  const request = fetchImpl ?? ((resource, options) => globalThis.fetch(resource, options));
  const store = storage ?? defaultStorage();

  async function load() {
    if (pending) return pending;
    pending = (async () => {
      try {
        const response = await request(url, { headers: { accept: "application/json" } });
        if (!response.ok) return emptyCourse();
        current = normalizeCourse(await response.json());
      } catch {
        current = emptyCourse();
      }
      return current;
    })();
    return pending;
  }

  function readProgress() {
    try {
      const raw = store?.getItem(PROGRESS_KEY);
      return raw ? normalizeProgress(JSON.parse(raw)) : emptyProgress();
    } catch {
      return emptyProgress();
    }
  }

  function saveProgress(next) {
    const clean = normalizeProgress(next);
    try {
      store?.setItem(PROGRESS_KEY, JSON.stringify(clean));
    } catch {
      // storage blocked: this visit still works, but nothing is kept
    }
    return clean;
  }

  function markLessonDone(lessonId, moduleId) {
    const id = text(lessonId);
    if (!id) return readProgress();
    const progress = readProgress();
    const alreadyDone = progress.completed.some((entry) => sameId(entry, id));
    const completed = alreadyDone ? progress.completed : [...progress.completed, id];
    return saveProgress({
      completed,
      lastModule: text(moduleId) ?? progress.lastModule,
    });
  }

  function clearProgress() {
    try {
      store?.removeItem(PROGRESS_KEY);
    } catch {
      // storage blocked: nothing to clear
    }
    return emptyProgress();
  }

  function readLanguage() {
    try {
      const saved = store?.getItem(LANGUAGE_KEY);
      return LANGUAGES.includes(saved) ? saved : DEFAULT_LANGUAGE;
    } catch {
      return DEFAULT_LANGUAGE;
    }
  }

  function saveLanguage(lang) {
    const next = LANGUAGES.includes(lang) ? lang : DEFAULT_LANGUAGE;
    try {
      store?.setItem(LANGUAGE_KEY, next);
    } catch {
      // storage blocked: this visit still works, but the choice is not kept
    }
    return next;
  }

  return {
    load,
    getCourse: () => current,
    getModules: () => current.modules,
    getLessons,
    getModuleById,
    getLessonById,
    getProgress: readProgress,
    saveProgress,
    markLessonDone,
    clearProgress,
    getLanguage: readLanguage,
    setLanguage: saveLanguage,
  };

  function getModuleById(id) {
    return current.modules.find((module) => sameId(module.id, id)) ?? null;
  }

  function getLessons(moduleId) {
    return getModuleById(moduleId)?.lessons ?? [];
  }

  function getLessonById(id) {
    for (const module of current.modules) {
      const lesson = module.lessons.find((entry) => sameId(entry.id, id));
      if (lesson) return lesson;
    }
    return null;
  }
}

export const contentApi = createContentApi();
