/**
 * Illi v3 — Real-time Frontend
 * Created by Muhammad Farhan
 */
const API = "";

const _illiNativeFetch = window.fetch.bind(window);
window.fetch = async (url, options = {}) => {
  let response = await _illiNativeFetch(url, options);
  if (response.status === 401 && String(url).startsWith(API + "/api/")) {
    const token = window.prompt("Enter the ILLI AI remote access token:");
    if (token) {
      const login = await _illiNativeFetch(API + "/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token }),
      });
      if (login.ok) {
        response = await _illiNativeFetch(url, options);
      }
    }
  }
  return response;
};

document.addEventListener("DOMContentLoaded", () => {
  initNav(); initTime(); initMenu(); initAllUI();
  initSphere3D();
  loadAll();
  setInterval(refreshSystem, 3000);
  setInterval(loadTasks, 10000);
});

function initNav() {
  document.querySelectorAll(".nav-link, .text-btn[data-page]").forEach(el => {
    el.addEventListener("click", e => {
      e.preventDefault();
      const page = el.dataset.page; if (!page) return;
      document.querySelectorAll(".nav-link").forEach(l => l.classList.remove("active"));
      document.querySelector(`.nav-link[data-page="${page}"]`)?.classList.add("active");
      document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
      document.getElementById("page-" + page)?.classList.add("active");
      document.getElementById("sidebar")?.classList.remove("open");
      const loaders = { tasks: loadTasks, habits: loadHabits, goals: loadGoals, system: loadSystemDetail, health: loadHealth, memory: loadMemory, notes: loadNotes, islamic: loadSalah, briefing: loadBriefing, vision: loadVisionStatus, founder: loadFounder, media: ()=>{}, knowledge: loadKnowledgePage, chat: loadChatHistory, apps: loadRunningApps, research: ()=>{} };
      loaders[page]?.();
    });
  });
}

function initTime() {
  const el = document.getElementById("datetime");
  const tick = () => { el.textContent = new Date().toLocaleString("en-US", { weekday: "long", year: "numeric", month: "long", day: "numeric", hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: true }); };
  tick(); setInterval(tick, 1000);
}

function initMenu() {
  document.getElementById("menuToggle")?.addEventListener("click", () => document.getElementById("sidebar")?.classList.toggle("open"));
  document.getElementById("refreshBtn")?.addEventListener("click", loadAll);
}

async function loadAll() {
  try {
    const r = await fetch(API + "/api/stats");
    const d = await r.json();
    document.getElementById("greeting").textContent = d.greeting || "Assalam o Alaikum";
    set("stat-completed", d.tasks_completed ?? 0);
    set("stat-streak", d.streak ?? 0);
    set("stat-water", d.water ?? 0);
    if (d.salah?.next) set("stat-salah", d.salah.next.next);
    updateSystemUI(d.system);
    updateSalahUI(d.salah);
    if (d.reminder) setText("daily-reminder", d.reminder);
    if (d.city) setText("salah-city", d.city);
    loadTasks();
  } catch (e) { console.warn(e); }
}

function set(id, v) { const el = document.getElementById(id); if (el) el.textContent = v; }
function setText(id, v) { const el = document.getElementById(id); if (el) el.textContent = v; }

async function refreshSystem() {
  try { const r = await fetch(API + "/api/system"); updateSystemUI(await r.json()); } catch (_) {}
}

function updateSystemUI(s) {
  if (!s) return;
  set("cpu-val", (s.cpu ?? 0) + "%"); bar("cpu-bar", s.cpu);
  set("ram-val", (s.ram?.percent ?? 0) + "%"); bar("ram-bar", s.ram?.percent);
  set("disk-val", (s.disk?.percent ?? 0) + "%"); bar("disk-bar", s.disk?.percent);
  if (s.battery?.percent != null) { set("bat-val", s.battery.percent + "%"); bar("bat-bar", s.battery.percent); }
  else { set("bat-val", "N/A"); bar("bat-bar", 0); }
}
function bar(id, pct) { const el = document.getElementById(id); if (el) el.style.width = Math.min(100, pct || 0) + "%"; }

async function loadSalah() {
  try {
    const r = await fetch(API + "/api/salah");
    const d = await r.json();
    updateSalahUI(d);
    const is = document.getElementById("islamic-salah");
    if (is) is.innerHTML = renderSalah(d.times, d.next);
    if (d.next) setText("islamic-next", d.next.minutes_left != null ? `Next: ${d.next.next} at ${d.next.time} (${d.next.minutes_left} min)` : `Next: ${d.next.next} at ${d.next.time}`);
    if (d.reminder) setText("islamic-reminder", d.reminder);
  } catch (_) {}
}

function updateSalahUI(s) {
  if (!s) return;
  const times = s.times || s;
  const next = s.next;
  const row = document.getElementById("salah-times");
  if (row) row.innerHTML = renderSalah(times, next);
  if (next) {
    const t = document.getElementById("next-salah-text");
    if (t) t.innerHTML = next.minutes_left != null ? `Next: <strong>${next.next}</strong> at ${next.time} — ${next.minutes_left} min` : `Next: <strong>${next.next}</strong> at ${next.time}`;
  }
  if (s.reminder) setText("daily-reminder", s.reminder);
}

function renderSalah(times, next) {
  return ["Fajr","Dhuhr","Asr","Maghrib","Isha"].map(n =>
    `<div class="salah${next && next.next === n ? " active" : ""}"><span class="s-name">${n}</span><span class="s-time">${times[n]||"--:--"}</span></div>`
  ).join("");
}

