// VisionForge frontend: plain JavaScript. Talks only to our own FastAPI backend (no API keys here).
const $ = s => document.querySelector(s);
const esc = t => String(t ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const STYLES = [["🎬", "Cinematic"], ["📷", "Photoreal"], ["🌸", "Anime"], ["🎨", "Watercolor"], ["🌃", "Cyberpunk"], ["🕯️", "Noir"]];
const MOODS = [["⚡", "Epic"], ["🌿", "Serene"], ["🌫️", "Mysterious"], ["☀️", "Joyful"], ["🔥", "Tense"], ["🌧️", "Melancholic"]];
const EXAMPLES = ["A samurai walks through falling cherry blossoms at dawn", "A robot gardener tends glowing flowers on Mars", "A fox crosses a frozen lake under the northern lights"];
const STEPS = [["scene", "Scene understanding"], ["plan", "Creative planning"], ["story", "Story"], ["image", "Image"], ["video", "Video"], ["validate", "Consistency check"]];
let style = "Cinematic", mood = "Epic", mode = "text", pid = null, timer = null, project = null, showJson = false;

function chips(el, items, get, set) {
  el.innerHTML = items.map(([i, n]) => `<button class="${get() === n ? "on" : ""}">${n}</button>`).join("");
  el.querySelectorAll("button").forEach((b, k) => b.onclick = () => { set(items[k][1]); chips(el, items, get, set); });
}
chips($("#styles"), STYLES, () => style, v => style = v);
chips($("#moods"), MOODS, () => mood, v => mood = v);
$("#examples").innerHTML = EXAMPLES.map((e, i) => `<button data-i="${i}">Idea ${i + 1}</button>`).join("");
$("#examples").onclick = e => { if (e.target.dataset.i) { $("#prompt").value = EXAMPLES[e.target.dataset.i]; count(); } };
const count = () => $("#count").textContent = $("#prompt").value.length + "/5000";
$("#prompt").oninput = count; count();
$("#threshold").oninput = e => $("#thVal").textContent = e.target.value + "%";

function setMode(m) {
  mode = m; $("#tText").classList.toggle("on", m === "text"); $("#tSketch").classList.toggle("on", m === "sketch");
  $("#textBox").hidden = m !== "text"; $("#sketchBox").hidden = m !== "sketch";
}
$("#tText").onclick = () => setMode("text"); $("#tSketch").onclick = () => setMode("sketch");
$("#sketch").onchange = e => {
  const f = e.target.files[0]; if (!f) return;
  $("#sketchPrev").src = URL.createObjectURL(f); $("#sketchPrev").hidden = false; $("#dropText").textContent = f.name;
};

function showError(msg) { $("#err").hidden = !msg; $("#err").textContent = msg || ""; }

async function api(url, opts) {   // one place that handles HTTP errors
  const r = await fetch(url, opts);
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.detail || "Request failed (" + r.status + ")");
  return j;
}

$("#goBtn").onclick = async () => {
  showError("");
  const fd = new FormData();
  fd.append("prompt", mode === "text" ? $("#prompt").value : "");
  fd.append("style", style); fd.append("mood", mood); fd.append("threshold", $("#threshold").value / 100);
  if (mode === "sketch") { const f = $("#sketch").files[0]; if (!f) return showError("Choose a sketch image first."); fd.append("sketch", f); }
  try { pid = (await api("/api/projects", { method: "POST", body: fd })).id; startPolling(); }
  catch (e) { showError(e.message); }
};
document.querySelectorAll("[data-re]").forEach(b => b.onclick = async () => {
  if (!pid) return showError("Generate a vision first.");
  try { await api(`/api/projects/${pid}/regenerate/${b.dataset.re}`, { method: "POST" }); startPolling(); }
  catch (e) { showError(e.message); }
});

function startPolling() { clearInterval(timer); poll(); timer = setInterval(poll, 2500); }
async function poll() {
  try {
    project = await api("/api/projects/" + pid); render(project);
    if (project.status === "done" || project.status === "error") { clearInterval(timer); }
  } catch (e) { clearInterval(timer); showError(e.message); }
}

function render(p) {
  const running = p.status === "running" || p.status === "queued";
  $("#goBtn").disabled = running; $("#sysStatus").textContent = running ? "Working: " + p.stage : p.status === "error" ? "Needs attention" : "Ready";
  $("#bar").style.width = p.progress + "%";
  showError(p.status === "error" ? p.error : "");
  const idx = STEPS.findIndex(s => s[0] === p.stage);
  const stepsEl = $("#steps");   // build once, then only toggle classes so the connector animations can play
  if (stepsEl.children.length !== STEPS.length) stepsEl.innerHTML = STEPS.map(s => `<div class="step"><i></i>${s[1]}</div>`).join("");
  [...stepsEl.children].forEach((el, i) => {
    const cls = p.status === "done" || i < idx ? "done" : i === idx && running ? "now" : "";
    el.className = "step " + cls;
    el.firstChild.textContent = cls === "done" ? "✓" : String(i + 1).padStart(2, "0");
  });
  const loading = (el, text) => { el.className = "frame load"; el.innerHTML = `<p>${text}</p>`; };
  if (p.image_url) { $("#imgFrame").className = "frame"; $("#imgFrame").innerHTML = `<img src="${p.image_url}">`; $("#dlImg").href = p.image_url; }
  else if (running) loading($("#imgFrame"), "Painting your scene...");
  if (p.video_url) { $("#vidFrame").className = "frame"; $("#vidFrame").innerHTML = `<video src="${p.video_url}" controls loop playsinline></video>`; $("#dlVid").href = p.video_url; }
  else if (p.video_error) { $("#vidFrame").className = "frame"; $("#vidFrame").innerHTML = `<p>${esc(p.video_error)}</p>`; }
  else if (running) loading($("#vidFrame"), "Rendering video with sound...");
  if (p.story) { $("#story").className = "story"; $("#story").textContent = p.story; }
  if (p.plan) renderPlan(p.plan);
  if (p.report) renderReport(p.report);
}

