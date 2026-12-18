/* UIT University eDU SMARTZ Student Portal — Vanilla ES Module
 * Strict DOM safety: document.createElement / createElementNS / textContent
 * only (zero dynamic innerHTML). Implements Modern Web Guidance color-scheme
 * override, native <dialog> light-dismiss fallback, and live FastAPI sync.
 */

const SVG_NS = "http://www.w3.org/2000/svg";
const GRADE_OPTIONS = ["A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "F"];
const CHRONO_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const CLASSIC_ALPHA_DAYS = [
  "Friday",
  "Monday",
  "Saturday",
  "Sunday",
  "Thursday",
  "Tuesday",
  "Wednesday",
];

const VIEW_META = {
  dashboard: { title: "Dashboard", breadcrumb: null },
  elms: { title: "Topics", breadcrumb: "DashBoard • Topics" },
  attendance: { title: "Attendance", breadcrumb: "General • Attendance" },
  timetable: { title: "Time Table", breadcrumb: "General • Time Table" },
  assessments: { title: "Assessment Result", breadcrumb: "Exam • Assessment Result" },
  seating: { title: "Exam Seating Plan", breadcrumb: "Exam • Exam Seating Plan" },
  transcript: {
    title: "Student Unofficial Transcript",
    breadcrumb: "Exam • Student Unofficial Transcript",
  },
  "admit-card": { title: "Print Admit Card", breadcrumb: "Exam • Print Admit Card" },
  ledger: { title: "My General Ledger", breadcrumb: "Fee • My General Ledger" },
  challan: { title: "Fee Challan & Advance", breadcrumb: "Fee • Student Advance Fee" },
  roadmap: { title: "Road Map", breadcrumb: "General • Road Map" },
  plo: {
    title: "Student Program Outcome (PLO) Attainment",
    breadcrumb: "General • PLO Attainment",
  },
  todolist: { title: "Todo List", breadcrumb: "General • Todo List" },
  simulator: {
    title: "What-If CGPA Simulator",
    breadcrumb: "Added Feature • Interactive CGPA Projection",
  },
  labs: {
    title: "CSE-301 Lab Tracker",
    breadcrumb: "Added Feature • Labs 1–11 Submission Checklist",
  },
};

const state = {
  student: null,
  overview: null,
  courses: [],
  timetable: [],
  assessments: null,
  seating: [],
  fees: null,
  transcript: null,
  roadmap: null,
  todos: [],
  labs: [],
  simGrades: {},
  activeView: "dashboard",
  activeAttCourse: null,
  timetableMode: "smart",
};

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function svgEl(tag, attrs = {}) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    node.setAttribute(k, String(v));
  }
  return node;
}