/* ── Tasks ── */
async function loadTasks() {
  try {
    const tasks = await (await fetch(API + "/api/tasks")).json();
    const pending = tasks.filter(t => !t.completed);
    set("task-badge", pending.length);
    const home = document.getElementById("home-tasks");
    if (home) {
      home.innerHTML = pending.length ? pending.slice(0,4).map(t => taskHTML(t,false)).join("") : "<div class='loading'>No pending tasks. MashaAllah!</div>";
      bindChecks(home);
    }
    const list = document.getElementById("tasks-list");
    if (list) {
      list.innerHTML = tasks.length ? tasks.map(t => taskHTML(t,true)).join("") : "<div class='loading'>No tasks yet.</div>";
      bindChecks(list);
      list.querySelectorAll(".task-del").forEach(btn => btn.addEventListener("click", async () => {
        await fetch(API + `/api/tasks/${btn.dataset.id}`, { method: "DELETE" }); loadTasks(); loadAll();
      }));
    }
  } catch (_) {}
}

function taskHTML(t, showDel) {
  return `<div class="task${t.completed?" done":""}">
    <input type="checkbox" data-id="${t.id}" ${t.completed?"checked":""}>
    <label>${esc(t.title)}</label>
    <span class="tag ${t.priority||"medium"}">${t.priority||"medium"}</span>
    ${showDel?`<button class="task-del" data-id="${t.id}"><i class="fas fa-trash"></i></button>`:""}
  </div>`;
}
function bindChecks(c) {
  c.querySelectorAll('input[type=checkbox]').forEach(cb => cb.addEventListener("change", async () => {
    if (cb.checked) { await fetch(API + `/api/tasks/${cb.dataset.id}/complete`, { method: "POST" }); loadTasks(); loadAll(); }
  }));
}
function esc(s) { const d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

/* ── Habits ── */
async function loadHabits() {
  try {
    const habits = await (await fetch(API + "/api/habits")).json();
    const el = document.getElementById("habits-list");
    if (!el) return;
    el.innerHTML = habits.length ? habits.map(h => `
      <div class="habit-item">
        <span style="flex:1">${esc(h.name)}</span>
        <span class="habit-streak">${h.streak||0} day streak</span>
        <button class="btn-sm" data-hid="${h.id}">Done Today</button>
      </div>`).join("") : "<div class='loading'>No habits yet.</div>";
    el.querySelectorAll("[data-hid]").forEach(btn => btn.addEventListener("click", async () => {
      await fetch(API + `/api/habits/${btn.dataset.hid}/done`, { method: "POST" });
      loadHabits(); loadAll();
    }));
  } catch (_) {}
}

/* ── Goals ── */
async function loadGoals() {
  try {
    const goals = await (await fetch(API + "/api/goals")).json();
    const el = document.getElementById("goals-list");
    if (!el) return;
    el.innerHTML = goals.length ? goals.map(g => `
      <div class="goal-item"><span style="flex:1">${esc(g.title)}</span>
      <span style="color:var(--text2);font-size:12px">${g.progress||0}%</span></div>`).join("") : "<div class='loading'>No goals yet. Add one!</div>";
  } catch (_) {}
}

/* ── System ── */
async function loadSystemDetail() {
  try {
    const s = await (await fetch(API + "/api/system")).json();
    const el = document.getElementById("sys-detail");
    if (el) el.innerHTML = `
      <div class="row"><span class="label">CPU</span><span class="val">${s.cpu}%</span></div>
      <div class="row"><span class="label">RAM</span><span class="val">${s.ram?.percent}% (${s.ram?.used_gb}/${s.ram?.total_gb} GB)</span></div>
      <div class="row"><span class="label">Disk</span><span class="val">${s.disk?.percent}% (${s.disk?.used_gb}/${s.disk?.total_gb} GB)</span></div>
      <div class="row"><span class="label">Battery</span><span class="val">${s.battery?.percent!=null?s.battery.percent+"%":"N/A"}</span></div>
      <div class="row"><span class="label">Platform</span><span class="val">${s.platform||"—"}</span></div>
      <div class="row"><span class="label">Monitor</span><span class="val">${s.available?"Active":"psutil missing"}</span></div>`;
    const procs = await (await fetch(API + "/api/system/processes")).json();
    const pl = document.getElementById("proc-list");
    if (pl) pl.innerHTML = procs.length ? procs.map(p =>
      `<div class="proc-row"><span>${esc(p.name||"?")}</span><span>${(p.cpu_percent||0).toFixed(1)}% CPU</span></div>`
    ).join("") : "<div class='loading'>No process data</div>";
  } catch (_) {}
}

/* ── Vision ── */
async function loadVisionStatus() {
  try {
    const s = await (await fetch(API + "/api/vision/status")).json();
    const el = document.getElementById("vision-result");
    if (el) {
      const detections = (s.state?.detections || []).slice(0, 8).map(d =>
        `<li>${esc(d.class)} (${Math.round((d.confidence || 0) * 100)}%)</li>`
      ).join("");
      el.innerHTML = `
        <p style="color:var(--text2)">OpenCV installed: <strong>${s.opencv_installed ? "Yes" : "No — pip install opencv-python"}</strong></p>
        <p style="color:var(--text2)">Vision model: <strong>${esc(s.model || "OpenCV Haar")}</strong></p>
        ${detections ? `<ul class="founder-detail-list">${detections}</ul>` : "<p style=\"color:var(--text2)\">No model detections in the latest frame.</p>"}
      `;
    }
  } catch (_) {}
}

/* ── Health ── */
async function loadHealth() {
  try {
    const h = await (await fetch(API + "/api/health")).json();
    const el = document.getElementById("health-cards");
    if (el) el.innerHTML = `
      <div class="health-card"><i class="fas fa-tint"></i><div class="h-val">${h.water_glasses||0}</div><div class="h-label">Water</div><button class="btn-sm" id="h-water">+1</button></div>
      <div class="health-card"><i class="fas fa-dumbbell"></i><div class="h-val">${h.workout?"Yes":"No"}</div><div class="h-label">Workout</div><button class="btn-sm" id="h-workout">Log</button></div>
      <div class="health-card"><i class="fas fa-fire"></i><div class="h-val">${h.calories||0}</div><div class="h-label">Calories</div></div>
      <div class="health-card"><i class="fas fa-bed"></i><div class="h-val">${h.sleep_hours||0}</div><div class="h-label">Sleep hrs</div></div>`;
    document.getElementById("h-water")?.addEventListener("click", async () => { await fetch(API+"/api/health/water",{method:"POST"}); loadHealth(); loadAll(); });
    document.getElementById("h-workout")?.addEventListener("click", async () => { await fetch(API+"/api/health",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({workout:true})}); loadHealth(); });
  } catch (_) {}
}

