// MediTriage frontend: talks to the Flask API in web_app.py

const LEVELS = ["Critical", "High", "Moderate", "Low"];

// Reference ranges used only to flag values on the tag
const NORMAL = {
  heart_rate: v => v >= 60 && v <= 100,
  temperature: v => v >= 36 && v <= 37.5,
  oxygen: v => v >= 95,
  systolic: v => v >= 90 && v <= 140,
  diastolic: v => v >= 60 && v <= 90,
};

const $ = sel => document.querySelector(sel);
const form = $("#intake");
const queueEl = $("#queue");
const callNextBtn = $("#call-next");

function esc(text) {
  const d = document.createElement("div");
  d.textContent = text;
  return d.innerHTML;
}

function label(key) {
  return key.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
}

/* ---------- Views ---------- */
function showView() {
  const name = (location.hash || "#desk").slice(1);
  const view = ["desk", "stats", "about"].includes(name) ? name : "desk";
  document.querySelectorAll(".view").forEach(v => (v.hidden = v.id !== `view-${view}`));
  document.querySelectorAll(".nav a").forEach(a =>
    a.dataset.view === view ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")
  );
}
window.addEventListener("hashchange", showView);

/* ---------- Rendering ---------- */
function vital(key, short, value, unit) {
  const flag = NORMAL[key] && !NORMAL[key](value) ? ' class="abnormal"' : "";
  return `<div><dt>${short}</dt><dd${flag}>${value}${unit}</dd></div>`;
}

function tagHTML(p, isNew) {
  const v = p.vital_signs;
  const symptoms = p.symptoms.length
    ? p.symptoms.map(s => `<li>${esc(label(s))}</li>`).join("")
    : `<li class="none">No symptoms reported</li>`;
  const bpFlag = !NORMAL.systolic(v.systolic) || !NORMAL.diastolic(v.diastolic) ? ' class="abnormal"' : "";

  return `
  <li class="tag p${p.priority}${isNew ? " is-new" : ""}" data-id="${p.id}">
    <div class="tag-band">
      <span class="tag-pos" aria-label="Position ${p.position}">${p.position}</span>
      <span class="tag-level">${LEVELS[p.priority]}</span>
    </div>
    <div class="tag-body">
      <div class="tag-top">
        <h3 class="tag-name">${esc(p.name)}</h3>
        <span class="tag-meta">ID ${p.id}${p.registered_at ? `, arrived ${p.registered_at}` : ""}</span>
      </div>
      <ul class="tag-symptoms">${symptoms}</ul>
      <dl class="tag-vitals">
        ${vital("heart_rate", "Heart rate", v.heart_rate, "")}
        ${vital("temperature", "Temp", v.temperature, "°")}
        ${vital("oxygen", "SpO₂", v.oxygen, "%")}
        <div><dt>BP</dt><dd${bpFlag}>${v.systolic}/${v.diastolic}</dd></div>
      </dl>
      <div class="confidence">
        <span>Model confidence</span>
        <div class="confidence-track"><div class="confidence-fill" style="width:${p.confidence}%"></div></div>
        <span>${p.confidence.toFixed(1)}%</span>
      </div>
    </div>
  </li>`;
}

function renderQueue(queue, newId) {
  queueEl.innerHTML = queue.map(p => tagHTML(p, p.id === newId)).join("");
  $("#queue-empty").hidden = queue.length > 0;
  callNextBtn.disabled = queue.length === 0;
  $("#queue-summary").textContent = queue.length
    ? `${queue.length} waiting. Next up: ${queue[0].name}.`
    : "No one is waiting.";
}

function renderStats(stats) {
  stats.by_priority.forEach(({ priority, count }) => {
    document.querySelector(`[data-count="${priority}"]`).textContent = count;
  });

  $("#stat-total").textContent = stats.total;
  $("#stat-treated").textContent = stats.treated;
  const urgent = stats.by_priority[0].count + stats.by_priority[1].count;
  $("#stat-urgent").textContent = stats.total ? `${Math.round((urgent / stats.total) * 100)}%` : "0%";

  const max = Math.max(1, ...stats.by_priority.map(b => b.count));
  $("#stat-bars").innerHTML = stats.by_priority.map(b => `
    <div class="bar-row p${b.priority}">
      <span class="bar-label">${LEVELS[b.priority]}</span>
      <div class="bar-track"><div class="bar-fill" style="width:${(b.count / max) * 100}%"></div></div>
      <span class="bar-n">${b.count}</span>
    </div>`).join("");
}

