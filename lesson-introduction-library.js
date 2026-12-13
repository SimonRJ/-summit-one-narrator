import {lessonFilmCorrection,introductionCatalogueComplete,introMediaSource,loadIntroductionCatalogue,loadIntroductionDetails,loadRecordedIntroduction} from "./lesson-introduction-media.js?v=course-20261213";

const formatTime = value => Math.floor(value / 60) + ":" + String(Math.floor(value % 60)).padStart(2,"0");
const watchHref = slot => "watch-lesson-intro.html?slot=" + slot;

function element(tag, text, classes) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (classes) node.className = classes;
  return node;
}

let courseLessons;
function loadCourseLessons() {
  courseLessons ??= fetch("./data/sessions-372.json")
    .then(response => {
      if (!response.ok) throw Error("Session list unavailable");
      return response.json();
    })
    .then(course => course.sessions.filter(session => session.type === "LESSON"))
    .catch(() => { courseLessons = undefined; return []; });
  return courseLessons;
}

let galleryMessage = "";
const search = document.getElementById("filmSearch");
const clearSearch = document.getElementById("clearSearch");

function filterGallery(gallery) {
  const query = search?.value.trim().toLowerCase() || "";
  const exact = query.match(/^(?:(?:session|lesson|s|#)\s*)?0*(\d{1,3})$/);
  const words = query.split(/\s+/);
  let matches = 0;
  for (const row of gallery.children) {
    const number = Number(row.querySelector(".number").textContent);
    const text = row.textContent.toLowerCase();
    row.hidden = exact ? number !== Number(exact[1]) : !words.every(word => text.includes(word));
    if (!row.hidden) matches++;
  }
  if (clearSearch) clearSearch.hidden = !search.value;
  const status = document.getElementById("introProgress");
  const result = matches ? matches + (matches === 1 ? " lesson found" : " lessons found")
    : "No matches. Try a topic or a session number.";
  const message = query ? result : galleryMessage;
  if (status && status.textContent !== message) status.textContent = message;
}

async function addToGallery(gallery) {
  const [catalogue, sessions] = await Promise.all([loadIntroductionCatalogue(), loadCourseLessons()]);
  const films = new Map(catalogue.filter(entry => entry.status === "verified").map(entry => [entry.slot, entry]));
  const rows = new Map([...gallery.querySelectorAll("li[data-intro-slot]")].map(row => [Number(row.dataset.introSlot), row]));
  // The first six films have standalone players and stay usable without the catalogue.
  const lessons = sessions.length ? sessions : [...films.values()].sort((a, b) => a.slot - b.slot);
  for (const session of lessons) {
    if (session.slot <= 6) continue;
    const film = films.get(session.slot);
    const title = film?.title || session.focus;
    const label = film ? formatTime(film.seconds) : "Technique guide";
    const existing = rows.get(session.slot);
    if (existing) {
      const strong = existing.querySelector("strong");
      const small = existing.querySelector("small");
      if (strong.textContent !== title) strong.textContent = title;
      if (small.textContent !== label) small.textContent = label;
      const topic = existing.querySelector(".film-topic");
      if (topic) topic.textContent = session.focus && session.focus !== title ? session.focus : "";
      continue;
    }
    const li = element("li");
    li.dataset.introSlot = String(session.slot);
    const link = element("a");
    link.href = watchHref(session.slot);
    const description = element("span");
    description.append(element("strong", title),
      element("span", session.focus && session.focus !== title ? session.focus : "", "film-topic"));
    link.append(element("span", String(session.slot).padStart(2,"0"), "number"),
      description, element("small", label));
    li.append(link);
    const following = [...gallery.querySelectorAll("li[data-intro-slot]")]
      .find(row => Number(row.dataset.introSlot) > session.slot);
    gallery.insertBefore(li, following ?? null);
  }
  const count = 6 + [...films.keys()].filter(slot => slot > 6).length;
  galleryMessage = introductionCatalogueComplete()
    ? count + " of 283 lesson introductions available"
    : "Showing " + count + " lesson introductions. The full catalogue could not be loaded.";
  filterGallery(gallery);
}

async function showStudyAlternative(slot, catalogueReady) {
  const host = document.getElementById("introStudyGuide");
  if (!host || host.dataset.requested) return;
  host.dataset.requested = "true";
  try {
    const volume = slot <= 68 ? "read-watch-practise.json?v=lesson-films-20261203l" : "read-watch-practise-later.json?v=study-20261212";
    const [data, {methods}, {readingAvailable}, catalogue] = await Promise.all([
      fetch("./data/" + volume).then(response => {
        if (!response.ok) throw Error("Lesson text unavailable");
        return response.json();
      }),
      import("./curriculum.js?v=study-20261212"),
      import("./reviewed-lesson.js?v=study-20261212"),
      catalogueReady
    ]);
    const lesson = data.lessons.find(item => item.slot === slot);
    if (!lesson) return;
    const method = methods[lesson.skill];
    const heading = element("h2", "Session " + slot + " · " + lesson.headline);
    host.append(heading, element("p", lesson.intro));
    const example = lesson.example;
    host.append(element("h3", "Try it on paper"), element("p", example.prompt));
    if (example.figure) {
      const diagram = element("img");
      diagram.src = example.figure.src;
      diagram.alt = example.figure.alt;
      diagram.style.maxWidth = "100%";
      host.append(diagram);
    }
    if (example.prediction) host.append(element("p", example.prediction));
    const working = element("details");
    const steps = element("ol");
    for (const step of example.steps) steps.append(element("li", step));
    working.append(element("summary", "Show the working"), steps);
    host.append(working);
    if (readingAvailable(slot)) {
      const link = element("a", "Read this session’s worked example");
      link.href = "offline-reader.html?slot=" + slot;
      host.append(link);
    }
    const assigned = Number(lesson.videoId.slice(1));
    const published = catalogue.find(item => item.slot === assigned && item.status === "verified");
    const related = assigned !== slot && (assigned <= 6 || published);
    if (related || method) {
      const link = element("a", related ? "Watch the related film · " + (published?.title || lesson.videoTitle)
        : "Study this technique with a worked example");
      link.href = related ? watchHref(assigned) : "watch-" + method.video.toLowerCase().replace(".", "-") + ".html";
      const line = element("p");
      line.append(link);
      host.append(line);
    }
    host.hidden = false;
  } catch {
    // The app and video library remain reachable if the local teaching data cannot load.
    delete host.dataset.requested;
  }
}

async function showGuide(entry, correction, retry) {
  try {
    const details = await loadIntroductionDetails(entry.id);
    if (details.id !== entry.id || !Array.isArray(details.chapters) || !Array.isArray(details.transcript)) {
      throw new Error("Invalid chapter data");
    }
    const chapters = document.getElementById("introChapters");
    for (const chapter of details.chapters) {
      if (typeof chapter.title !== "string" || !Number.isFinite(chapter.start) || chapter.start < 0) continue;
      const row = element("li");
      const jump = element("button", chapter.title + " ");
      jump.type = "button";
      jump.dataset.time = String(chapter.start);
      jump.append(element("span", formatTime(chapter.start)));
      row.append(jump);
      chapters.append(row);
    }
    const transcript = document.getElementById("introTranscript");
    for (const line of details.transcript) {
      transcript.append(element("p", line));
      if (correction && /two end digits|four row totals/i.test(line)) transcript.append(element("p", correction));
    }
    document.getElementById("introContents").hidden = false;
  } catch {
    const guideStatus = document.getElementById("introGuideStatus");
    guideStatus.textContent = "Chapters and transcript could not load.";
    guideStatus.hidden = false;
    retry.hidden = false;
  }
}

async function showVideo(route) {
  const params = new URLSearchParams(window.location.search);
  const number = params.get("slot") || "";
  const status = document.getElementById("introStatus");
  const slot = Number(number);
  if (!/^[0-9]{1,3}$/.test(number) || slot < 1 || slot > 372) {
    status.textContent = "Choose a lesson from the video library.";
    return;
  }
  if (slot <= 6) {
    window.location.replace("watch-intro-s" + String(slot).padStart(3, "0") + ".html" + window.location.hash);
    return;
  }
  const retry = document.getElementById("introRetry");
  retry.addEventListener("click", () => window.location.reload());
  const catalogueReady = loadIntroductionCatalogue();
  const entry = await loadRecordedIntroduction(slot)
    ?? (await catalogueReady).find(item => item.slot === slot && item.status === "verified");
  if (!entry) {
    const complete = introductionCatalogueComplete();
    status.textContent = complete
      ? "No lesson introduction is published for session " + slot + "."
      : "The full catalogue could not be loaded. Reconnect and try again.";
    retry.hidden = complete;
    await showStudyAlternative(slot, catalogueReady);
    return;
  }
  const title = document.getElementById("introTitle");
  title.textContent = entry.title;
  document.title = entry.title + " · Summit One";
  document.getElementById("introLessonNumber").textContent = "Lesson " + entry.slot + " · " + formatTime(entry.seconds);
  const player = document.getElementById("introFilm");
  const media = introMediaSource(entry.id);
  const releases = "https://github.com/SimonRJ/-summit-one-narrator/releases/download/";
  const hasRevision = media.movie === releases + "lesson-introductions/S146-Intro.mp4";
  const showRevision = hasRevision && params.get("edition") === "revised";
  player.setAttribute("aria-label", entry.title + " with English captions");
  if (showRevision) {
    const numberLabel = document.getElementById("introLessonNumber");
    numberLabel.textContent = "Lesson " + entry.slot + " · Revised film";
    player.addEventListener("loadedmetadata", () => {
      if (Number.isFinite(player.duration)) numberLabel.textContent += " · " + formatTime(player.duration);
    }, {once: true});
  } else {
    player.poster = media.poster;
  }
  const correction = showRevision ? "" : lessonFilmCorrection(media.movie);
  const chapterNote = correction || {
    "S019-Intro-Illustrated.mp4": "At 0:45 the two squares removed are the two leftmost squares of the top row. The domino shown fits the two squares that remain in that row.",
    "S020-Intro-Illustrated.mp4": "At 2:18, twelve full cycles account for powers 1 to 48. The next exponent is 49. It occupies position 1 in the next cycle.",
    "S102-Intro.mp4": "Correction: keep the hundreds digit fixed and swap tens and units, so 153 becomes 135. The film’s phrase “two end digits” is incorrect here."
  }[new URL(media.movie, document.baseURI).pathname.split("/").pop()];
  if (chapterNote && !showRevision) player.after(element("p", chapterNote));
  if (hasRevision) {
    const editionLink = element("a", showRevision ? "Earlier film with chapters and transcript" : "Watch the revised film");
    editionLink.href = watchHref(slot) + (showRevision ? "" : "&edition=revised");
    const editionNav = element("p");
    editionNav.append(editionLink);
    route.append(editionNav);
  }

  const source = element("source");
  source.src = showRevision ? releases + "lesson-film-s146-ae8626853663/S146.mp4" : media.movie;
  source.type = "video/mp4";
  function playbackUnavailable() {
    status.textContent = "The video could not load. Check your connection and try again.";
    status.hidden = false;
    retry.hidden = false;
    showStudyAlternative(slot, catalogueReady);
  }
  player.addEventListener("error", playbackUnavailable, {once: true});
  source.addEventListener("error", playbackUnavailable, {once: true});
  player.append(source);
  player.load();
  route.hidden = false;
  status.hidden = true;

  if (!showRevision) await showGuide(entry, correction, retry);

  const available = (await catalogueReady).filter(item => item.status === "verified");
  const previous = available.filter(item => item.slot < entry.slot).at(-1);
  if (previous || entry.slot === 8) {
    const link = element("a", "← Previous lesson");
    link.rel = "prev";
    link.href = previous ? watchHref(previous.slot) : "watch-intro-s006.html";
    document.getElementById("introNavigation").prepend(link);
  }
  const next = available.find(item => item.slot > entry.slot);
  if (next) {
    const link = element("a", "Next lesson →");
    link.rel = "next";
    link.href = watchHref(next.slot);
    document.getElementById("introNavigation").append(link);
  }
}
const gallery = document.getElementById("introGallery");
if (gallery) {
  if (search && clearSearch) {
    // Restore a search on Back without storing it on a student account.
    search.value = history.state?.filmSearch || "";
    const update = () => {
      filterGallery(gallery);
      history.replaceState({...history.state, filmSearch: search.value}, "");
    };
    search.addEventListener("input", update);
    clearSearch.addEventListener("click", () => { search.value = ""; update(); search.focus(); });
  }
  addToGallery(gallery);
  const refresh = () => { if (!document.hidden) addToGallery(gallery); };
  document.addEventListener("visibilitychange", refresh);
  window.addEventListener("online", refresh);
  setInterval(refresh, 45_000);
}
const route = document.getElementById("introWatch");
if (route) showVideo(route);