/* ── Memory ── */
async function loadMemory() {
  try {
    const m = await (await fetch(API + "/api/memory")).json();
    document.getElementById("mem-name").value = m.user_name || "";
    document.getElementById("mem-city").value = m.city || "";
    document.getElementById("mem-occupation").value = m.occupation || "";
    document.getElementById("mem-notes").value = Array.isArray(m.notes) ? m.notes.join("\n") : (m.notes || "");
  } catch (_) {}
}

/* ── Notes ── */
async function loadNotes() {
  try {
    const notes = await (await fetch(API + "/api/notes")).json();
    const el = document.getElementById("notes-list");
    if (el) el.innerHTML = notes.length ? notes.map(n =>
      `<div class="note-item"><span style="flex:1">${esc(n.text)}</span><span style="font-size:11px;color:var(--text3)">${(n.created_at||"").slice(0,16)}</span></div>`
    ).join("") : "<div class='loading'>No notes yet.</div>";
  } catch (_) {}
}

/* ── Briefing ── */
async function loadBriefing() {
  try {
    const b = await (await fetch(API + "/api/briefing")).json();
    const el = document.getElementById("briefing-content");
    if (!el) return;
    el.innerHTML = `
      <h3 style="margin-bottom:8px">${b.greeting}</h3>
      <p style="color:var(--text2);margin-bottom:16px">${b.date}</p>
      <p><strong>Next Salah:</strong> ${b.salah_next?.next} at ${b.salah_next?.time}</p>
      <p style="margin-top:12px"><strong>Pending Tasks:</strong></p>
      <ul style="margin:8px 0 16px 18px;color:var(--text2)">${(b.pending_tasks||[]).map(t=>`<li>${esc(t.title)}</li>`).join("")||"<li>None</li>"}</ul>
      <div class="reminder-box">${b.reminder||""}</div>
      <p style="margin-top:14px;color:var(--text2)">Water today: ${b.water||0} glasses</p>`;
  } catch (_) {}
}