let lastQueueKey = "";

function queueKey(data) {
  return JSON.stringify(data.queue.map(p => p.id)) + "|" + data.stats.treated;
}

function render(data, newId) {
  lastQueueKey = queueKey(data);
  renderQueue(data.queue, newId);
  renderStats(data.stats);
}

function toast(message) {
  const t = $("#toast");
  t.textContent = message;
  t.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => (t.hidden = true), 3200);
}

/* ---------- Form ---------- */
function clearErrors() {
  form.querySelectorAll(".error").forEach(e => (e.textContent = ""));
  form.querySelectorAll("[aria-invalid]").forEach(i => i.removeAttribute("aria-invalid"));
}

function showErrors(errors) {
  for (const [key, msg] of Object.entries(errors)) {
    const slot = form.querySelector(`[data-error-for="${key}"]`);
    if (slot) slot.textContent = msg;
    const input = form.querySelector(`#${key}`);
    if (input) input.setAttribute("aria-invalid", "true");
  }
  // Focus the first wrong field as it appears on screen (the server sorts error keys)
  const first = form.querySelector('[aria-invalid="true"]');
  if (first) first.focus();
}

form.addEventListener("submit", async e => {
  e.preventDefault();
  clearErrors();

  const fd = new FormData(form);
  const payload = {
    name: fd.get("name"),
    symptoms: fd.getAll("symptoms"),
    vital_signs: {
      heart_rate: fd.get("heart_rate"),
      temperature: fd.get("temperature"),
      oxygen: fd.get("oxygen"),
      systolic: fd.get("systolic"),
      diastolic: fd.get("diastolic"),
    },
  };

  const btn = $("#submit-btn");
  btn.disabled = true;
  btn.textContent = "Assessing...";
  try {
    const res = await fetch("/api/patients", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      const errors = data.errors || {};
      showErrors(errors);
      const fieldKeys = Object.keys(errors).filter(k => form.querySelector(`[data-error-for="${k}"]`));
      if (!fieldKeys.length) toast(errors.form || data.error || "The patient could not be registered. Try again.");
      return;
    }
    const p = data.patient;
    const result = $("#result");
    result.className = `result p${p.priority}`;
    result.innerHTML = `
      <div class="result-level">${LEVELS[p.priority]}</div>
      <p><strong>${esc(p.name)}</strong> was added at position ${p.position} of ${data.queue.length}.
      Model confidence ${p.confidence.toFixed(1)}%.</p>`;
    result.hidden = false;

    render(data, p.id);
    form.reset();
    result.hidden = false; // keep the result visible after reset
    $("#name").focus();
  } catch {
    toast("Could not reach the MediTriage server. Check that web_app.py is running.");
  } finally {
    btn.disabled = false;
    btn.textContent = "Assess and add to queue";
  }
});

form.addEventListener("reset", () => {
  clearErrors();
  $("#result").hidden = true;
});

/* ---------- Call next patient ---------- */
callNextBtn.addEventListener("click", async () => {
  callNextBtn.disabled = true;
  try {
    const res = await fetch("/api/queue/next", { method: "POST" });
    const data = await res.json();
    if (!res.ok) {
      toast(data.error);
      return;
    }
    render(data);
    toast(`${data.patient.name} (${LEVELS[data.patient.priority]}) called in to be seen.`);
  } catch {
    toast("Could not reach the MediTriage server. Check that web_app.py is running.");
    callNextBtn.disabled = false;
  }
});

/* ---------- Start ---------- */
function loadQueue(showError) {
  return fetch("/api/queue")
    .then(r => r.json())
    .then(data => {
      // Only redraw when something changed (another tab or computer)
      if (queueKey(data) !== lastQueueKey) render(data);
    })
    .catch(() => {
      if (showError) toast("Could not reach the MediTriage server. Check that web_app.py is running.");
    });
}

showView();
loadQueue(true);
// Keep the queue in sync when several people use MediTriage at once
setInterval(() => {
  if (document.visibilityState === "visible") loadQueue(false);
}, 5000);
