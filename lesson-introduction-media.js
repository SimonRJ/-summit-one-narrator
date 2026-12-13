const localSlots = new Set([1, 2, 3, 4, 5, 6]);
const online = new Map();
const recorded = new Map();
let recordedCatalogue;
let studiesLoaded = false;
let remoteLoaded = false;

export function introductionCatalogueComplete() {
  return studiesLoaded && remoteLoaded;
}

function readLocalCatalogue(path) {
  return fetch(new URL(path, import.meta.url), {signal: AbortSignal.timeout(5500)})
    .then(response => {
      if (!response.ok) throw Error("Recorded lesson guides are unavailable");
      return response.json();
    });
}

function loadRecordedStudies() {
  if (recordedCatalogue) return recordedCatalogue;
  recordedCatalogue = Promise.allSettled([
    readLocalCatalogue("./data/recorded-studies.json?v=lesson-films-20261203l"),
    readLocalCatalogue("./data/published-lesson-films.json")
  ]).then(results => {
    for (const result of results) {
      if (result.status !== "fulfilled") continue;
      const catalogue = result.value;
      for (const [id, guide] of Object.entries(catalogue.lessons)) {
        const slot = Number(id.slice(1));
        const base = (guide.release || catalogue.release) + (guide.fileStem || id);
        recorded.set(slot, {id, slot, status: "verified", ...guide,
          movie: base + ".mp4", poster: base + "-poster.jpg"});
      }
    }
    studiesLoaded = results.every(result => result.status === "fulfilled");
    if (!studiesLoaded) recordedCatalogue = undefined;
  }).catch(() => { recordedCatalogue = undefined; });
  return recordedCatalogue;
}

export async function loadRecordedIntroduction(slot) {
  await loadRecordedStudies();
  return recorded.get(slot);
}

export function assignPublishedLessonFilms(lessons, films) {
  const byId = new Map(films.filter(film => film.movie).map(film => [film.id, film]));
  for (const lesson of lessons.values()) {
    const ownId = "S" + String(lesson.slot).padStart(3, "0");
    const film = byId.get(ownId) || byId.get(lesson.videoId);
    if (film) {
      const dedicated = film.id === ownId;
      const bridge = dedicated || lesson.movie !== film.movie ? film.bridge : lesson.bridge;
      Object.assign(lesson, {videoId: film.id, videoTitle: film.title, movie: film.movie,
        bridge, filmUse: dedicated ? "dedicated" : "technique"});
    }
    const movie = lesson.filmUse || !lessonIntroId(lesson.slot)
      ? lesson.movie : introMediaSource(lesson.videoId).movie;
    const correction = lessonFilmCorrection(movie);
    if (correction && !lesson.bridge?.includes(correction)) {
      lesson.bridge = [lesson.bridge, correction].filter(Boolean).join(" ");
    }
  }
}
const repository = "SimonRJ/-summit-one-narrator";
const catalogueRoot = "https://raw.githubusercontent.com/" + repository
  + "/refs/heads/lesson-intro-catalog/data/";
const releaseRoot = "https://github.com/" + repository + "/releases/download/lesson-introductions/";
const pairingExamples = new Map([
  [releaseRoot + "S114-Intro.mp4", "234 pairs with 243"],
  [releaseRoot + "S146-Intro.mp4", "315 pairs with 351"]
]);