/* ── UI Handlers ── */
function initAllUI() {
  // Tasks
  const tf = document.getElementById("addTaskForm");
  document.getElementById("addTaskBtn")?.addEventListener("click", () => tf.style.display = tf.style.display==="none"?"flex":"none");
  document.getElementById("cancelTaskBtn")?.addEventListener("click", () => tf.style.display="none");
  document.getElementById("saveTaskBtn")?.addEventListener("click", async () => {
    const title = document.getElementById("newTaskTitle").value.trim();
    if (!title) return;
    await fetch(API+"/api/tasks",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({title,priority:document.getElementById("newTaskPriority").value})});
    document.getElementById("newTaskTitle").value=""; tf.style.display="none"; loadTasks(); loadAll();
  });

  // Habits
  const hf = document.getElementById("addHabitForm");
  document.getElementById("addHabitBtn")?.addEventListener("click", () => hf.style.display = hf.style.display==="none"?"flex":"none");
  document.getElementById("cancelHabitBtn")?.addEventListener("click", () => hf.style.display="none");
  document.getElementById("saveHabitBtn")?.addEventListener("click", async () => {
    const name = document.getElementById("newHabitName").value.trim();
    if (!name) return;
    await fetch(API+"/api/habits",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({name})});
    document.getElementById("newHabitName").value=""; hf.style.display="none"; loadHabits();
  });

  // Goals
  const gf = document.getElementById("addGoalForm");
  document.getElementById("addGoalBtn")?.addEventListener("click", () => gf.style.display = gf.style.display==="none"?"flex":"none");
  document.getElementById("cancelGoalBtn")?.addEventListener("click", () => gf.style.display="none");
  document.getElementById("saveGoalBtn")?.addEventListener("click", async () => {
    const title = document.getElementById("newGoalTitle").value.trim();
    if (!title) return;
    await fetch(API+"/api/goals",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({title})});
    document.getElementById("newGoalTitle").value=""; gf.style.display="none"; loadGoals();
  });

  // Pomodoro
  let secs = 25*60, timer = null;
  const disp = document.getElementById("pomo-display");
  const render = () => { if(disp) disp.textContent = `${String(Math.floor(secs/60)).padStart(2,"0")}:${String(secs%60).padStart(2,"0")}`; };
  document.getElementById("pomo-start")?.addEventListener("click", function() {
    if (timer) { clearInterval(timer); timer=null; this.textContent="Start"; return; }
    this.textContent="Pause";
    timer = setInterval(() => { if(secs<=0){clearInterval(timer);timer=null;this.textContent="Start";alert("Focus complete! Alhamdulillah.");return;} secs--; render(); },1000);
  });
  document.getElementById("pomo-reset")?.addEventListener("click", () => { clearInterval(timer); timer=null; secs=25*60; document.getElementById("pomo-start").textContent="Start"; render(); });
  render();

  // Media
  document.querySelectorAll("[data-media]").forEach(btn => btn.addEventListener("click", async () => {
    const r = await fetch(API+`/api/media/${btn.dataset.media}`,{method:"POST"});
    const d = await r.json();
    setText("media-feedback", d.ok ? `Done: ${btn.dataset.media}` : (d.msg||d.error||"Failed"));
  }));

  // Vision
  document.getElementById("visionSnapBtn")?.addEventListener("click", async () => {
    const el = document.getElementById("vision-result");
    el.innerHTML = "<div class='loading'>Detecting...</div>";
    const r = await fetch(API+"/api/vision/snapshot",{method:"POST"});
    const d = await r.json();
    if (d.available) el.innerHTML = `<p style="color:var(--accent)">Faces detected: <strong>${d.faces_detected}</strong></p><p style="color:var(--text2);font-size:12px">${d.timestamp}</p>`;
    else el.innerHTML = `<p style="color:var(--red)">${d.error||"Vision unavailable"}</p>`;
  });

  // Health save
  document.getElementById("saveHealthBtn")?.addEventListener("click", async () => {
    const body = {};
    const c = document.getElementById("log-cal").value; if(c) body.calories = +c;
    const p = document.getElementById("log-protein").value; if(p) body.protein = +p;
    const s = document.getElementById("log-sleep").value; if(s) body.sleep_hours = +s;
    await fetch(API+"/api/health",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
    loadHealth();
  });

  // Memory
  document.getElementById("save-memory")?.addEventListener("click", async () => {
    const notes = document.getElementById("mem-notes").value.trim().split("\n").filter(Boolean);
    await fetch(API+"/api/memory",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({
      user_name: document.getElementById("mem-name").value.trim(),
      city: document.getElementById("mem-city").value.trim(),
      occupation: document.getElementById("mem-occupation").value.trim(),
      notes
    })});
    setText("mem-feedback", "Memory saved. JazakAllah!");
  });

  // Notes
  document.getElementById("saveNoteBtn")?.addEventListener("click", async () => {
    const text = document.getElementById("note-text").value.trim();
    if (!text) return;
    await fetch(API+"/api/notes",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text})});
    document.getElementById("note-text").value=""; loadNotes();
  });

  // Settings
  document.getElementById("saveSettingsBtn")?.addEventListener("click", async () => {
    await fetch(API+"/api/settings",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({
      city: document.getElementById("set-city").value.trim() || "Lahore",
      country: "Pakistan",
      water_goal: +document.getElementById("set-water").value || 8
    })});
    setText("set-feedback", "Settings saved.");
  });

  // Quick actions
  document.querySelectorAll(".action[data-action]").forEach(btn => btn.addEventListener("click", async () => {
    const a = btn.dataset.action;
    if (a === "water") { await fetch(API+"/api/health/water",{method:"POST"}); loadAll(); feedback("Water +1"); }
    else if (a === "workout") { await fetch(API+"/api/health",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({workout:true})}); feedback("Workout logged"); }
    else if (a === "focus") { document.querySelector('.nav-link[data-page="study"]')?.click(); }
    else if (a === "play_pause") { await fetch(API+"/api/media/play_pause",{method:"POST"}); feedback("Media toggle sent"); }
  }));
}

function feedback(msg) {
  const el = document.getElementById("action-feedback");
  if (el) { el.textContent = msg; setTimeout(() => el.textContent="", 2500); }
}

/* ── Founder Profile ── */
async function loadFounder() {
  try {
    const f = await (await fetch(API + "/api/founder")).json();
    const el = document.getElementById("founder-content");
    if (!el) return;
    const roles = (f.roles || []).map(r => `<li>${esc(r)}</li>`).join("");
    const tags = (f.focus || []).map(t => `<span>${esc(t)}</span>`).join("");
    const projects = (f.projects || []).map(p => `<li>${esc(p)}</li>`).join("");
    const experience = (f.experience || []).map(e =>
      `<div class="founder-entry"><strong>${esc(e.role)}</strong> - ${esc(e.organization)}<br><small>${esc(e.period)}</small><p>${esc(e.details || "")}</p></div>`
    ).join("");
    const education = (f.education || []).map(e =>
      `<div class="founder-entry"><strong>${esc(e.qualification)}</strong> - ${esc(e.institution)}<br><small>${esc(e.period)}</small>${e.details ? `<p>${esc(e.details)}</p>` : ""}</div>`
    ).join("");
    const certifications = (f.certifications || []).map(c => `<li>${esc(c)}</li>`).join("");
    el.innerHTML = `
      <div class="founder-card">
        <div class="founder-avatar">MF</div>
        <div class="founder-name">${esc(f.name || "Muhammad Farhan")}</div>
        <div class="founder-title">${esc(f.title || "")}</div>
        ${f.location ? `<div style="color:var(--text2);font-size:13px;margin-bottom:12px"><i class="fas fa-map-marker-alt"></i> ${esc(f.location)}</div>` : ""}
        <ul class="founder-roles">${roles}</ul>
        ${f.summary ? `<div class="founder-summary">${esc(f.summary)}</div>` : ""}
        <div class="founder-links">
          ${f.linkedin ? `<a href="${f.linkedin}" target="_blank" rel="noopener"><i class="fab fa-linkedin"></i> LinkedIn</a>` : ""}
          ${f.github ? `<a href="${f.github}" target="_blank" rel="noopener"><i class="fab fa-github"></i> GitHub</a>` : ""}
          ${f.website ? `<a href="${f.website}" target="_blank" rel="noopener"><i class="fas fa-globe"></i> MRS Platform</a>` : ""}
          ${f.youtube ? `<a href="${f.youtube}" target="_blank" rel="noopener"><i class="fab fa-youtube"></i> YouTube</a>` : ""}
          ${f.instagram ? `<a href="${f.instagram}" target="_blank" rel="noopener"><i class="fab fa-instagram"></i> Instagram</a>` : ""}
        </div>
        <div class="founder-quote">"${esc(f.quote || "")}"</div>
        <div class="founder-tags">${tags}</div>
        ${projects ? `<h3 class="founder-section-title">Projects</h3><ul class="founder-detail-list">${projects}</ul>` : ""}
        ${experience ? `<h3 class="founder-section-title">Experience</h3>${experience}` : ""}
        ${education ? `<h3 class="founder-section-title">Education</h3>${education}` : ""}
        ${certifications ? `<h3 class="founder-section-title">Certifications</h3><ul class="founder-detail-list">${certifications}</ul>` : ""}
      </div>`;
  } catch (e) {
    document.getElementById("founder-content").innerHTML = "<div class='loading'>Could not load founder profile</div>";
  }
}

