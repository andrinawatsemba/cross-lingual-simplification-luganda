export const LANGUAGES = ["lug", "eng"];
export const DEFAULT_LANGUAGE = "lug";

const SHARED = {
  brand: "SOMA",
  welcomeTagline: "yiga mululimi lwo",
  start: "tugende tusome",
  homeTagline: "knowledge is power (Okumanya Manyi)",
  course: "Artificial Intelligence (amagezi agakolebwa Kompyuta)",
  modulesHeading: "emisomo",
  preparing: "Amasomo gategekebwa",
};

export const copy = {
  lug: {
    ...SHARED,
    back: "Emabega",
    finish: "Maliriza essomo",
    startFresh: "Tandika obuggya",
    confirmFresh: "Yee, tandika buggya",
    cancel: "Sazaamu",
    clearNote: "Kino kijja okusiimuula by’otuseeko ku kyuma kino.",
    switchTo: "English",
  },
  eng: {
    ...SHARED,
    back: "Back",
    finish: "Finish lesson",
    startFresh: "Start fresh",
    confirmFresh: "Yes, start fresh",
    cancel: "Cancel",
    clearNote: "This clears your progress on this device.",
    switchTo: "Luganda",
  },
};

// Andy fills the Luganda. Never replace this with invented Luganda.
export const CONTINUE_LUG = "[LUG: Continue where you left off]";

// Andy's sentence for a lesson or module that is not available (supplied 2026-11-12).
export const NOT_AVAILABLE_LUG = "[Lino Essomo Teliliwo: This lesson is not available.]";

// Andy fills the Luganda heading for the key words panel.
export const KEY_WORDS_LUG = "[LUG: Key words]";

export function notAvailableMessage(lang) {
  return lang === "lug" ? NOT_AVAILABLE_LUG : "This lesson is not available.";
}

export function keyWordsLabel(lang) {
  return lang === "lug" ? KEY_WORDS_LUG : "Key words";
}

export function continueLabel(lang) {
  return lang === "lug" ? CONTINUE_LUG : "Continue where you left off";
}

// Luganda mode shows numbers only, so no English words leak in.
export function cardFacts(lang, lessonCount, minutes) {
  if (lang === "lug") return `${lessonCount} · ~${minutes} min`;
  const lessons = lessonCount === 1 ? "lesson" : "lessons";
  return `${lessonCount} ${lessons} · about ${minutes} min`;
}

export function progressFacts(lang, done, total) {
  return lang === "lug" ? `${done} / ${total}` : `${done} of ${total} done`;
}

export function copyFor(lang) {
  return copy[lang] ?? copy[DEFAULT_LANGUAGE];
}

export function nextLanguage(lang) {
  return lang === "lug" ? "eng" : "lug";
}