export function digitPairingCorrection(movie) {
  const pair = pairingExamples.get(movie?.split(/[?#]/, 1)[0]);
  return pair ? "Correction to the exam-style challenge. Keep the hundreds digit fixed and swap the tens and units. For example, "
    + pair + ". Both numbers are multiples of nine." : "";
}
export function lessonFilmCorrection(movie) {
  if (movie?.split(/[?#]/, 1)[0] === releaseRoot + "S130-Intro.mp4") {
    return "Correction to the exam-style challenge. The four team counts are 150, 225, 100 and 60. "
      + "The last two groups have three artists with one builder or one coder. Together the four groups make 535 teams.";
  }
  return digitPairingCorrection(movie);
}
export const INTRO_MEDIA_VERSION = "lesson-intros-v2";
const updatedMedia = { S001: "intro-20261116-illustrated", S002: "intro-20261116-illustrated", S003: "intro-20261116-illustrated", S004: "intro-20261116-illustrated", S005: "intro-20261116-illustrated", S006: "intro-20261116-illustrated" };

let loading;
let loadedAt = -Infinity;

export function lessonIntroId(slot) {
  const number = Number(slot);
  return localSlots.has(number) || recorded.has(number) || online.get(number)?.status === "verified"
    ? "S" + String(number).padStart(3, "0") : null;
}

export function introMediaSource(id) {
  if (!/^S[0-9]{3}$/.test(id)) throw new TypeError("Invalid lesson ID");
  const slot = Number(id.slice(1));
  if (recorded.has(slot)) {
    const {movie, poster} = recorded.get(slot);
    return {movie, poster};
  }
  const base = localSlots.has(slot) ? "media/" : releaseRoot;
  const entry = localSlots.has(slot) ? null : online.get(slot);
  // Keep illustration=1 for older app versions, which can still play v1.
  const edition = entry?.illustration === 2 || (entry?.illustration === 1 && entry?.illustratedRevision === 2)
    ? "-Illustrated-v2" : entry?.illustration === 1 ? "-Illustrated" : "";
  const suffix = base === "media/" ? "?v=" + (updatedMedia[id] ?? INTRO_MEDIA_VERSION) : "";
  const path = base + id + "-Intro" + edition;
  return {
    movie: path + ".mp4" + suffix,
    poster: path + "-poster.jpg" + suffix,
  };
}

// A revisited lesson can keep an earlier cut. Only offer chapters for the cut being played.
export function introductionGuideHref(id, movie, page = globalThis.location?.href) {
  if (!/^S[0-9]{3}$/.test(id) || !movie || !page) return null;
  const slot = Number(id.slice(1));
  if (lessonIntroId(slot) !== id) return null;
  const selected = new URL(movie, page);
  const guide = new URL(introMediaSource(id).movie, page);
  if (selected.origin !== guide.origin || selected.pathname !== guide.pathname) return null;
  return localSlots.has(slot) ? 'watch-intro-' + id.toLowerCase() + '.html'
    : 'watch-lesson-intro.html?slot=' + slot;
}

async function readJson(path) {
  const response = await fetch(catalogueRoot + path + "?v=" + Math.floor(Date.now() / 20000), {
    cache: "no-store", credentials: "omit", signal: AbortSignal.timeout(5500),
  });
  if (!response.ok) throw new Error("Lesson introduction catalogue unavailable");
  return response.json();
}

function normaliseEntry(entry) {
  if (typeof entry?.id !== "string" || !/^S[0-9]{3}$/.test(entry.id)) return null;
  const slot = Number(entry.id.slice(1));
  if (slot <= 6 || slot > 372) return null;
  if (!["checking","verified"].includes(entry.status) || typeof entry.title !== "string") return null;
  if (!Number.isFinite(entry.seconds) || entry.seconds < 1 || entry.seconds > 600) return null;
  return {...entry, slot};
}

export function loadIntroductionCatalogue() {
  const latest = () => [...new Map([...online, ...recorded]).values()].sort((a,b) => a.slot - b.slot);
  const studies = loadRecordedStudies();
  // The six standalone lessons and 277 embedded guides cover the whole course.
  // Use the external catalogue only to recover from a missing or older file.
  loading ??= studies.then(async () => {
    if (studiesLoaded && recorded.size === 277) {
      online.clear();
      remoteLoaded = true;
      return;
    }
    if (Date.now() - loadedAt < 30_000) return;
    await readJson("lesson-intros-live.json")
    .then(catalogue => {
      if (catalogue.version !== 1 || !Array.isArray(catalogue.entries)) throw Error("Invalid lesson catalogue");
      online.clear();
      for (const raw of catalogue.entries) {
        const entry = normaliseEntry(raw);
        if (entry) online.set(entry.slot, entry);
      }
      remoteLoaded = true;
      loadedAt = Date.now();
    })
    .catch(() => { remoteLoaded = false; });
  }).then(latest)
    .finally(() => { loading = undefined; });
  return loading;
}

export async function loadIntroductionDetails(id) {
  if (!/^S[0-9]{3}$/.test(id)) throw new TypeError("Invalid lesson ID");
  await loadRecordedStudies();
  const study = recorded.get(Number(id.slice(1)));
  if (study) return study;
  const edition = online.get(Number(id.slice(1)))?.detailsEdition === 1 ? "-Illustrated" : "";
  return readJson("lesson-intros/" + id + edition + ".json");
}