/* ── 3D Particle Sphere (Canvas) ── */

/* ── Professional 3D Neural Sphere ── */
function initSphere3D() {
  const canvas = document.getElementById("sphere3d");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  let w, h, cx, cy, particles = [], rings = [], angle = 0, tick = 0;

  function resize() {
    const parent = canvas.parentElement;
    w = parent.clientWidth;
    h = parent.clientHeight;
    canvas.width = w * devicePixelRatio;
    canvas.height = h * devicePixelRatio;
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
    cx = w / 2;
    cy = h / 2 + 5;
  }

  function createParticles(n = 220) {
    particles = [];
    for (let i = 0; i < n; i++) {
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      particles.push({
        theta, phi,
        r: 75 + Math.random() * 28,
        size: 0.8 + Math.random() * 1.8,
        speed: 0.003 + Math.random() * 0.005,
        hue: 160 + Math.random() * 40
      });
    }
    rings = [];
    for (let i = 0; i < 3; i++) {
      rings.push({ radius: 55 + i * 28, speed: 0.004 + i * 0.002, offset: i * 1.2 });
    }
  }

  function project(theta, phi, r, rotY, rotX) {
    // rotate
    let x = r * Math.sin(phi) * Math.cos(theta + rotY);
    let y = r * Math.cos(phi);
    let z = r * Math.sin(phi) * Math.sin(theta + rotY);
    // tilt
    const y2 = y * Math.cos(rotX) - z * Math.sin(rotX);
    const z2 = y * Math.sin(rotX) + z * Math.cos(rotX);
    const scale = 280 / (280 + z2);
    return { x: cx + x * scale, y: cy + y2 * scale, z: z2, scale, alpha: Math.max(0.12, Math.min(1, (z2 + 120) / 220)) };
  }

  function draw() {
    tick++;
    ctx.clearRect(0, 0, w, h);

    // ambient glow
    const g = ctx.createRadialGradient(cx, cy, 5, cx, cy, 140);
    g.addColorStop(0, "rgba(0,212,170,0.15)");
    g.addColorStop(0.4, "rgba(59,130,246,0.06)");
    g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    angle += 0.006;
    const rotX = 0.35;

    // orbital rings
    rings.forEach((ring, ri) => {
      ctx.beginPath();
      const steps = 64;
      for (let i = 0; i <= steps; i++) {
        const t = (i / steps) * Math.PI * 2 + angle * ring.speed * 20 + ring.offset;
        const pt = project(t, Math.PI / 2, ring.radius, angle * 0.3, rotX);
        if (i === 0) ctx.moveTo(pt.x, pt.y);
        else ctx.lineTo(pt.x, pt.y);
      }
      ctx.strokeStyle = `rgba(0,212,170,${0.08 + ri * 0.04})`;
      ctx.lineWidth = 1;
      ctx.stroke();
    });

    // particles
    const projected = particles.map(p => {
      p.theta += p.speed;
      const pt = project(p.theta, p.phi, p.r, angle, rotX);
      pt.hue = p.hue;
      pt.size = p.size;
      return pt;
    }).sort((a, b) => a.z - b.z);

    // connections
    for (let i = 0; i < projected.length; i += 7) {
      for (let j = i + 1; j < Math.min(i + 6, projected.length); j++) {
        const a = projected[i], b = projected[j];
        const dx = a.x - b.x, dy = a.y - b.y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < 55) {
          ctx.beginPath();
          ctx.moveTo(a.x, a.y);
          ctx.lineTo(b.x, b.y);
          ctx.strokeStyle = `rgba(0,212,170,${0.06 * (1 - dist / 55)})`;
          ctx.lineWidth = 0.6;
          ctx.stroke();
        }
      }
    }

    projected.forEach(pt => {
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, pt.size * pt.scale, 0, Math.PI * 2);
      ctx.fillStyle = `hsla(${pt.hue}, 90%, 55%, ${pt.alpha})`;
      ctx.fill();
    });

    // core pulse
    const pulse = 8 + Math.sin(tick * 0.04) * 3;
    const cg = ctx.createRadialGradient(cx, cy, 0, cx, cy, pulse * 3);
    cg.addColorStop(0, "rgba(0,212,170,0.35)");
    cg.addColorStop(1, "rgba(0,212,170,0)");
    ctx.fillStyle = cg;
    ctx.beginPath();
    ctx.arc(cx, cy, pulse * 3, 0, Math.PI * 2);
    ctx.fill();

    requestAnimationFrame(draw);
  }

  resize();
  createParticles();
  draw();
  window.addEventListener("resize", resize);
}