function clear(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

async function apiJson(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await res.json();
  if (!res.ok) {
    throw new Error(body.detail || `Request failed (${res.status})`);
  }
  return body;
}

/* ---------- Modern Web Guidance: Color Scheme Override ---------- */
function getMetaScheme() {
  return document.querySelector('meta[name="color-scheme"]');
}

function getSystemScheme() {
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function getRenderedScheme() {
  const meta = getMetaScheme();
  const content = meta ? meta.content : "light dark";
  if (content === "dark" || content === "light") return content;
  return getSystemScheme();
}

function applyScheme(value) {
  const meta = getMetaScheme();
  if (meta) meta.content = value;
  try {
    if (value === "light dark") {
      localStorage.removeItem("color-scheme");
    } else {
      localStorage.setItem("color-scheme", value);
    }
  } catch (_) {
    // Storage may be unavailable; theme still applies for current page.
  }
  syncProfileThemeButtons();
}

function toggleTwoStateScheme() {
  const target = getRenderedScheme() === "dark" ? "light" : "dark";
  if (target === getSystemScheme()) {
    applyScheme("light dark");
  } else {
    applyScheme(target);
  }
}

function syncProfileThemeButtons() {
  const current = getMetaScheme()?.content || "light dark";
  for (const btn of document.querySelectorAll("[data-scheme]")) {
    btn.classList.toggle("is-active", btn.dataset.scheme === current);
  }
}

window.addEventListener("storage", (event) => {
  if (event.key === "color-scheme") {
    const meta = getMetaScheme();
    if (meta) meta.content = event.newValue || "light dark";
    syncProfileThemeButtons();
  }
});

/* ---------- Native <dialog> Light-Dismiss Fallback (MWG) ---------- */
function initDialogClosedByFallback() {
  if ("closedBy" in HTMLDialogElement.prototype) return;
  const isOutside = (e, dialog) => {
    const r = dialog.getBoundingClientRect();
    return (
      e.clientX < r.left ||
      e.clientX > r.right ||
      e.clientY < r.top ||
      e.clientY > r.bottom
    );
  };
  for (const dialog of document.querySelectorAll('dialog[closedby="any"]')) {
    let pressedOutside = false;
    dialog.addEventListener("pointerdown", (e) => {
      pressedOutside = isOutside(e, dialog);
    });
    dialog.addEventListener("pointerup", (e) => {
      if (pressedOutside && isOutside(e, dialog)) dialog.close();
    });
  }
}

/* ---------- Navigation ---------- */
function switchView(viewId) {
  const target = document.getElementById(`view-${viewId}`);
  if (!target) return;
  state.activeView = viewId;

  for (const section of document.querySelectorAll(".portal-view")) {
    section.hidden = section.id !== `view-${viewId}`;
  }
  for (const btn of document.querySelectorAll("[data-view]")) {
    btn.classList.toggle("is-active", btn.dataset.view === viewId);
  }

  const meta = VIEW_META[viewId] || { title: "Student Portal", breadcrumb: null };
  document.getElementById("subheader-title").textContent = meta.title;
  const subMeta = document.getElementById("subheader-meta");
  if (meta.breadcrumb) {
    subMeta.textContent = meta.breadcrumb;
  } else if (state.student) {
    subMeta.textContent =
      `My ID: ${state.student.student_id_display}   ` +
      `My Enrollment No.: ${state.student.enrollment_no}   ` +
      `My Section: ${state.student.section}`;
  }

  closeMobileSidebar();
  window.scrollTo({ top: 0, behavior: "instant" });
}

function closeMobileSidebar() {
  const shell = document.getElementById("portal-shell");
  shell.classList.remove("mobile-nav-open");
  document.getElementById("sidebar-backdrop").hidden = true;
}

/* ---------- Dashboard Renderers ---------- */
function renderDashboard() {
  const ov = state.overview;
  if (!ov) return;
  const { student, kpis } = ov;

  document.getElementById("topbar-user-name").textContent =
    `${student.name} | ${student.student_id_display}`;
  document.getElementById("topbar-avatar").textContent = student.initials;
  document.getElementById("today-date-label").textContent = student.today_label;
  document.getElementById("profile-name").textContent = student.name;
  document.getElementById("profile-program").textContent = student.program_structure;
  document.getElementById("profile-email").textContent = student.email;

  document.getElementById("kpi-balance").textContent =
    `(${Number(kpis.current_balance).toFixed(2)})`;
  document.getElementById("kpi-cgpa").textContent =
    `(${Number(kpis.cgpa).toFixed(2)})`;
  document.getElementById("kpi-courses").textContent =
    `(${Number(kpis.registered_courses).toFixed(2)})`;
  document.getElementById("kpi-attendance").textContent =
    `(${Number(kpis.average_attendance).toFixed(1)}%)`;
  document.getElementById("dashboard-labs-summary").textContent =
    `${kpis.labs_completed} / ${kpis.labs_total} labs completed`;

  renderDashboardCourses(ov.courses);
  renderDashboardOverview(student);
  renderDashboardActivity(ov.activity);
  renderGpaSparkline(ov.gpa_history);
  renderMiniAttendance(ov.courses);
  renderDashboardNotices(ov.notices);
  renderDashboardTodos(state.todos);
  renderDegreeDonut(kpis.degree_completion_pct, kpis.earned_credits, kpis.total_degree_credits);
  renderLedgerTable(document.getElementById("dashboard-ledger-body"), ov.ledger_preview);
}

function renderDashboardCourses(courses) {
  const container = document.getElementById("dashboard-courses-list");
  clear(container);
  for (const c of courses) {
    const row = el("div", "course-row");

    const info = el("div");
    info.appendChild(el("div", "course-title-main", c.title));
    info.appendChild(el("div", "course-timings", `Timings: ${c.schedule_slot}`));

    const faculty = el("div", "course-faculty", c.instructor);
    const room = el("div", "course-room", c.room);

    const btn = el("button", "elms-btn");
    btn.type = "button";
    btn.title = `Open ELMS Topics for ${c.title}`;
    btn.setAttribute("aria-label", `Open ELMS Topics for ${c.title}`);
    const icon = svgEl("svg", { width: 16, height: 16, viewBox: "0 0 24 24" });
    icon.appendChild(svgEl("rect", { x: 4, y: 5, width: 16, height: 5, rx: 2, fill: "currentColor" }));
    icon.appendChild(svgEl("rect", { x: 4, y: 14, width: 16, height: 5, rx: 2, fill: "currentColor", opacity: "0.45" }));
    btn.appendChild(icon);
    btn.addEventListener("click", () => openElmsTopics(c.code));

    row.append(info, faculty, room, btn);
    container.appendChild(row);
  }
}

function renderDashboardOverview(student) {
  const container = document.getElementById("dashboard-overview-list");
  clear(container);
  const rows = [
    ["N", "tile-primary", "Name", student.name],
    ["ID", "tile-info", "Registration No", student.student_id_display],
    ["BS", "tile-warning", "Program Structure", student.program_structure],
    ["F26", "tile-success", "Current Session", student.semester_detail],
    ["✓", "tile-danger", "Status", `${student.status} • Section ${student.section}`],
  ];
  for (const [glyph, tone, label, val] of rows) {
    const item = el("div", "overview-item");
    const badge = el("span", `overview-badge ${tone}`, glyph);
    const body = el("div");
    body.appendChild(el("div", "overview-k", label));
    body.appendChild(el("div", "overview-v", val));
    item.append(badge, body);
    container.appendChild(item);
  }
}

function renderDashboardActivity(entries) {
  const container = document.getElementById("dashboard-activity-timeline");
  clear(container);
  for (const entry of entries) {
    const row = el("div", "timeline-item");
    row.appendChild(el("span", "timeline-time", entry.time));
    row.appendChild(el("span", `timeline-dot dot-${entry.accent}`));
    row.appendChild(el("span", null, entry.detail));
    container.appendChild(row);
  }
}

function renderGpaSparkline(history) {
  const box = document.getElementById("dashboard-gpa-sparkline");
  clear(box);
  const width = 320;
  const height = 112;
  const padX = 24;
  const padY = 18;
  const svg = svgEl("svg", { viewBox: `0 0 ${width} ${height}`, role: "img", "aria-label": "Semester SGPA sparkline" });

  const defs = svgEl("defs");
  const grad = svgEl("linearGradient", { id: "gpaGrad", x1: "0%", y1: "0%", x2: "0%", y2: "100%" });
  grad.appendChild(svgEl("stop", { offset: "0%", "stop-color": "#3699FF", "stop-opacity": "0.35" }));
  grad.appendChild(svgEl("stop", { offset: "100%", "stop-color": "#3699FF", "stop-opacity": "0.02" }));
  defs.appendChild(grad);
  svg.appendChild(defs);

  const pts = history.map((item, idx) => {
    const x = padX + (idx / Math.max(1, history.length - 1)) * (width - padX * 2);
    const norm = (Number(item.sgpa) - 3.0) / 1.0;
    const y = height - padY - Math.max(0.05, Math.min(1, norm)) * (height - padY * 2 - 12);
    return { x, y, term: item.term, sgpa: item.sgpa };
  });

  const linePath = pts.map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  const areaPath = `${linePath} L${pts[pts.length - 1].x.toFixed(1)},${height - padY} L${pts[0].x.toFixed(1)},${height - padY} Z`;

  svg.appendChild(svgEl("path", { d: areaPath, fill: "url(#gpaGrad)" }));
  svg.appendChild(svgEl("path", { d: linePath, fill: "none", stroke: "#3699FF", "stroke-width": 2.6 }));

  for (const p of pts) {
    svg.appendChild(svgEl("circle", { cx: p.x, cy: p.y, r: 4, fill: "#3699FF", stroke: "#FFFFFF", "stroke-width": 1.8 }));
    const label = svgEl("text", { x: p.x, y: height - 3, "text-anchor": "middle", "font-size": 9.5, fill: "#7E8299" });
    label.textContent = `${p.term.split(" ")[0].slice(0, 3)} ${p.term.split(" ")[1].slice(2)} (${p.sgpa})`;
    svg.appendChild(label);
  }
  box.appendChild(svg);
}

function renderMiniAttendance(courses) {
  const box = document.getElementById("dashboard-attendance-mini");
  clear(box);
  for (const c of courses.slice(0, 4)) {
    const row = el("div", "mini-att-row");
    row.appendChild(el("span", null, `${c.code} — ${c.title.slice(0, 24)}`));
    const tone = c.low_attendance ? "pill-danger" : "pill-success";
    const suffix = c.low_attendance ? ` (Need +${c.classes_needed_for_75})` : ` (Skip ${c.safe_skips})`;
    row.appendChild(el("span", `pill ${tone}`, `${c.attendance_pct}%${suffix}`));
    box.appendChild(row);
  }
}

function renderDashboardNotices(notices) {
  const box = document.getElementById("dashboard-notices-list");
  clear(box);
  for (const n of notices) {
    const card = el("div", "notice-item");
    const meta = el("div", "notice-meta");
    meta.append(el("span", null, n.category), el("span", null, n.date));
    card.append(meta, el("div", "notice-title", n.title), el("div", "notice-detail", n.detail));
    box.appendChild(card);
  }
}

function renderDashboardTodos(todos) {
  const box = document.getElementById("dashboard-todos-preview");
  clear(box);
  if (!todos.length) {
    box.appendChild(el("p", "card-subtitle", "No active tasks in Todo List."));
    return;
  }
  for (const item of todos.slice(0, 3)) {
    const card = el("div", "todo-mini-item");
    const meta = el("div", "notice-meta");
    meta.append(el("span", null, `Due: ${item.due_date}`), el("span", null, `${item.priority} • ${item.status}`));
    card.append(meta, el("div", "notice-title", item.task));
    box.appendChild(card);
  }
}

function renderDegreeDonut(pct, earned, total) {
  const wrap = document.getElementById("dashboard-degree-donut");
  clear(wrap);
  const size = 152;
  const stroke = 12;
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ * (1 - Number(pct) / 100);

  const svg = svgEl("svg", { width: size, height: size, viewBox: `0 0 ${size} ${size}`, role: "img", "aria-label": `Degree completion ${pct}%` });
  svg.appendChild(svgEl("circle", { cx: size / 2, cy: size / 2, r, fill: "none", stroke: "#C9F7F5", "stroke-width": stroke }));
  svg.appendChild(svgEl("circle", {
    cx: size / 2,
    cy: size / 2,
    r,
    fill: "none",
    stroke: "#1BC5BD",
    "stroke-width": stroke,
    "stroke-linecap": "round",
    "stroke-dasharray": circ,
    "stroke-dashoffset": offset,
    transform: `rotate(-90 ${size / 2} ${size / 2})`,
  }));
  const pctTxt = svgEl("text", { x: size / 2, y: size / 2 + 4, "text-anchor": "middle", "font-size": 24, "font-weight": 700, fill: "#3F4254" });
  pctTxt.textContent = `${Math.round(Number(pct))}%`;
  const subTxt = svgEl("text", { x: size / 2, y: size / 2 + 22, "text-anchor": "middle", "font-size": 10.5, fill: "#7E8299" });
  subTxt.textContent = `${earned} / ${total} Cr`;
  svg.append(pctTxt, subTxt);
  wrap.appendChild(svg);
}

/* ---------- ELMS Course Topics ---------- */
async function openElmsTopics(courseCode) {
  const data = await apiJson(`/api/portal/elms/${encodeURIComponent(courseCode)}`);
  document.getElementById("elms-course-heading").textContent =
    `${data.course.title} (${data.course.section_code})`;
  document.getElementById("elms-course-sub").textContent =
    `Instructor: ${data.course.instructor} • Room: ${data.course.room}`;

  const box = document.getElementById("elms-topics-container");
  clear(box);
  for (const t of data.topics) {
    const item = el("div", "elms-topic-item");
    item.appendChild(el("div", "elms-topic-title", `${t.title} (${t.week})`));
    item.appendChild(el("div", "elms-topic-date", `Created Date: ${t.created_date}`));
    const actions = el("div", "elms-actions");

    const buttons = [
      ["Material", t.material_available, "btn-warning"],
      ["Assignment", t.assignment_available, "btn-danger"],
      ["Announcement", t.announcement_available, "btn-info"],
      ["Exam", t.exam_available, "btn-danger"],
      ["Online Class", t.online_class_available, "btn-primary"],
    ];
    for (const [label, enabled, cls] of buttons) {
      const btn = el("button", `btn btn-sm ${enabled ? cls : "btn-muted"}`, label);
      btn.type = "button";
      btn.disabled = !enabled;
      if (enabled) {
        btn.addEventListener("click", () => {
          document.getElementById("mat-dialog-title").textContent = `${label} — ${t.week}`;
          document.getElementById("mat-dialog-meta").textContent = `${data.course.title} • ${t.created_date}`;
          document.getElementById("mat-dialog-summary").textContent = t.material_summary;
          document.getElementById("material-dialog").showModal();
        });
      }
      actions.appendChild(btn);
    }
    item.appendChild(actions);
    box.appendChild(item);
  }
  switchView("elms");
}

/* ---------- Attendance + 75% Safe-Margin Calculator ---------- */
function renderAttendance() {
  const lowCourses = state.courses.filter((c) => c.low_attendance);
  const banner = document.getElementById("attendance-alert-banner");
  if (lowCourses.length) {
    const list = lowCourses
      .map((c) => `${c.code} (${c.attendance_pct}% — attend next ${c.classes_needed_for_75} classes)`)
      .join(", ");
    banner.textContent = `Attendance Warning (< 75%): ${list}.`;
    banner.hidden = false;
  } else {
    banner.hidden = true;
  }

  const tbody = document.getElementById("attendance-table-body");
  clear(tbody);
  for (const c of state.courses) {
    const tr = el("tr");

    const viewTd = el("td");
    const eyeBtn = el("button", "icon-btn");
    eyeBtn.type = "button";
    eyeBtn.title = `Open 75% Attendance Margin Calculator for ${c.code}`;
    eyeBtn.setAttribute("aria-label", `Inspect ${c.code} attendance`);
    const eyeSvg = svgEl("svg", {
      width: 18,
      height: 18,
      viewBox: "0 0 24 24",
      "aria-hidden": "true",
    });
    eyeSvg.appendChild(
      svgEl("path", {
        d: "M2 12s3.8-6.5 10-6.5S22 12 22 12s-3.8 6.5-10 6.5S2 12 2 12z",
        fill: "none",
        stroke: "#3F4254",
        "stroke-width": 1.8,
      })
    );
    eyeSvg.appendChild(
      svgEl("circle", { cx: 12, cy: 12, r: 3.1, fill: "#F64E60" })
    );
    eyeSvg.appendChild(
      svgEl("circle", { cx: 12, cy: 12, r: 1.3, fill: "#181C32" })
    );
    eyeBtn.appendChild(eyeSvg);
    eyeBtn.addEventListener("click", () => openAttendanceModal(c));
    viewTd.appendChild(eyeBtn);

    const pctTd = el("td");
    pctTd.appendChild(
      el("span", `pill ${c.low_attendance ? "pill-danger" : "pill-success"}`, `${c.attendance_pct}%`)
    );

    const marginTd = el("td");
    const marginText = c.low_attendance
      ? `Attend next ${c.classes_needed_for_75} consecutively`
      : `Safe to skip ${c.safe_skips} class${c.safe_skips === 1 ? "" : "es"}`;
    marginTd.appendChild(
      el("span", `pill ${c.low_attendance ? "pill-warning" : "pill-primary"}`, marginText)
    );

    tr.append(
      viewTd,
      el("td", null, `${c.title} (${c.code})`),
      el("td", null, c.section_code),
      el("td", null, c.instructor),
      el("td", null, c.scheduled_classes),
      el("td", null, c.classes_held),
      el("td", null, c.classes_attended),
      pctTd,
      marginTd
    );
    tbody.appendChild(tr);
  }
}

function openAttendanceModal(course) {
  state.activeAttCourse = course;
  document.getElementById("att-dialog-course").textContent =
    `${course.title} (${course.code}) • ${course.instructor}`;
  document.getElementById("att-sim-attend").value = "0";
  document.getElementById("att-sim-miss").value = "0";
  updateAttendanceModalProjection();
  document.getElementById("attendance-dialog").showModal();
}

function updateAttendanceModalProjection() {
  const c = state.activeAttCourse;
  if (!c) return;
  const addAttend = Math.max(0, Number(document.getElementById("att-sim-attend").value) || 0);
  const addMiss = Math.max(0, Number(document.getElementById("att-sim-miss").value) || 0);
  const newHeld = c.classes_held + addAttend + addMiss;
  const newAtt = c.classes_attended + addAttend;
  const newPct = newHeld > 0 ? ((newAtt / newHeld) * 100).toFixed(1) : "0.0";

  const statsBox = document.getElementById("att-dialog-stats");
  clear(statsBox);
  for (const [label, val] of [
    ["Conducted", `${c.classes_held}`],
    ["Attended", `${c.classes_attended}`],
    ["Current %", `${c.attendance_pct}%`],
  ]) {
    const box = el("div", "att-stat-box");
    box.append(el("span", null, label), el("strong", null, val));
    statsBox.appendChild(box);
  }

  const eligible = Number(newPct) >= 75.0;
  const resBox = document.getElementById("att-sim-result");
  resBox.textContent =
    `Projected Attendance: ${newAtt}/${newHeld} (${newPct}%) — ` +
    (eligible ? "Eligible (>= 75%)" : "Below 75% Warning");
}

/* ---------- Time Table (Smart Mon-Sat Grid vs Classic Alphabetical) ---------- */
function renderTimetable() {
  const smartGrid = document.getElementById("timetable-smart-grid");
  const classicWrap = document.getElementById("timetable-classic-wrap");
  const isSmart = state.timetableMode === "smart";

  smartGrid.hidden = !isSmart;
  classicWrap.hidden = isSmart;
  document.getElementById("tt-mode-smart").classList.toggle("is-active", isSmart);
  document.getElementById("tt-mode-classic").classList.toggle("is-active", !isSmart);

  clear(smartGrid);
  for (const day of CHRONO_DAYS) {
    const slots = state.timetable.filter((s) => s.day === day);
    if (!slots.length) continue;
    const col = el("div", "tt-day-col");
    const head = el("div", "tt-day-head");
    head.append(el("span", null, day), el("span", null, `${slots.length} slot${slots.length > 1 ? "s" : ""}`));
    const body = el("div", "tt-day-body");
    for (const s of slots) {
      const card = el("div", "tt-slot-card");
      card.append(
        el("div", "tt-slot-time", `${s.time} • ${s.code}`),
        el("div", "tt-slot-title", s.title),
        el("div", "tt-slot-meta", `${s.room} • ${s.instructor}`)
      );
      body.appendChild(card);
    }
    col.append(head, body);
    smartGrid.appendChild(col);
  }

  const classicBody = document.getElementById("timetable-classic-body");
  clear(classicBody);
  const grouped = new Map();
  for (const s of state.timetable) {
    const key = `${s.code}|${s.room}`;
    if (!grouped.has(key)) {
      grouped.set(key, { ...s, byDay: {} });
    }
    const entry = grouped.get(key);
    entry.byDay[s.day] = entry.byDay[s.day]
      ? `${entry.byDay[s.day]}, ${s.time}`
      : s.time;
  }
  for (const rowData of grouped.values()) {
    const tr = el("tr");
    tr.append(
      el("td", null, rowData.title),
      el("td", null, rowData.code),
      el("td", null, rowData.section_code),
      el("td", null, rowData.room)
    );
    for (const alphaDay of CLASSIC_ALPHA_DAYS) {
      tr.appendChild(el("td", null, rowData.byDay[alphaDay] || ""));
    }
    classicBody.appendChild(tr);
  }
}

/* ---------- Assessments, Seating, Transcript, Admit, Ledger, Roadmap, PLO ---------- */
function renderAssessments() {
  if (!state.assessments) return;
  const sessionSel = document.getElementById("filter-session");
  const courseSel = document.getElementById("filter-course");

  if (!sessionSel.options.length) {
    sessionSel.appendChild(new Option("- All Sessions -", ""));
    for (const s of state.assessments.sessions) {
      sessionSel.appendChild(new Option(s, s));
    }
    sessionSel.value = "Fall 2026";
  }
  if (!courseSel.options.length) {
    courseSel.appendChild(new Option("- All Courses -", ""));
    for (const c of state.assessments.courses) {
      courseSel.appendChild(new Option(c.label, c.code));
    }
  }

  const chosenSession = sessionSel.value;
  const chosenCourse = courseSel.value;
  const filtered = state.assessments.records.filter(
    (r) =>
      (!chosenSession || r.session === chosenSession) &&
      (!chosenCourse || r.course_code === chosenCourse)
  );

  const tbody = document.getElementById("assessments-table-body");
  clear(tbody);
  if (!filtered.length) {
    const tr = el("tr");
    const td = el("td", null, "No records to display.");
    td.colSpan = 8;
    tr.appendChild(td);
    tbody.appendChild(tr);
    return;
  }
  for (const r of filtered) {
    const tr = el("tr");
    tr.append(
      el("td", null, r.assessment_type),
      el("td", null, r.assessment),
      el("td", null, r.course_label),
      el("td", null, r.section_code),
      el("td", null, r.teacher),
      el("td", null, r.total_marks),
      el("td", null, r.passing_marks),
      el("td", null, r.obtained_marks)
    );
    tbody.appendChild(tr);
  }
}

function renderSeating() {
  const tbody = document.getElementById("seating-table-body");
  clear(tbody);
  for (const row of state.seating) {
    const tr = el("tr");
    tr.append(
      el("td", null, row.exam_date),
      el("td", null, row.start_time),
      el("td", null, row.end_time),
      el("td", null, row.course),
      el("td", null, row.room),
      el("td", null, row.seat_no)
    );
    tbody.appendChild(tr);
  }
}

function renderTranscript() {
  if (!state.transcript) return;
  document.getElementById("transcript-summary-meta").textContent =
    `Cumulative CGPA: ${state.transcript.cumulative_cgpa} • Earned Credits: ${state.transcript.earned_credits} • ${state.transcript.academic_standing}`;
  const grid = document.getElementById("transcript-semesters-grid");
  clear(grid);
  for (const sem of state.transcript.semesters) {
    const card = el("div", "term-card");
    const head = el("div", "term-card-head");
    head.append(
      el("strong", null, sem.term),
      el("span", "pill pill-primary", `SGPA ${sem.sgpa} | CGPA ${sem.cgpa}`)
    );
    const wrap = el("div", "table-wrapper");
    const tbl = el("table", "edu-table");
    const thead = el("thead");
    const hr = el("tr");
    for (const h of ["Code", "Course Title", "Cr", "Grade"]) hr.appendChild(el("th", null, h));
    thead.appendChild(hr);
    const tb = el("tbody");
    for (const c of sem.courses) {
      const tr = el("tr");
      tr.append(
        el("td", null, c.code),
        el("td", null, c.title),
        el("td", null, c.credits),
        el("td", null, c.grade)
      );
      tb.appendChild(tr);
    }
    tbl.append(thead, tb);
    wrap.appendChild(tbl);
    card.append(head, wrap);
    grid.appendChild(card);
  }
}

function renderAdmitCard() {
  if (!state.student) return;
  const box = document.getElementById("admit-card-box");
  clear(box);
  box.append(
    el("h3", null, "UIT University — Official Examination Admit Card (Fall 2026)"),
    el("p", "card-subtitle", `Student: ${state.student.name} | Registration: ${state.student.student_id_display} | Section: ${state.student.section}`),
    el("p", "card-subtitle", `Program: ${state.student.program_structure} | Fee Clearance: ${state.student.fee_status}`)
  );
  const tbl = el("table", "edu-table");
  const thead = el("thead");
  const hr = el("tr");
  for (const h of ["Date", "Time", "Course", "Room", "Seat"]) hr.appendChild(el("th", null, h));
  thead.appendChild(hr);
  const tb = el("tbody");
  for (const row of state.seating) {
    const tr = el("tr");
    tr.append(
      el("td", null, row.exam_date),
      el("td", null, `${row.start_time} - ${row.end_time}`),
      el("td", null, row.course),
      el("td", null, row.room),
      el("td", null, row.seat_no)
    );
    tb.appendChild(tr);
  }
  tbl.append(thead, tb);
  box.appendChild(tbl);
}

function renderLedgerTable(tbody, rows) {
  clear(tbody);
  for (const r of rows) {
    const tr = el("tr");
    tr.append(
      el("td", null, r.description),
      el("td", null, r.fee_nature),
      el("td", null, r.session),
      el("td", null, r.date),
      el("td", null, Number(r.charging).toLocaleString()),
      el("td", null, Number(r.amount).toLocaleString()),
      el("td", null, Number(r.current_balance).toLocaleString())
    );
    tbody.appendChild(tr);
  }
}

function renderFees() {
  if (!state.fees || !state.student) return;
  document.getElementById("ledger-report-meta").textContent =
    `${state.student.name} (${state.student.student_id_display}) • Current Balance: PKR ${Number(state.fees.current_balance).toFixed(2)}`;
  renderLedgerTable(document.getElementById("full-ledger-body"), state.fees.ledger);

  const ch = state.fees.current_challan;
  document.getElementById("challan-meta").textContent =
    `Challan #${ch.challan_no} • ${ch.semester} • Status: ${ch.status} (Paid ${ch.paid_date})`;
  const wrap = document.getElementById("challan-breakdown-wrap");
  clear(wrap);
  const tbl = el("table", "edu-table");
  const thead = el("thead");
  const hr = el("tr");
  hr.append(el("th", null, "Fee Component"), el("th", null, "Amount (PKR)"));
  thead.appendChild(hr);
  const tb = el("tbody");
  for (const line of ch.breakdown) {
    const tr = el("tr");
    tr.append(el("td", null, line.item), el("td", null, Number(line.amount_pkr).toLocaleString()));
    tb.appendChild(tr);
  }
  const totalTr = el("tr");
  totalTr.append(el("td", null, "Net Payable (Paid)"), el("td", null, `PKR ${Number(ch.total_pkr).toLocaleString()}`));
  tb.appendChild(totalTr);
  tbl.append(thead, tb);
  wrap.appendChild(tbl);
}

function renderRoadmapAndPlo() {
  if (!state.roadmap) return;
  document.getElementById("roadmap-credits-meta").textContent =
    `Cr. Hrs Earned Total: ${state.roadmap.earned_credits} / ${state.roadmap.total_credits}`;
  const catBox = document.getElementById("roadmap-categories");
  clear(catBox);

  for (const group of state.roadmap.categories) {
    const det = el("details", "nav-accordion");
    det.open = true;
    const sum = el("summary", "menu-link menu-summary", group.category);
    det.appendChild(sum);
    const wrap = el("div", "table-wrapper");
    const tbl = el("table", "edu-table");
    const thead = el("thead");
    const hr = el("tr");
    for (const h of ["Session", "Course Code", "Course Title", "Prerequisite", "Status", "Cr. Hrs"]) {
      hr.appendChild(el("th", null, h));
    }
    thead.appendChild(hr);
    const tb = el("tbody");
    for (const c of group.courses) {
      const tr = el("tr");
      const tone =
        c.status === "Completed"
          ? "pill-success"
          : c.status === "In Progress"
          ? "pill-primary"
          : "pill-warning";
      const stTd = el("td");
      stTd.appendChild(el("span", `pill ${tone}`, c.status));
      tr.append(
        el("td", null, c.session),
        el("td", null, c.code),
        el("td", null, c.title),
        el("td", null, c.prereq),
        stTd,
        el("td", null, c.credits)
      );
      tb.appendChild(tr);
    }
    tbl.append(thead, tb);
    wrap.appendChild(tbl);
    det.appendChild(wrap);
    catBox.appendChild(det);
  }

  const ploBody = document.getElementById("plo-table-body");
  clear(ploBody);
  for (const row of state.roadmap.plo_rows) {
    const tr = el("tr");
    tr.append(
      el("td", null, row.semester),
      el("td", null, row.course),
      el("td", null, row.faculty),
      el("td", null, row.credits),
      el("td", null, `${row.so1}%`),
      el("td", null, `${row.so2}%`),
      el("td", null, `${row.so3}%`),
      el("td", null, `${row.so4}%`)
    );
    ploBody.appendChild(tr);
  }
}

/* ---------- Todo List CRUD ---------- */
function renderTodos() {
  const tbody = document.getElementById("todo-table-body");
  clear(tbody);
  if (!state.todos.length) {
    const tr = el("tr");
    const td = el("td", null, "No records to display.");
    td.colSpan = 7;
    tr.appendChild(td);
    tbody.appendChild(tr);
  } else {
    for (const item of state.todos) {
      const tr = el("tr");
      const priTone =
        item.priority === "High"
          ? "pill-danger"
          : item.priority === "Medium"
          ? "pill-warning"
          : "pill-primary";
      const priTd = el("td");
      priTd.appendChild(el("span", `pill ${priTone}`, item.priority));

      const delTd = el("td");
      const delBtn = el("button", "btn btn-danger btn-sm", "Delete");
      delBtn.type = "button";
      delBtn.addEventListener("click", async () => {
        const res = await apiJson(`/api/portal/todos/${item.todo_id}`, { method: "DELETE" });
        state.todos = res.todos;
        renderTodos();
        renderDashboardTodos(state.todos);
      });
      delTd.appendChild(delBtn);

      tr.append(
        el("td", null, item.task),
        el("td", null, item.due_date),
        el("td", null, item.created_date),
        el("td", null, item.active ? "Active" : "Inactive"),
        el("td", null, item.status),
        priTd,
        delTd
      );
      tbody.appendChild(tr);
    }
  }
  renderDashboardTodos(state.todos);
}

/* ---------- Added Feature: What-If CGPA Simulator ---------- */
function renderSimulatorInputs() {
  const box = document.getElementById("simulator-course-inputs");
  clear(box);
  for (const c of state.courses) {
    if (!state.simGrades[c.code]) state.simGrades[c.code] = c.current_grade;
    const row = el("div", "sim-course-row");
    const left = el("div");
    left.append(
      el("div", "course-title-main", `${c.code} — ${c.title}`),
      el("div", "course-timings", `${c.credits} Credit Hr${c.credits > 1 ? "s" : ""} • ${c.instructor}`)
    );
    const select = el("select", "form-control");
    select.setAttribute("aria-label", `Projected grade for ${c.code}`);
    for (const g of GRADE_OPTIONS) select.appendChild(new Option(g, g));
    select.value = state.simGrades[c.code];
    select.addEventListener("change", () => {
      state.simGrades[c.code] = select.value;
      runSimulation();
    });
    row.append(left, select);
    box.appendChild(row);
  }
}

async function runSimulation() {
  const result = await apiJson("/api/portal/simulate-gpa", {
    method: "POST",
    body: JSON.stringify({ grades: state.simGrades }),
  });
  document.getElementById("sim-sgpa").textContent = Number(result.projected_sgpa).toFixed(2);
  document.getElementById("sim-cgpa").textContent = Number(result.projected_cgpa).toFixed(2);
  const sign = result.delta_cgpa >= 0 ? "+" : "";
  const deltaPill = document.getElementById("sim-delta");
  deltaPill.textContent = `${sign}${Number(result.delta_cgpa).toFixed(2)}`;
  deltaPill.className = `pill ${result.delta_cgpa >= 0 ? "pill-success" : "pill-danger"}`;
  document.getElementById("sim-standing").textContent = result.projected_standing;
  document.getElementById("sim-progress-fill").style.width =
    `${Math.min(100, (result.projected_cgpa / 4.0) * 100).toFixed(1)}%`;
  document.getElementById("sim-credits-caption").textContent =
    `Based on ${result.total_semester_credits} Fall 2026 + 68 prior = ${result.total_cumulative_credits} cumulative credits.`;

  const list = document.getElementById("sim-breakdown-list");
  clear(list);
  for (const item of result.breakdown) {
    const row = el("div", "sim-break-row");
    row.append(
      el("span", null, `${item.code} (${item.grade}, ${item.credits} Cr)`),
      el("strong", null, `${Number(item.quality_points).toFixed(2)} pts`)
    );
    list.appendChild(row);
  }
}

/* ---------- Added Feature: CSE-301 Lab Tracker ---------- */
function renderLabs() {
  const completed = state.labs.filter((l) => l.status === "Completed").length;
  const total = state.labs.length || 11;
  document.getElementById("labs-count-pill").textContent = `${completed} / ${total} Completed`;
  document.getElementById("labs-progress-fill").style.width = `${((completed / total) * 100).toFixed(1)}%`;
  document.getElementById("dashboard-labs-summary").textContent = `${completed} / ${total} labs completed`;

  const tbody = document.getElementById("labs-table-body");
  clear(tbody);
  for (const lab of state.labs) {
    const tr = el("tr");

    const infoTd = el("td");
    infoTd.append(
      el("div", "course-title-main", lab.title),
      el("div", "course-timings", `${lab.topic} • Deliverables: ${lab.deliverables}`)
    );

    const tone =
      lab.status === "Completed"
        ? "pill-success"
        : lab.status === "In Progress"
        ? "pill-warning"
        : "pill-primary";
    const statusTd = el("td");
    statusTd.appendChild(el("span", `pill ${tone}`, lab.status));

    const ctrlTd = el("td");
    const ctrlWrap = el("div", "lab-controls");
    const sel = el("select", "form-control");
    for (const opt of ["Completed", "In Progress", "Pending"]) sel.appendChild(new Option(opt, opt));
    sel.value = lab.status;

    const noteInput = el("input", "form-control");
    noteInput.type = "text";
    noteInput.placeholder = "Submission note...";
    noteInput.value = lab.notes || "";

    const saveLab = async () => {
      const updated = await apiJson(`/api/portal/labs/${lab.lab_id}`, {
        method: "PATCH",
        body: JSON.stringify({ status: sel.value, notes: noteInput.value }),
      });
      lab.status = updated.lab.status;
      lab.notes = updated.lab.notes;
      renderLabs();
    };
    sel.addEventListener("change", saveLab);
    noteInput.addEventListener("change", saveLab);

    ctrlWrap.append(sel, noteInput);
    ctrlTd.appendChild(ctrlWrap);

    tr.append(el("td", null, `Lab ${lab.lab_id}`), infoTd, statusTd, ctrlTd);
    tbody.appendChild(tr);
  }
}

/* ---------- Bootstrap Authenticated Portal ---------- */
async function loadPortalData() {
  const [ov, courses, tt, assess, seat, fees, trans, road, todos, labs] = await Promise.all([
    apiJson("/api/portal/overview"),
    apiJson("/api/portal/courses"),
    apiJson("/api/portal/timetable"),
    apiJson("/api/portal/assessments"),
    apiJson("/api/portal/seating"),
    apiJson("/api/portal/fees"),
    apiJson("/api/portal/transcript"),
    apiJson("/api/portal/roadmap"),
    apiJson("/api/portal/todos"),
    apiJson("/api/portal/labs"),
  ]);
  state.overview = ov;
  state.student = ov.student;
  state.courses = courses.courses;
  state.timetable = tt.slots;
  state.assessments = assess;
  state.seating = seat.seating;
  state.fees = fees;
  state.transcript = trans;
  state.roadmap = road;
  state.todos = todos.todos;
  state.labs = labs.labs;

  renderDashboard();
  renderAttendance();
  renderTimetable();
  renderAssessments();
  renderSeating();
  renderTranscript();
  renderAdmitCard();
  renderFees();
  renderRoadmapAndPlo();
  renderTodos();
  renderSimulatorInputs();
  await runSimulation();
  renderLabs();
  switchView("dashboard");
}

async function handleSignIn(studentId, password) {
  const errNode = document.getElementById("login-error");
  errNode.hidden = true;
  try {
    await apiJson("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ student_id: studentId, password }),
    });
    document.getElementById("login-view").hidden = true;
    document.getElementById("portal-shell").hidden = false;
    await loadPortalData();
  } catch (err) {
    errNode.textContent = err.message;
    errNode.hidden = false;
  }
}

function wireEvents() {
  initDialogClosedByFallback();
  syncProfileThemeButtons();

  document.getElementById("login-form").addEventListener("submit", (e) => {
    e.preventDefault();
    handleSignIn(
      document.getElementById("login-student-id").value,
      document.getElementById("login-password").value
    );
  });

  document.getElementById("demo-login-btn").addEventListener("click", () => {
    handleSignIn("24SP-038-SE", "uitu2026");
  });

  document.addEventListener("click", (e) => {
    const viewBtn = e.target.closest("[data-view]");
    if (viewBtn) {
      e.preventDefault();
      switchView(viewBtn.dataset.view);
    }
  });

  document.getElementById("nav-course-restricted").addEventListener("click", () => {
    document.getElementById("restricted-dialog").showModal();
  });

  document.getElementById("aside-toggle-btn").addEventListener("click", () => {
    document.getElementById("portal-shell").classList.toggle("is-collapsed");
  });

  document.getElementById("mobile-menu-btn").addEventListener("click", () => {
    document.getElementById("portal-shell").classList.add("mobile-nav-open");
    document.getElementById("sidebar-backdrop").hidden = false;
  });

  document.getElementById("sidebar-backdrop").addEventListener("click", closeMobileSidebar);
  document.getElementById("theme-toggle-btn").addEventListener("click", toggleTwoStateScheme);

  document.getElementById("user-profile-trigger").addEventListener("click", () => {
    syncProfileThemeButtons();
    document.getElementById("profile-dialog").showModal();
  });

  for (const btn of document.querySelectorAll("[data-scheme]")) {
    btn.addEventListener("click", () => applyScheme(btn.dataset.scheme));
  }

  for (const btn of document.querySelectorAll("[data-profile-nav]")) {
    btn.addEventListener("click", () => {
      document.getElementById("profile-dialog").close();
      switchView(btn.dataset.profileNav);
    });
  }

  document.getElementById("sign-out-btn").addEventListener("click", () => {
    document.getElementById("profile-dialog").close();
    document.getElementById("portal-shell").hidden = true;
    document.getElementById("login-view").hidden = false;
  });

  document.getElementById("tt-mode-smart").addEventListener("click", () => {
    state.timetableMode = "smart";
    renderTimetable();
  });

  document.getElementById("tt-mode-classic").addEventListener("click", () => {
    state.timetableMode = "classic";
    renderTimetable();
  });

  document.getElementById("filter-session").addEventListener("change", renderAssessments);
  document.getElementById("filter-course").addEventListener("change", renderAssessments);

  document.getElementById("att-sim-attend").addEventListener("input", updateAttendanceModalProjection);
  document.getElementById("att-sim-miss").addEventListener("input", updateAttendanceModalProjection);

  for (const btn of document.querySelectorAll("[data-preset]")) {
    btn.addEventListener("click", () => {
      const preset = btn.dataset.preset;
      for (const c of state.courses) {
        if (preset === "all-a") state.simGrades[c.code] = "A";
        else if (preset === "safe-b") state.simGrades[c.code] = "B";
        else state.simGrades[c.code] = c.current_grade;
      }
      renderSimulatorInputs();
      runSimulation();
    });
  }

  document.getElementById("todo-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const taskInput = document.getElementById("todo-task");
    const res = await apiJson("/api/portal/todos", {
      method: "POST",
      body: JSON.stringify({
        task: taskInput.value,
        due_date: document.getElementById("todo-due").value,
        active: document.getElementById("todo-active").checked,
        status: document.getElementById("todo-status").value,
        priority: document.getElementById("todo-priority").value,
      }),
    });
    state.todos = res.todos;
    taskInput.value = "";
    renderTodos();
  });

  for (const id of ["print-transcript-btn", "print-admit-btn", "print-challan-btn"]) {
    document.getElementById(id).addEventListener("click", () => window.print());
  }

  document.getElementById("scroll-top-btn").addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
}

wireEvents();
