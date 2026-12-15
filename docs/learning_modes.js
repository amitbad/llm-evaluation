"use strict";

const mainSidebar = document.getElementById("academy-sidebar-main");
const courseSidebar = document.getElementById("complete-sidebar");

const guidedLearning = (() => {
  const data = curriculum;
  const catalog = document.getElementById("quick-catalog");
  const plans = Array.from(document.querySelectorAll("[data-quick-plan]"));
  const indicators = Array.from(document.querySelectorAll("[data-plan-progress]"));
  const returnToPlan = document.getElementById("return-to-plan");
  const hosted = location.protocol === "https:" || location.protocol === "http:";
  const road = CurriculumRoadmap;
  const guided = name => document.getElementById("guided-" + name);
  const lastViewed = new Map();
  let active = null;
  let mounted = null;

  const pathHash = key => "#quick-" + key.toLowerCase();
  const lessonHash = (key, topic) => pathHash(key) + "/" + topic.toLowerCase();

  function resolve(hash) {
    const match = /^#quick-([a-g])(?:\/(m\d{2}-t\d{2}))?$/.exec(hash);
    if (!match) return null;
    const path = data.paths[match[1].toUpperCase()];
    const index = path.closure.indexOf(match[2]?.toUpperCase());
    return {path, index, topic: path.closure[index], overview: pathHash(path.id)};
  }

  function restoreMaterial() {
    if (!mounted) return;
    for (const [link, href] of mounted.links) link.setAttribute("href", href);
    if (mounted.outline) {
      mounted.outline.home.append(mounted.outline.objective);
      mounted.outline.section.hidden = true;
    }
    mounted.parent.append(mounted.node);
    mounted = null;
  }

  function mountMaterial(route) {
    const node = document.getElementById("material-" + route.topic.toLowerCase());
    const section = node.querySelector(".lesson-objectives");
    let outline = null;
    if (section) {
      const moduleId = data.topics[route.topic].module.toLowerCase();
      const objective = document.getElementById("module-objectives-" + moduleId);
      outline = {objective, home: objective.parentElement, section};
      section.querySelector("[data-lesson-objectives]").append(objective);
      section.hidden = false;
    }
    const links = Array.from(node.querySelectorAll('a[href^="#m"]'), link => [link, link.getAttribute("href")]);
    mounted = {node, links, parent: node.parentElement, outline};
    for (const [link, href] of links) {
      const topic = href.slice(1).toUpperCase();
      if (route.path.closure.includes(topic)) link.setAttribute("href", lessonHash(route.path.id, topic));
      else link.removeAttribute("href");
    }
    guided("material").append(node);
  }

  function syncProgress() {
    const {statuses, selectedPath} = progressState.current();
    for (const indicator of indicators) {
      const useSelection = indicator.dataset.planProgress === "selected";
      const path = data.paths[useSelection ? (selectedPath || "A") : indicator.dataset.planProgress];
      const progress = LearningProgress.routeProgress(path, data.topics, statuses);
      const label = indicator.querySelector("[data-resume-path]");
      if (label) label.textContent = selectedPath ? path.title : "Beginner starting point";
      const pct = Math.round(progress.completed * 100 / path.closure.length);
      const pctLabel = indicator.querySelector("[data-plan-pct]");
      if (pctLabel) pctLabel.textContent = pct + "% complete";
      indicator.querySelector("[data-plan-status]").textContent =
        progress.next ? (pctLabel ? "(" : "") + progress.completed + " completed · " + progress.remaining +
          " remaining · " + LearningProgress.duration(progress.hours) + " left" + (pctLabel ? ")" : "")
          : "Path complete. All " + progress.completed + " required lessons are complete.";
      const next = indicator.querySelector("[data-plan-next]");
      next.hidden = !progress.next;
      if (progress.next) {
        const topic = data.topics[progress.next];
        next.href = indicator.dataset.guided !== undefined ? lessonHash(path.id, topic.id) : "#" + topic.id.toLowerCase();
        const started = progress.completed || statuses[topic.id] || lastViewed.has(path.id);
        next.textContent = (started ? "Continue Learning: " : "Start Learning: ") + topic.title;
      }
    }
    for (const plan of plans) {
      const path = data.paths[plan.dataset.quickPlan];
      const current = lastViewed.get(path.id) || LearningProgress.routeProgress(path, data.topics, statuses).next;
      for (const step of plan.querySelectorAll("[data-step]")) {
        const {step: topic} = step.dataset;
        const complete = statuses[topic] === "Completed";
        step.classList.toggle("is-complete", complete);
        const link = step.querySelector("a");
        if (topic === current) link.setAttribute("aria-current", "step");
        else link.removeAttribute("aria-current");
        const state = step.querySelector("[data-lesson-state]");
        state.hidden = false;
        state.textContent = (topic === current ? "Current lesson · " : "") + (statuses[topic] || "Not Started");
      }
    }
    returnToPlan.hidden = !selectedPath;
    if (selectedPath) {
      const last = lastViewed.get(selectedPath);
      const link = returnToPlan.querySelector("a");
      link.href = last ? lessonHash(selectedPath, last) : pathHash(selectedPath);
      link.textContent = "Return to Quick Learning: " + data.paths[selectedPath].title;
    }
    if (active) {
      const status = statuses[active.topic];
      const complete = status === "Completed";
      const progress = LearningProgress.routeProgress(active.path, data.topics, statuses);
      const total = active.path.closure.length;
      guided("progress").max = total;
      guided("progress").value = progress.completed;
      guided("progress-label").textContent = progress.completed + " of " + total + " lessons completed";
      guided("complete").setAttribute("aria-disabled", String(complete));
      guided("complete").textContent = complete ? "Completed" : "Mark as Completed";
      guided("status").textContent = "Lesson progress: " + (status || "Not Started");
    }
  }

  function pathGraph(path) {
    return road.graph(data, {
      mode: "topic", selection: road.target(data, path.id),
      exporting: true, exportPath: true, title: path.title, markerPrefix: "plan-" + path.id.toLowerCase() + "-arrow-",
    });
  }

  function show(hash, route) {
    restoreMaterial();
    active = route?.topic ? route : null;
    guided("lesson").hidden = !active;
    if (route || ["#quick", "#paths", "#preparation", "#preparation-packet"].includes(hash)) {
      catalog.hidden = Boolean(route);
      for (const plan of plans) plan.hidden = Boolean(active) || plan.dataset.quickPlan !== route?.path.id;
    }
    if (active) {
      const {path, index, topic, overview} = active;
      lastViewed.set(path.id, topic);
      guided("path").textContent = path.title;
      guided("path").href = overview;
      guided("back").href = overview;
      guided("position").textContent = "Lesson " + (index + 1) + " of " + path.closure.length;
      guided("title").textContent = data.topics[topic].title;
      guided("estimate").textContent = LearningProgress.duration(data.topics[topic].hours) + " estimated study time";
      for (const [control, relative] of [["previous", -1], ["next", 1]]) {
        const neighbor = path.closure[index + relative];
        guided(control).hidden = !neighbor;
        guided(control).href = neighbor ? lessonHash(path.id, neighbor) : overview;
      }
      mountMaterial(active);
    }
    if (route && progressState.current().selectedPath !== route.path.id) progressState.select(route.path.id);
    else syncProgress();
    return active ? guided("lesson") : null;
  }

  guided("complete").addEventListener("click", () => {
    if (!active) return;
    const current = progressState.current();
    if (current.statuses[active.topic] === "Completed") return;
    progressState.apply({...current, statuses: {...current.statuses, [active.topic]: "Completed"}});
  });
  window.addEventListener("beforeprint", restoreMaterial);
  window.addEventListener("afterprint", () => {
    if (active && !mounted) mountMaterial(active);
  });

  for (const plan of plans) {
    const path = data.paths[plan.dataset.quickPlan];
    const fragment = "#quick-" + path.id.toLowerCase();
    const feedback = plan.querySelector("[data-plan-message]");
    const visual = plan.querySelector("[data-plan-visual]");
    visual.hidden = false;
    visual.addEventListener("toggle", () => {
      if (visual.open && !visual.querySelector("svg")) visual.querySelector("div").innerHTML = pathGraph(path).svg;
    });
    const share = plan.querySelector("[data-plan-share]");
    share.hidden = !hosted;
    plan.querySelector("[data-plan-sharing]").textContent = hosted
      ? "Copy a link to this exact path or download an offline copy."
      : "Share the downloaded HTML file. This local file address only works on your device.";
    share.addEventListener("click", async () => {
      const url = new URL("master-curriculum.html", location.href);
      url.hash = fragment;
      const field = plan.querySelector("[data-plan-url]");
      try {
        await navigator.clipboard.writeText(url.href);
        field.hidden = true;
        feedback.textContent = "Path link copied.";
      } catch {
        field.hidden = false;
        field.value = url.href;
        field.focus();
        field.select();
        feedback.textContent = "Copy the selected path link.";
      }
    });
    for (const button of plan.querySelectorAll("[data-plan-download]")) {
      button.hidden = false;
      button.addEventListener("click", async () => {
        const format = button.dataset.planDownload;
        const filename = "llm-evaluation-path-" + path.id.toLowerCase() + "-v" + data.revision + "." + format;
        button.disabled = true;
        try {
          let blob;
          if (format === "html") blob = new Blob([road.standaloneHTML(portableCurriculum, fragment.slice(1))], {type: "text/html;charset=utf-8"});
          else if (format === "svg") blob = new Blob([pathGraph(path).svg], {type: "image/svg+xml;charset=utf-8"});
          else {
            feedback.textContent = "Preparing PNG…";
            blob = await road.pngBlob(pathGraph(path), window);
          }
          road.saveBlob(blob, filename);
          feedback.textContent = format.toUpperCase() + " download requested.";
        } catch (error) {
          feedback.textContent = "Download could not be prepared. " + error.message;
        } finally {
          button.disabled = false;
        }
      });
    }
  }

  for (const indicator of indicators) indicator.hidden = false;
  document.addEventListener("curriculum-progress", syncProgress);
  show("#quick", null);
  return {resolve, show, lessonHash};
})();