/* ── Islamic Knowledge + PDF Books ── */
async function loadKnowledgePage() {
  loadBooksList();
  try {
    const r = await fetch(API + "/api/knowledge");
    const d = await r.json();
    const box = document.getElementById("knowledge-results");
    if (box && d.items) {
      box.innerHTML = d.items.slice(0, 3).map(k => knowledgeCard(k)).join("") || "";
    }
  } catch (_) {}
}

function knowledgeCard(k) {
  const src = k.source || "";
  const en = k.text_en || "";
  const ur = k.text_ur || "";
  const topic = k.topic || k.type || "";
  return `<div class="note-item" style="flex-direction:column;align-items:flex-start;gap:6px">
    <div style="display:flex;gap:8px;align-items:center;width:100%">
      <span class="tag habit">${esc(topic)}</span>
      <span style="font-size:11px;color:var(--text3)">${esc(src)}</span>
    </div>
    ${en ? `<div style="font-size:13.5px;line-height:1.5">${esc(en)}</div>` : ""}
    ${ur ? `<div style="font-size:13px;color:var(--text2);line-height:1.5">${esc(ur)}</div>` : ""}
  </div>`;
}

async function searchKnowledge() {
  const q = document.getElementById("knowledgeQuery")?.value || "";
  const box = document.getElementById("knowledge-results");
  if (box) box.innerHTML = "<div class='loading'>Searching...</div>";
  try {
    const r = await fetch(API + "/api/knowledge/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ q })
    });
    const d = await r.json();
    if (!d.results || !d.results.length) {
      box.innerHTML = "<div class='loading'>No results. Try another word or upload a PDF book.</div>";
      return;
    }
    box.innerHTML = d.results.map(k => knowledgeCard(k)).join("");
  } catch (e) {
    if (box) box.innerHTML = "<div class='loading'>Search failed</div>";
  }
}

async function loadBooksList() {
  try {
    const r = await fetch(API + "/api/books");
    const d = await r.json();
    const el = document.getElementById("books-list");
    if (!el) return;
    if (!d.books || !d.books.length) {
      el.innerHTML = `<div class="loading">No books yet. Upload a PDF above. ${d.pypdf ? "" : "(Install: pip install pypdf)"}</div>`;
      return;
    }
    el.innerHTML = d.books.map(b => `
      <div class="note-item">
        <span style="flex:1"><strong>${esc(b.title)}</strong><br>
        <span style="font-size:11px;color:var(--text3)">${b.chunks} chunks · ${b.pages_indexed} pages</span></span>
        <button class="btn-sm" data-del-book="${b.id}">Remove</button>
      </div>`).join("");
    el.querySelectorAll("[data-del-book]").forEach(btn => {
      btn.addEventListener("click", async () => {
        await fetch(API + `/api/books/${btn.dataset.delBook}`, { method: "DELETE" });
        loadBooksList();
      });
    });
  } catch (_) {}
}

document.getElementById("knowledgeSearchBtn")?.addEventListener("click", searchKnowledge);
document.getElementById("knowledgeQuery")?.addEventListener("keydown", e => { if (e.key === "Enter") searchKnowledge(); });

document.getElementById("bookUploadBtn")?.addEventListener("click", async () => {
  const fileInput = document.getElementById("bookFile");
  const title = document.getElementById("bookTitle")?.value || "";
  const status = document.getElementById("book-upload-status");
  if (!fileInput?.files?.length) {
    if (status) status.textContent = "Pehle PDF select karo.";
    return;
  }
  const fd = new FormData();
  fd.append("file", fileInput.files[0]);
  if (title) fd.append("title", title);
  if (status) status.textContent = "Uploading & extracting text...";
  try {
    const r = await fetch(API + "/api/books/upload", { method: "POST", body: fd });
    const d = await r.json();
    if (status) status.textContent = d.msg || d.error || JSON.stringify(d);
    if (d.ok) {
      fileInput.value = "";
      const t = document.getElementById("bookTitle");
      if (t) t.value = "";
      loadBooksList();
    }
  } catch (e) {
    if (status) status.textContent = "Upload failed: " + e.message;
  }
});

document.getElementById("randomHadithBtn")?.addEventListener("click", async () => {
  try {
    const r = await fetch(API + "/api/knowledge/random");
    const k = await r.json();
    const box = document.getElementById("random-hadith-box");
    if (box) {
      box.style.display = "block";
      box.innerHTML = `<strong>${esc(k.topic||"")} — ${esc(k.source||"")}</strong><br>${esc(k.text_en||"")}<br><span style="opacity:.85">${esc(k.text_ur||"")}</span>`;
    }
  } catch (_) {}
});

