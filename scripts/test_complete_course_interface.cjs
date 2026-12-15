const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {resolve} = require("node:path");
const {test} = require("node:test");

const html = readFileSync(resolve(__dirname, "..", "docs/master-curriculum.html"), "utf8");

test("complete course overview renders one compact card per module with start actions", () => {
  assert.match(html, /id="complete-overview"/);
  assert.match(html, /id="complete-overview-percent"/);
  assert.match(html, /id="complete-continue"/);
  const cards = [...html.matchAll(/class="complete-module-card"[\s\S]*?<a class="mode-action" href="#(m\d{2})">Start Module<\/a>/g)];
  assert.equal(cards.length, 18);
  assert.deepEqual(cards.slice(0, 3).map(match => match[1]), ["m01", "m02", "m03"]);
});

test("complete course uses single Academy sidebar (no separate module sidebar)", () => {
  /* Module sidebar removed — the main Academy sidebar is always visible */
  assert.match(html, /id="academy-sidebar-main"/);
  assert.doesNotMatch(html, /id="complete-sidebar"/);
  /* Tab switcher no longer hides the main sidebar when entering Complete Course */
  assert.doesNotMatch(html, /mainSidebar\.hidden = detailMode/);
  assert.doesNotMatch(html, /courseSidebar\.hidden/);
  /* 18 module cards and 54 lesson templates still exist in the content area */
  assert.equal((html.match(/data-complete-card="M\d{2}"/g) || []).length, 18);
  assert.equal((html.match(/class="module" id="m\d{2}"/g) || []).length, 18);
  assert.equal((html.match(/class="topic" id="m\d{2}-t\d{2}"/g) || []).length, 54);
});

test("complete course provides dedicated module and lesson views plus hidden templates", () => {
  assert.match(html, /id="complete-module-view"/);
  assert.match(html, /id="complete-module-start"/);
  assert.match(html, /Back to Course Overview/);
  assert.match(html, /id="complete-lesson-view"/);
  assert.match(html, /id="complete-lesson-back"/);
  assert.match(html, /id="complete-lesson-previous"/);
  assert.match(html, /id="complete-lesson-next"/);
  assert.match(html, /id="complete-lesson-complete"/);
  assert.match(html, /id="complete-course-templates"/);
  assert.equal((html.match(/class="module" id="m\d{2}"/g) || []).length, 18);
  assert.equal((html.match(/class="topic" id="m\d{2}-t\d{2}"/g) || []).length, 54);
});