const completeCourse = (() => {
  const data = curriculum;
  const shell = document.getElementById("complete-course");
  if (!shell) return {resolve: () => null, show: () => null, applyFilters() {}, expandAll() {}, hideDrawer() {}};
  const templates = document.getElementById("complete-course-templates");
  const overview = document.getElementById("complete-overview");
  const moduleView = document.getElementById("complete-module-view");
  const lessonView = document.getElementById("complete-lesson-view");
  const lessonHolder = document.getElementById("complete-lesson-material");
  const sidebar = document.getElementById("complete-sidebar");
  const backdrop = document.getElementById("complete-sidebar-backdrop");
  const openButton = document.getElementById("complete-nav-open");
  const closeButton = document.getElementById("complete-nav-close");
  const moduleButtons = Array.from(document.querySelectorAll("[data-complete-module-link]"));
  const lessonLinks = Array.from(document.querySelectorAll("[data-complete-lesson-link]"));
  const moduleCards = Array.from(document.querySelectorAll("[data-complete-card]"));
  const moduleOrder = Object.keys(data.modules);
  const topicOrder = Object.keys(data.topics);
  const lastTopicKey = "llm-evaluation-master-curriculum-last-topic-v1";
  const lastModuleKey = "llm-evaluation-master-curriculum-last-module-v1";
  let mounted = null;
  let activeRoute = null;
  let filtersState = null;
  let navigationMode = "single";

  function hideDrawer() {
    sidebar.classList.remove("is-open");
    backdrop.hidden = true;
    openButton?.setAttribute("aria-expanded", "false");
  }
  function showDrawer() {
    sidebar.classList.add("is-open");
    backdrop.hidden = false;
    openButton?.setAttribute("aria-expanded", "true");
  }
  openButton?.addEventListener("click", showDrawer);
  closeButton?.addEventListener("click", hideDrawer);
  backdrop?.addEventListener("click", hideDrawer);

  function resolve(hash) {
    if (hash === "#detail" || hash === "") return {kind: "overview"};
    const lesson = /^#(m\d{2}-t\d{2})$/i.exec(hash);
    if (lesson) {
      const topicId = lesson[1].toUpperCase();
      const topic = data.topics[topicId];
      return topic ? {kind: "lesson", topicId, moduleId: topic.module} : null;
    }
    const module = /^#(m\d{2})$/i.exec(hash);
    if (module) return data.modules[module[1].toUpperCase()] ? {kind: "module", moduleId: module[1].toUpperCase()} : null;
    return null;
  }

  function progressForModule(moduleId, statuses) {
    const topics = data.modules[moduleId].topics;
    const completed = topics.filter(id => statuses[id] === "Completed").length;
    const remaining = topics.length - completed;
    const next = topics.find(id => statuses[id] !== "Completed") || topics[0];
    return {completed, remaining, total: topics.length, next, percent: Math.round(completed * 100 / topics.length)};
  }

  function readStored(key) {
    try { return localStorage.getItem(key); } catch { return null; }
  }
  function writeStored(key, value) {
    try {
      if (value) localStorage.setItem(key, value);
      else localStorage.removeItem(key);
    } catch { /* ignore */ }
  }
  function remember(route) {
    if (route.kind === "lesson") {
      writeStored(lastTopicKey, route.topicId);
      writeStored(lastModuleKey, route.moduleId);
    } else if (route.kind === "module") {
      writeStored(lastModuleKey, route.moduleId);
    }
  }
  function rememberedLesson() {
    const topicId = readStored(lastTopicKey);
    return topicId && data.topics[topicId] ? topicId : null;
  }
  function rememberedModule() {
    const moduleId = readStored(lastModuleKey);
    return moduleId && data.modules[moduleId] ? moduleId : null;
  }

  function mountLesson(topicId) {
    if (mounted) mounted.parent.append(mounted.node);
    const node = document.getElementById("material-" + topicId.toLowerCase());
    mounted = {node, parent: node.parentElement};
    lessonHolder.append(node);
  }

  function clearViews() {
    overview.hidden = true;
    moduleView.hidden = true;
    lessonView.hidden = true;
  }

  function syncSidebar(statuses) {
    const activeModule = activeRoute?.moduleId || rememberedModule();
    for (const button of moduleButtons) {
      const moduleId = button.dataset.completeModuleLink;
      const progress = progressForModule(moduleId, statuses);
      const module = button.closest(".complete-nav-module");
      module.classList.toggle("is-active", moduleId === activeModule);
      const meta = button.querySelector("[data-complete-module-progress]");
      if (meta) meta.textContent = progress.percent + "% complete";
      const lessons = module.querySelector(".complete-nav-lessons");
      if (lessons) {
        if (navigationMode === "all") lessons.style.display = "block";
        else if (navigationMode === "none") lessons.style.display = "none";
        else lessons.style.display = "";  /* fall back to CSS is-active rule */
      }
    }
    for (const link of lessonLinks) {
      const topicId = link.dataset.completeLessonLink;
      const complete = statuses[topicId] === "Completed";
      link.classList.toggle("is-complete", complete);
      if (topicId === activeRoute?.topicId) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    for (const card of moduleCards) {
      const moduleId = card.dataset.completeCard;
      card.hidden = Boolean(filtersState && filtersState.visibleModules && !filtersState.visibleModules.has(moduleId));
      card.querySelector("[data-complete-card-progress]").textContent = progressForModule(moduleId, statuses).percent + "% complete";
    }
  }

  function syncOverview(statuses) {
    const completed = topicOrder.filter(id => statuses[id] === "Completed").length;
    const remaining = topicOrder.length - completed;
    document.getElementById("complete-overview-percent").textContent = Math.round(completed * 100 / topicOrder.length) + "% complete";
    document.getElementById("complete-overview-status").textContent = completed + " completed · " + remaining + " remaining";
    document.getElementById("complete-overview-remaining").textContent = String(remaining);
    document.getElementById("complete-overview-progress").value = completed;
    const continueLink = document.getElementById("complete-continue");
    const remembered = rememberedLesson();
    if (remembered || completed > 0) {
      const topicId = remembered || topicOrder.find(id => statuses[id] !== "Completed") || topicOrder[0];
      continueLink.hidden = false;
      continueLink.href = "#" + topicId.toLowerCase();
      continueLink.textContent = "Continue Learning";
    } else {
      continueLink.hidden = true;
    }
  }

  function showOverview() {
    clearViews();
    overview.hidden = false;
    activeRoute = {kind: "overview", moduleId: rememberedModule()};
    sync();
    return overview;
  }

  function showModule(route) {
    clearViews();
    moduleView.hidden = false;
    activeRoute = route;
    navigationMode = "single";
    remember(route);
    const module = data.modules[route.moduleId];
    const progress = progressForModule(route.moduleId, progressState.current().statuses);
    document.getElementById("complete-module-breadcrumb").textContent = module.title;
    document.getElementById("complete-module-kicker").textContent = data.stages[module.stage] + " · " + module.difficulty + " · " + module.track;
    document.getElementById("complete-module-title").textContent = module.id + " — " + module.title;
    document.getElementById("complete-module-description").textContent = module.description;
    document.getElementById("complete-module-lessons").textContent = module.topics.length + " topics";
    document.getElementById("complete-module-hours").textContent = LearningProgress.duration(module.hours);
    document.getElementById("complete-module-progress").textContent = progress.percent + "% complete";
    document.getElementById("complete-module-objectives").textContent = module.objectives;
    document.getElementById("complete-module-outcome").textContent = module.outcome;
    const start = document.getElementById("complete-module-start");
    start.href = "#" + progress.next.toLowerCase();
    start.textContent = (progress.completed ? "Continue Lesson" : "Start Lesson") + ": " + data.topics[progress.next].title;
    sync();
    return moduleView;
  }

  function showLesson(route) {
    clearViews();
    lessonView.hidden = false;
    activeRoute = route;
    navigationMode = "single";
    remember(route);
    mountLesson(route.topicId);
    const statuses = progressState.current().statuses;
    const module = data.modules[route.moduleId];
    const index = module.topics.indexOf(route.topicId);
    const progress = progressForModule(route.moduleId, statuses);
    const topic = data.topics[route.topicId];
    document.getElementById("complete-lesson-module-link").textContent = module.title;
    document.getElementById("complete-lesson-module-link").href = "#" + route.moduleId.toLowerCase();
    document.getElementById("complete-lesson-breadcrumb").textContent = topic.title;
    document.getElementById("complete-lesson-context").textContent = module.id + " · " + module.title;
    document.getElementById("complete-lesson-title").textContent = topic.id + " — " + topic.title;
    document.getElementById("complete-lesson-position").textContent = "Lesson " + (index + 1) + " of " + module.topics.length;
    document.getElementById("complete-lesson-progress").max = module.topics.length;
    document.getElementById("complete-lesson-progress").value = progress.completed;
    document.getElementById("complete-lesson-progress-label").textContent = progress.completed + " of " + module.topics.length + " lessons completed";
    document.getElementById("complete-lesson-back").href = "#" + route.moduleId.toLowerCase();
    const previous = document.getElementById("complete-lesson-previous");
    if (index > 0) {
      previous.hidden = false;
      previous.href = "#" + module.topics[index - 1].toLowerCase();
      previous.textContent = "Previous Lesson";
    } else previous.hidden = true;
    const next = document.getElementById("complete-lesson-next");
    if (index < module.topics.length - 1) {
      next.hidden = false;
      next.href = "#" + module.topics[index + 1].toLowerCase();
      next.textContent = "Next Lesson";
    } else {
      const moduleIndex = moduleOrder.indexOf(route.moduleId);
      const nextModule = moduleOrder[moduleIndex + 1];
      next.hidden = !nextModule;
      if (nextModule) {
        next.href = "#" + nextModule.toLowerCase();
        next.textContent = "Next Module";
      }
    }
    const status = statuses[route.topicId] || "Not Started";
    document.getElementById("complete-lesson-status").textContent = "Lesson progress: " + status;
    const mark = document.getElementById("complete-lesson-complete");
    const complete = status === "Completed";
    mark.setAttribute("aria-disabled", String(complete));
    mark.textContent = complete ? "Completed" : "Mark as Completed";
    sync();
    hideDrawer();
    return lessonView;
  }

  function sync() {
    const {statuses} = progressState.current();
    syncSidebar(statuses);
    syncOverview(statuses);
  }

  function show(hash, route = resolve(hash)) {
    if (!route) return null;
    if (route.kind === "overview") return showOverview();
    if (route.kind === "module") return showModule(route);
    return showLesson(route);
  }

  function applyFilters(visibleTopics) {
    const visibleModules = new Set(moduleOrder.filter(id => data.modules[id].topics.some(topicId => visibleTopics.has(topicId))));
    filtersState = {visibleModules, visibleTopics};
    for (const button of moduleButtons) {
      const moduleId = button.dataset.completeModuleLink;
      button.closest(".complete-nav-module").hidden = !visibleModules.has(moduleId);
    }
    for (const link of lessonLinks) link.hidden = !visibleTopics.has(link.dataset.completeLessonLink);
    sync();
  }

  function expandAll(open) {
    navigationMode = open ? "all" : "single";
    sync();
  }

  document.getElementById("complete-lesson-complete").addEventListener("click", () => {
    if (!activeRoute || activeRoute.kind !== "lesson") return;
    const current = progressState.current();
    if (current.statuses[activeRoute.topicId] === "Completed") return;
    progressState.apply({...current, statuses: {...current.statuses, [activeRoute.topicId]: "Completed"}});
  });
  window.addEventListener("beforeprint", () => {
    if (mounted) mounted.parent.append(mounted.node);
  });
  window.addEventListener("afterprint", () => {
    if (activeRoute?.kind === "lesson") mountLesson(activeRoute.topicId);
  });
  document.addEventListener("curriculum-progress", sync);
  for (const control of [openButton, closeButton]) if (control) control.hidden = false;
  sync();
  return {resolve, show, applyFilters, expandAll, hideDrawer};
})();
globalThis.completeCourse = completeCourse;