/* ── Illi speaks (browser TTS) ── */
function illiSpeak(text, force) {
  if (!text) return;
  try {
    if (!window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.rate = 1.0;
    u.pitch = 1.0;
    u.lang = "en-US";
    // prefer a calm English voice if available
    const voices = window.speechSynthesis.getVoices();
    const preferred = voices.find(v => /en(-|_)US/i.test(v.lang) && /female|zira|samantha|google/i.test(v.name))
      || voices.find(v => /en/i.test(v.lang));
    if (preferred) u.voice = preferred;
    window.speechSynthesis.speak(u);
  } catch (_) {}
}

/* Override sendCommand to also speak */
const _origSendCommand = typeof sendCommand === "function" ? sendCommand : null;
async function sendCommandWithSpeak(text) {
  if (!text || !text.trim()) return;
  const reply = document.getElementById("cmdReply");
  try {
    const r = await fetch(API + "/api/command", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text.trim() })
    });
    const d = await r.json();
    const msg = d.response || d.error || JSON.stringify(d);
    if (reply) {
      reply.style.display = "block";
      reply.className = "cmd-reply" + (d.ok ? "" : " error");
      reply.textContent = msg;
      setTimeout(() => { reply.style.display = "none"; }, 6000);
    }
    if (d.speak !== false) illiSpeak(msg);
    loadAll(); loadTasks();
  } catch (e) {
    if (reply) {
      reply.style.display = "block";
      reply.className = "cmd-reply error";
      reply.textContent = "Command failed: " + e.message;
    }
  }
}
// rebind command UI to speaking version
document.getElementById("cmdSend")?.addEventListener("click", () => {
  const input = document.getElementById("cmdInput");
  sendCommandWithSpeak(input.value);
  input.value = "";
});
document.getElementById("cmdInput")?.addEventListener("keydown", e => {
  if (e.key === "Enter") {
    sendCommandWithSpeak(e.target.value);
    e.target.value = "";
  }
});

/* Voice — improved */
document.getElementById("voiceBtn")?.addEventListener("click", () => {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    illiSpeak("Voice recognition is not supported. Please use Chrome or Edge browser.");
    alert("Voice: Chrome/Edge use karein. Microphone permission on karein.");
    return;
  }
  const rec = new SR();
  rec.lang = "en-US";
  rec.interimResults = false;
  rec.maxAlternatives = 1;
  document.getElementById("voiceBtn").style.color = "#00d4aa";
  illiSpeak("Listening");
  rec.onresult = (ev) => {
    const text = ev.results[0][0].transcript;
    document.getElementById("cmdInput").value = text;
    sendCommandWithSpeak(text);
    document.getElementById("voiceBtn").style.color = "";
  };
  rec.onerror = (ev) => {
    document.getElementById("voiceBtn").style.color = "";
    illiSpeak("Microphone error. Please allow mic permission.");
  };
  rec.onend = () => { document.getElementById("voiceBtn").style.color = ""; };
  try { rec.start(); } catch (e) { alert("Mic start failed: " + e.message); }
});

/* Real-time Salah reminders (poll every 30s) */
let _lastSalahAlert = "";
async function pollSalahAlert() {
  try {
    const r = await fetch(API + "/api/salah/alert");
    const d = await r.json();
    if (d.alert && d.alert !== _lastSalahAlert) {
      _lastSalahAlert = d.alert;
      const reply = document.getElementById("cmdReply");
      if (reply) {
        reply.style.display = "block";
        reply.className = "cmd-reply";
        reply.textContent = "🕌 " + d.alert;
      }
      if (d.speak) illiSpeak(d.speak);
      // browser notification
      if (window.Notification && Notification.permission === "granted") {
        new Notification("Illi — Salah", { body: d.alert });
      } else if (window.Notification && Notification.permission !== "denied") {
        Notification.requestPermission();
      }
    }
    if (d.next) {
      const t = document.getElementById("next-salah-text");
      if (t && d.next.minutes_left != null) {
        t.innerHTML = `Next: <strong>${d.next.next}</strong> at ${d.next.time} — ${d.next.minutes_left} min`;
      }
      set("stat-salah", d.next.next);
    }
  } catch (_) {}
}
setInterval(pollSalahAlert, 30000);
setTimeout(pollSalahAlert, 3000);

/* Motion detection live UI */
let _motionPoll = null;
async function pollVision() {
  try {
    const r = await fetch(API + "/api/vision/status");
    const d = await r.json();
    const s = d.state || {};
    set("v-running", s.running ? "RUNNING" : "Stopped");
    set("v-motion", s.motion ? "YES — movement detected" : "No");
    set("v-faces", s.faces ?? "—");
    set("v-events", s.motion_events ?? 0);
    set("v-last", s.last_check ? s.last_check.slice(11, 19) : "—");
    if (s.error) {
      const vr = document.getElementById("vision-result");
      if (vr) vr.innerHTML = `<p style="color:var(--red)">${esc(s.error)}</p>`;
    }
    if (s.motion) {
      // optional speak on new motion — keep quiet to avoid spam; only flash UI
      const motionEl = document.getElementById("v-motion");
      if (motionEl) motionEl.style.color = "#00d4aa";
    }
  } catch (_) {}
}

document.getElementById("motionStartBtn")?.addEventListener("click", async () => {
  const r = await fetch(API + "/api/vision/motion/start", { method: "POST" });
  const d = await r.json();
  illiSpeak(d.msg || "Motion detection started");
  setText("vision-result", d.msg || "Started");
  if (_motionPoll) clearInterval(_motionPoll);
  _motionPoll = setInterval(pollVision, 1000);
  pollVision();
});
document.getElementById("motionStopBtn")?.addEventListener("click", async () => {
  await fetch(API + "/api/vision/motion/stop", { method: "POST" });
  illiSpeak("Motion detection stopped");
  if (_motionPoll) clearInterval(_motionPoll);
  pollVision();
});