function renderPlan(pl) {
  if (showJson) { $("#plan").innerHTML = `<pre>${esc(JSON.stringify(pl, null, 2))}</pre>`; return; }
  const chars = (pl.characters || []).map(c => `${esc(c.name)}: ${esc(c.description)}`).join("<br>");
  const box = (t, v) => `<div><b>${t}</b>${v}</div>`;
  $("#plan").className = "";
  $("#plan").innerHTML = `<p class="planTitle">${esc(pl.title)}</p><div class="planGrid">` +
    box("Characters", chars) + box("Environment", esc(pl.environment)) + box("Actions", (pl.actions || []).map(esc).join("<br>")) +
    box("Narrative", esc(pl.narrative)) + box("Camera", esc(pl.camera_direction)) + box("Style and mood", esc(pl.visual_style) + " / " + esc(pl.mood)) +
    box("Image prompt", esc(pl.image_prompt)) + box("Video prompt", esc(pl.video_prompt)) + `</div>`;
}
$("#jsonBtn").onclick = () => { showJson = !showJson; if (project?.plan) renderPlan(project.plan); };

function meter(score, label, sub, th) {
  const pct = Math.round(score * 100), low = score < th;
  return `<div class="meter ${low ? "low" : ""}"><div class="nm">${label}${sub}</div><div class="track"><div class="fill" style="width:${pct}%"></div><div class="tick" style="left:${Math.round(th * 100)}%" title="Threshold"></div></div><b>${pct}%</b></div>`;
}
function renderReport(r) {
  const names = { story_image: "Story ↔ Image", image_video: "Image ↔ Video", story_video: "Story ↔ Video" };
  const pairs = Object.entries(r.pairs);
  let h = `<div class="score"><big>${Math.round(r.overall * 100)}%</big><span>overall agreement</span><span class="badge ${r.passed ? "ok" : "bad"}">${r.passed ? "Consistent" : "Below " + Math.round(r.threshold * 100) + "% threshold"}</span></div>`;
  h += pairs.map(([k, v]) => meter(v.score, names[k], v.clip != null ? `<small>CLIP ${v.clip}</small>` : "", r.threshold)).join("");
  const mm = pairs.flatMap(([k, v]) => v.mismatches.map(m => `<div class="mm"><b>${names[k]}</b><br>${esc(m.attribute)}. Expected "${esc(m.expected)}", found "${esc(m.found)}"</div>`));
  h += mm.length ? '<h4 class="sub">Detected mismatches</h4>' + mm.join("") : `<p class="muted" style="margin-top:12px">No mismatches detected.</p>`;
  if (r.flagged.length) h += '<h4 class="sub">Regenerate only what is inconsistent</h4>' + r.flagged.map(m => `<button class="ghost warn" data-re="${m}">↻ Regenerate ${m} (${Math.round(r.modalities[m] * 100)}%)</button>`).join("");
  $("#report").className = ""; $("#report").innerHTML = h;
  $("#report").querySelectorAll("[data-re]").forEach(b => b.onclick = () => document.querySelector(`.head [data-re="${b.dataset.re}"]`).click());
}

const blobDl = (name, text) => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text])); a.download = name; a.click(); };
$("#dlStory").onclick = () => project?.story && blobDl("story.txt", project.story);
$("#dlPlan").onclick = () => project?.plan && blobDl("creative_plan.json", JSON.stringify(project.plan, null, 2));

// Hero demo: cycles through the three media (decorative only)
const DEMO = { story: ["STORY", "A lone explorer finds <em>the island</em> above the mist.", "Characters, setting, light and camera are decided once, then reused everywhere.", 62],
  image: ["IMAGE", "Golden light on <em>a forgotten world</em>.", "The image prompt is written from the same plan, so the cast and palette match.", 78],
  video: ["VIDEO", "She takes <em>her first step</em>.", "The film follows the plan's camera direction and mood, with sound.", 90] };
let demoI = 0, demoT;
function demo(k) {
  const d = DEMO[k]; $("#demoKick").textContent = d[0]; $("#demoH").innerHTML = d[1]; $("#demoP").textContent = d[2]; $(".demo-bar i").style.width = d[3] + "%";
  document.querySelectorAll("#seg button").forEach(b => b.classList.toggle("on", b.dataset.k === k));
}
document.querySelectorAll("#seg button").forEach(b => b.onclick = () => { clearInterval(demoT); demo(b.dataset.k); });
demoT = setInterval(() => { demoI = (demoI + 1) % 3; demo(Object.keys(DEMO)[demoI]); }, 3500);

// Show the empty production steps before the first run
$("#steps").innerHTML = STEPS.map((s, i) => `<div class="step"><i>${String(i + 1).padStart(2, "0")}</i>${s[1]}</div>`).join("");