// Greet on load
setTimeout(() => {
  illiSpeak("Assalam o Alaikum. Illi is online.");
}, 1500);


/* ── Chat with Illi ── */
async function loadChatHistory() {
  try {
    const hist = await (await fetch(API + "/api/chat/history")).json();
    const box = document.getElementById("chat-messages");
    if (!box) return;
    if (!hist.length) {
      box.innerHTML = `<div class="chat-bubble illi">Assalam o Alaikum! Main Illi hoon. Aap se baat karne ke liye ready hoon. Kuch poochhein ya command dein.</div>`;
      return;
    }
    box.innerHTML = hist.map(m =>
      `<div class="chat-bubble ${m.role === "user" ? "user" : "illi"}">${esc(m.text)}</div>`
    ).join("");
    box.scrollTop = box.scrollHeight;
  } catch (_) {}
}

async function sendChat() {
  const input = document.getElementById("chatInput");
  const text = (input?.value || "").trim();
  if (!text) return;
  const box = document.getElementById("chat-messages");
  if (box) {
    box.innerHTML += `<div class="chat-bubble user">${esc(text)}</div>`;
    box.scrollTop = box.scrollHeight;
  }
  input.value = "";
  try {
    const r = await fetch(API + "/api/command", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const d = await r.json();
    const msg = d.response || d.error || "...";
    if (box) {
      box.innerHTML += `<div class="chat-bubble illi">${esc(msg)}</div>`;
      box.scrollTop = box.scrollHeight;
    }
    if (d.speak !== false) illiSpeak(msg);
    loadAll();
  } catch (e) {
    if (box) box.innerHTML += `<div class="chat-bubble illi">Error: ${esc(e.message)}</div>`;
  }
}

document.getElementById("chatSendBtn")?.addEventListener("click", sendChat);
document.getElementById("chatInput")?.addEventListener("keydown", e => {
  if (e.key === "Enter") sendChat();
});
document.getElementById("clearChatBtn")?.addEventListener("click", async () => {
  await fetch(API + "/api/chat/clear", { method: "POST" });
  loadChatHistory();
});
document.getElementById("chatVoiceBtn")?.addEventListener("click", () => {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { alert("Chrome/Edge use karein for voice"); return; }
  const rec = new SR();
  rec.lang = "en-US";
  rec.onresult = (ev) => {
    document.getElementById("chatInput").value = ev.results[0][0].transcript;
    sendChat();
  };
  rec.onerror = () => alert("Mic permission allow karein");
  try { rec.start(); } catch (e) { alert(e.message); }
});


/* Browser camera */
let _camStream = null;
document.getElementById("browserCamStart")?.addEventListener("click", async () => {
  try {
    _camStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    const v = document.getElementById("camPreview");
    v.srcObject = _camStream;
    v.style.display = "block";
    illiSpeak("Camera started");
  } catch (e) {
    alert("Camera permission: " + e.message);
  }
});
document.getElementById("browserCamStop")?.addEventListener("click", () => {
  if (_camStream) { _camStream.getTracks().forEach(t => t.stop()); _camStream = null; }
  const v = document.getElementById("camPreview");
  if (v) { v.srcObject = null; v.style.display = "none"; }
});

/* Apps */
async function loadRunningApps() {
  try {
    const d = await (await fetch(API + "/api/apps/running")).json();
    const el = document.getElementById("running-apps");
    if (!el) return;
    el.innerHTML = (d.apps || []).slice(0, 40).map(a => `<span class="tag habit" style="margin:3px">${esc(a)}</span>`).join(" ") || "No data (psutil?)";
  } catch (_) {}
}
document.getElementById("refreshAppsBtn")?.addEventListener("click", loadRunningApps);
document.getElementById("appOpenBtn")?.addEventListener("click", async () => {
  const name = document.getElementById("appNameInput")?.value || "";
  const st = document.getElementById("app-open-status");
  const r = await fetch(API + "/api/apps/open", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({ name }) });
  const d = await r.json();
  if (st) st.textContent = d.ok ? `Opened: ${name}` : (d.error || "fail");
  illiSpeak(d.ok ? `Opening ${name}` : "Open failed");
});
document.getElementById("waSendBtn")?.addEventListener("click", async () => {
  const phone = document.getElementById("waPhone")?.value || "";
  const text = document.getElementById("waText")?.value || "";
  const r = await fetch(API + "/api/whatsapp/send", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({ phone, text }) });
  const d = await r.json();
  const st = document.getElementById("wa-status");
  if (st) st.textContent = d.msg || d.error || "";
});
document.getElementById("researchBtn")?.addEventListener("click", async () => {
  const topic = document.getElementById("researchTopic")?.value || "";
  const out = document.getElementById("research-out");
  if (out) out.textContent = "Researching...";
  const r = await fetch(API + "/api/research", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({ topic }) });
  const d = await r.json();
  if (out) out.textContent = d.full_text || d.error || JSON.stringify(d);
  illiSpeak("Research complete. Report saved to notes.");
});

document.getElementById("trainBooksBtn")?.addEventListener("click", async () => {
  const el = document.getElementById("books-list");
  if (el) el.innerHTML = "<div class='loading'>Training on all books...</div>";
  try {
    const r = await fetch(API + "/api/books/train", { method: "POST" });
    const d = await r.json();
    illiSpeak(d.msg || "Books trained");
    alert(d.msg || JSON.stringify(d.stats));
    loadBooksList();
  } catch (e) {
    alert("Train failed: " + e.message);
  }
});
