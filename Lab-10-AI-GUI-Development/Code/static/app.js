/**
 * UITU Student Portal Client (CSE-301 Lab 10)
 * Vanilla ES Module — Zero External CDNs, Strict XSS-Safe DOM Construction.
 */

const GRADE_OPTIONS = ["A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "F"];
const LAB_STATUS_OPTIONS = ["Completed", "In Progress", "Pending"];

const state = {
  authenticated: false,
  student: null,
  courses: [],
  labs: [],
  selectedGrades: {},
  activeTabId: "tab-overview",
};

/**
 * Create a DOM element safely using textContent and explicit attributes.
 */
function el(tag, options = {}) {
  const node = document.createElement(tag);
  if (options.className) {
    node.className = options.className;
  }
  if (options.text !== undefined) {
    node.textContent = String(options.text);
  }
  if (options.attrs) {
    for (const [key, val] of Object.entries(options.attrs)) {
      node.setAttribute(key, String(val));
    }
  }
  return node;
}

function clearNode(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
}

async function apiRequest(url, options = {}) {
  const config = {
    headers: { "Content-Type": "application/json" },
    ...options,
  };
  const response = await fetch(url, config);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || `Request failed (${response.status})`);
  }
  return data;
}

/* ---------------- Theme Management (Light / Dark) ---------------- */

function getSystemPrefersDark() {
  return Boolean(
    window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
  );
}

function getEffectiveTheme() {
  const explicit = document.documentElement.getAttribute("data-theme");
  if (explicit === "light" || explicit === "dark") {
    return explicit;
  }
  return getSystemPrefersDark() ? "dark" : "light";
}

function applyTheme(mode) {
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (mode === "light" || mode === "dark") {
    document.documentElement.setAttribute("data-theme", mode);
    if (meta) {
      meta.setAttribute("content", mode);
    }
    try {
      localStorage.setItem("uitu-portal-theme", mode);
    } catch (_err) {
      /* Ignore storage failure */
    }
  } else {
    document.documentElement.removeAttribute("data-theme");
    if (meta) {
      meta.setAttribute("content", "light dark");
    }
    try {
      localStorage.removeItem("uitu-portal-theme");
    } catch (_err) {
      /* Ignore storage failure */
    }
  }
  updateThemeButtonLabel();
}

function updateThemeButtonLabel() {
  const labelEl = document.getElementById("theme-toggle-label");
  if (!labelEl) {
    return;
  }
  const current = getEffectiveTheme();
  labelEl.textContent = current === "dark" ? "Light Mode" : "Dark Mode";
}

function setupThemeToggle() {
  updateThemeButtonLabel();
  const btn = document.getElementById("theme-toggle-btn");
  if (!btn) {
    return;
  }
  btn.addEventListener("click", () => {
    const next = getEffectiveTheme() === "dark" ? "light" : "dark";
    applyTheme(next);
  });
}

/* ---------------- Accessible Tab Navigation ---------------- */

function selectTab(tabId) {
  const tabs = Array.from(document.querySelectorAll('#portal-tablist [role="tab"]'));
  const panels = Array.from(document.querySelectorAll('[role="tabpanel"]'));

  for (const tab of tabs) {
    const isTarget = tab.id === tabId;
    tab.setAttribute("aria-selected", String(isTarget));
    tab.tabIndex = isTarget ? 0 : -1;
    if (isTarget) {
      tab.scrollIntoView({ block: "nearest", inline: "nearest" });
    }
  }

  for (const panel of panels) {
    const ownerTab = document.getElementById(tabId);
    const targetPanelId = ownerTab ? ownerTab.getAttribute("data-panel") : "";
    panel.hidden = panel.id !== targetPanelId;
  }
  state.activeTabId = tabId;
}

function setupTabs() {
  const tablist = document.getElementById("portal-tablist");
  if (!tablist) {
    return;
  }
  const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));

  tablist.addEventListener("click", (event) => {
    const btn = event.target.closest('[role="tab"]');
    if (btn) {
      selectTab(btn.id);
    }
  });

  tablist.addEventListener("keydown", (event) => {
    const currentIndex = tabs.indexOf(document.activeElement);
    if (currentIndex === -1) {
      return;
    }
    let nextIndex = -1;
    if (event.key === "ArrowRight") {
      nextIndex = (currentIndex + 1) % tabs.length;
    } else if (event.key === "ArrowLeft") {
      nextIndex = (currentIndex - 1 + tabs.length) % tabs.length;
    } else if (event.key === "Home") {
      nextIndex = 0;
    } else if (event.key === "End") {
      nextIndex = tabs.length - 1;
    }
    if (nextIndex !== -1) {
      event.preventDefault();
      tabs[nextIndex].focus();
      selectTab(tabs[nextIndex].id);
    }
  });

  document.querySelectorAll("[data-jump-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetTab = btn.getAttribute("data-jump-tab");
      if (targetTab) {
        selectTab(targetTab);
      }
    });
  });
}

/* ---------------- View Rendering ---------------- */

function renderOverview(data) {
  const { student, kpis, notices } = data;
  state.student = student;

  document.getElementById("student-name-heading").textContent = student.name;
  document.getElementById("student-meta-line").textContent =
    `${student.student_id} • ${student.program} • ${student.semester}`;
  document.getElementById("student-section-chip").textContent =
    `Section: ${student.section}`;
  document.getElementById("student-advisor-chip").textContent =
    `Advisor: ${student.advisor}`;

  const kpiGrid = document.getElementById("overview-kpi-grid");
  clearNode(kpiGrid);

  const cards = [
    {
      label: "Cumulative CGPA",
      value: kpis.cgpa.toFixed(2),
      sub: `Prior SGPA: ${kpis.prior_sgpa.toFixed(2)}`,
    },
    {
      label: "Credit Hours",
      value: `${kpis.earned_credits} Earned`,
      sub: `${kpis.registered_credits} Registered (Fall 2026)`,
    },
    {
      label: "Fee Status",
      value: "Paid",
      sub: kpis.fee_status,
    },
    {
      label: "Attendance Alerts",
      value: `${kpis.low_attendance_count} Course`,
      sub: kpis.low_attendance_count > 0 ? "Below 75% threshold" : "All clear",
    },
    {
      label: "CSE-301 Labs",
      value: `${kpis.completed_labs} / ${kpis.total_labs}`,
      sub: "Interactive tracker synced",
    },
  ];

  for (const item of cards) {
    const card = el("div", { className: "kpi-card" });
    card.appendChild(el("span", { className: "kpi-label", text: item.label }));
    card.appendChild(el("strong", { className: "kpi-value tabular", text: item.value }));
    card.appendChild(el("span", { className: "kpi-sub", text: item.sub }));
    kpiGrid.appendChild(card);
  }

  const noticesList = document.getElementById("notices-list");
  clearNode(noticesList);
  for (const notice of notices) {
    const box = el("div", { className: "notice-item" });
    const top = el("div", { className: "notice-top" });
    top.appendChild(el("span", { text: `${notice.category} • ${notice.id}` }));
    top.appendChild(el("span", { text: notice.date }));
    box.appendChild(top);
    box.appendChild(el("h3", { className: "notice-title", text: notice.title }));
    box.appendChild(el("p", { className: "notice-detail", text: notice.detail }));
    noticesList.appendChild(box);
  }
}

function renderCourses(data) {
  state.courses = data.courses;
  const tbody = document.getElementById("courses-table-body");
  const alertBanner = document.getElementById("attendance-alert-banner");
  clearNode(tbody);

  const lowCourses = data.courses.filter((c) => c.low_attendance);
  if (lowCourses.length > 0) {
    const names = lowCourses.map((c) => `${c.code} (${c.attendance_pct}%)`).join(", ");
    alertBanner.textContent =
      `Attendance Warning (< 75%): ${names}. Contact your course instructor or advisor.`;
    alertBanner.hidden = false;
  } else {
    alertBanner.hidden = true;
  }

  for (const course of data.courses) {
    const tr = el("tr");
    const codeCell = el("th", { attrs: { scope: "row" }, text: course.code });
    tr.appendChild(codeCell);

    const titleCell = el("td");
    titleCell.appendChild(el("strong", { text: course.title }));
    titleCell.appendChild(el("div", { className: "muted-text", text: course.schedule_slot }));
    tr.appendChild(titleCell);

    tr.appendChild(el("td", { className: "tabular", text: `${course.credits} Cr` }));
    tr.appendChild(el("td", { text: course.instructor }));
    tr.appendChild(
      el("td", {
        className: "tabular",
        text: `${course.classes_attended} / ${course.classes_held}`,
      })
    );

    const attCell = el("td");
    const attWrap = el("div", { className: "att-cell" });
    attWrap.appendChild(el("span", { className: "tabular", text: `${course.attendance_pct}%` }));
    const track = el("div", { className: "progress-track" });
    const fill = el("div", { className: "progress-fill" });
    fill.style.width = `${Math.min(100, Math.max(0, course.attendance_pct))}%`;
    track.appendChild(fill);
    attWrap.appendChild(track);
    attCell.appendChild(attWrap);
    tr.appendChild(attCell);

    const statusCell = el("td");
    const badgeClass = course.low_attendance
      ? "pill-badge pill-danger"
      : "pill-badge pill-ok";
    const badgeText = course.low_attendance ? "< 75% Warning" : "Eligible";
    statusCell.appendChild(el("span", { className: badgeClass, text: badgeText }));
    tr.appendChild(statusCell);

    tbody.appendChild(tr);
  }
}

function renderTimetable(data) {
  const tbody = document.getElementById("timetable-table-body");
  clearNode(tbody);
  for (const slot of data.slots) {
    const tr = el("tr");
    tr.appendChild(el("th", { attrs: { scope: "row" }, text: slot.day }));
    tr.appendChild(el("td", { className: "tabular", text: slot.time }));
    const courseTd = el("td");
    courseTd.appendChild(el("strong", { text: slot.code }));
    courseTd.appendChild(el("div", { className: "muted-text", text: slot.title }));
    tr.appendChild(courseTd);
    tr.appendChild(el("td", { text: slot.room }));
    tbody.appendChild(tr);
  }
}

function renderFees(data) {
  const box = document.getElementById("challan-summary-box");
  clearNode(box);

  const c = data.current_challan;
  const headerLine = el("div", { className: "challan-line" });
  headerLine.appendChild(el("strong", { text: `Challan #${c.challan_no} (${c.semester})` }));
  headerLine.appendChild(el("span", { className: "pill-badge pill-ok", text: c.status }));
  box.appendChild(headerLine);

  const metaLine = el("div", { className: "challan-line" });
  metaLine.appendChild(el("span", { text: `Due: ${c.due_date}` }));
  metaLine.appendChild(el("span", { text: `Paid: ${c.paid_date}` }));
  box.appendChild(metaLine);

  for (const line of c.breakdown) {
    const row = el("div", { className: "challan-line" });
    row.appendChild(el("span", { text: line.item }));
    row.appendChild(
      el("span", {
        className: "tabular",
        text: `PKR ${line.amount_pkr.toLocaleString()}`,
      })
    );
    box.appendChild(row);
  }

  const totalLine = el("div", { className: "challan-line challan-total" });
  totalLine.appendChild(el("span", { text: "Total Verified Amount" }));
  totalLine.appendChild(
    el("span", {
      className: "tabular",
      text: `PKR ${c.total_pkr.toLocaleString()}`,
    })
  );
  box.appendChild(totalLine);

  const ledgerBody = document.getElementById("fees-ledger-body");
  clearNode(ledgerBody);
  for (const entry of data.ledger) {
    const tr = el("tr");
    tr.appendChild(el("th", { attrs: { scope: "row" }, text: entry.semester }));
    tr.appendChild(el("td", { className: "tabular", text: entry.challan_no }));
    tr.appendChild(
      el("td", {
        className: "tabular",
        text: entry.amount_pkr.toLocaleString(),
      })
    );
    const tdStatus = el("td");
    tdStatus.appendChild(el("span", { className: "pill-badge pill-ok", text: entry.status }));
    tr.appendChild(tdStatus);
    ledgerBody.appendChild(tr);
  }
}

function renderTranscript(data) {
  const summaryLine = document.getElementById("transcript-summary-line");
  summaryLine.textContent =
    `${data.student_name} (${data.student_id}) • ${data.program} • ` +
    `Earned Credits: ${data.earned_credits} • Cumulative CGPA: ${data.cumulative_cgpa.toFixed(2)}`;

  const container = document.getElementById("transcript-semesters-container");
  clearNode(container);

  for (const sem of data.semesters) {
    const card = el("section", { className: "semester-card" });
    const head = el("div", { className: "semester-header" });
    head.appendChild(el("strong", { text: `${sem.term} (${sem.status})` }));
    head.appendChild(
      el("span", {
        className: "pill-badge tabular",
        text: `SGPA: ${sem.sgpa.toFixed(2)} • ${sem.credits} Cr`,
      })
    );
    card.appendChild(head);

    const wrapper = el("div", { className: "table-wrapper" });
    const table = el("table");
    const thead = el("thead");
    const headRow = el("tr");
    for (const label of ["Code", "Course Title", "Credits", "Grade", "Points"]) {
      headRow.appendChild(el("th", { attrs: { scope: "col" }, text: label }));
    }
    thead.appendChild(headRow);
    table.appendChild(thead);

    const tbody = el("tbody");
    for (const c of sem.courses) {
      const tr = el("tr");
      tr.appendChild(el("th", { attrs: { scope: "row" }, text: c.code }));
      tr.appendChild(el("td", { text: c.title }));
      tr.appendChild(el("td", { className: "tabular", text: c.credits }));
      tr.appendChild(el("td", { text: c.grade }));
      tr.appendChild(el("td", { className: "tabular", text: c.points.toFixed(2) }));
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    wrapper.appendChild(table);
    card.appendChild(wrapper);
    container.appendChild(card);
  }
}

/* ---------------- Added Feature 1: What-If CGPA Simulator ---------------- */

function renderSimulatorControls() {
  const list = document.getElementById("simulator-courses-list");
  clearNode(list);

  for (const course of state.courses) {
    if (!state.selectedGrades[course.code]) {
      state.selectedGrades[course.code] = course.current_grade;
    }

    const row = el("div", { className: "sim-course-row" });
    const meta = el("div", { className: "sim-course-meta" });
    meta.appendChild(el("strong", { text: `${course.code} — ${course.title}` }));
    meta.appendChild(
      el("span", {
        text: `${course.credits} Credit Hours • Instructor: ${course.instructor}`,
      })
    );
    row.appendChild(meta);

    const select = el("select", {
      className: "sim-select",
      attrs: {
        "aria-label": `Projected grade for ${course.code}`,
        "data-course-code": course.code,
      },
    });
    for (const grade of GRADE_OPTIONS) {
      const opt = el("option", { text: grade, attrs: { value: grade } });
      if (grade === state.selectedGrades[course.code]) {
        opt.selected = true;
      }
      select.appendChild(opt);
    }
    select.addEventListener("change", () => {
      state.selectedGrades[course.code] = select.value;
      runGpaSimulation();
    });
    row.appendChild(select);
    list.appendChild(row);
  }
}

async function runGpaSimulation() {
  if (state.courses.length === 0) {
    return;
  }
  const result = await apiRequest("/api/portal/simulate-gpa", {
    method: "POST",
    body: JSON.stringify({ grades: state.selectedGrades }),
  });

  document.getElementById("sim-sgpa-value").textContent =
    result.projected_sgpa.toFixed(2);
  document.getElementById("sim-cgpa-value").textContent =
    result.projected_cgpa.toFixed(2);

  const deltaEl = document.getElementById("sim-delta-badge");
  const sign = result.delta_cgpa >= 0 ? "+" : "";
  deltaEl.textContent = `${sign}${result.delta_cgpa.toFixed(2)}`;
  deltaEl.className =
    result.delta_cgpa >= 0
      ? "pill-badge pill-ok tabular"
      : "pill-badge pill-warn tabular";

  document.getElementById("sim-standing-value").textContent =
    result.projected_standing;
  const pct = Math.min(100, Math.max(0, (result.projected_cgpa / 4.0) * 100));
  document.getElementById("sim-cgpa-bar").style.width = `${pct}%`;
  document.getElementById("sim-credits-caption").textContent =
    `Based on ${result.total_semester_credits} current + ` +
    `68 prior = ${result.total_cumulative_credits} cumulative credits.`;

  const breakdownBox = document.getElementById("sim-breakdown-list");
  clearNode(breakdownBox);
  for (const row of result.breakdown) {
    const item = el("div", { className: "sim-breakdown-item" });
    item.appendChild(el("span", { text: `${row.code} (${row.grade}, ${row.credits} Cr)` }));
    item.appendChild(
      el("strong", {
        className: "tabular",
        text: `${row.quality_points.toFixed(2)} pts`,
      })
    );
    breakdownBox.appendChild(item);
  }
}

function setupSimulatorPresets() {
  document.querySelectorAll("[data-sim-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const preset = btn.getAttribute("data-sim-preset");
      for (const course of state.courses) {
        if (preset === "all-a") {
          state.selectedGrades[course.code] = "A";
        } else if (preset === "safe-b") {
          state.selectedGrades[course.code] = "B";
        } else {
          state.selectedGrades[course.code] = course.current_grade;
        }
      }
      renderSimulatorControls();
      runGpaSimulation();
    });
  });
}

/* ---------------- Added Feature 2: CSE-301 Lab Tracker ---------------- */

function statusBadgeClass(labStatus) {
  if (labStatus === "Completed") {
    return "pill-badge pill-ok";
  }
  if (labStatus === "In Progress") {
    return "pill-badge pill-warn";
  }
  return "pill-badge";
}

function renderLabs(data) {
  state.labs = data.labs;
  const counterEl = document.getElementById("labs-counter-badge");
  counterEl.textContent = `${data.completed_count} / ${data.total_count} Completed`;

  const pct = (data.completed_count / Math.max(1, data.total_count)) * 100;
  document.getElementById("labs-progress-bar").style.width = `${pct}%`;

  const tbody = document.getElementById("labs-table-body");
  clearNode(tbody);

  for (const lab of data.labs) {
    const tr = el("tr");
    tr.appendChild(el("th", { attrs: { scope: "row" }, text: `Lab ${lab.lab_id}` }));

    const topicTd = el("td");
    topicTd.appendChild(el("strong", { text: lab.title }));
    topicTd.appendChild(
      el("div", {
        className: "muted-text",
        text: `${lab.topic} • Deliverables: ${lab.deliverables}`,
      })
    );
    tr.appendChild(topicTd);

    const statusTd = el("td");
    statusTd.appendChild(
      el("span", {
        className: statusBadgeClass(lab.status),
        text: lab.status,
      })
    );
    tr.appendChild(statusTd);

    const controlTd = el("td");
    const controlWrap = el("div", { className: "lab-controls" });
    const select = el("select", {
      className: "lab-status-select",
      attrs: { "aria-label": `Status for Lab ${lab.lab_id}` },
    });
    for (const optionText of LAB_STATUS_OPTIONS) {
      const opt = el("option", { text: optionText, attrs: { value: optionText } });
      if (optionText === lab.status) {
        opt.selected = true;
      }
      select.appendChild(opt);
    }

    const notesInput = el("input", {
      className: "lab-notes-input",
      attrs: {
        type: "text",
        placeholder: "Add submission note...",
        value: lab.notes || "",
        "aria-label": `Notes for Lab ${lab.lab_id}`,
      },
    });

    const saveLabUpdate = async () => {
      const updated = await apiRequest(`/api/portal/labs/${lab.lab_id}`, {
        method: "PATCH",
        body: JSON.stringify({
          status: select.value,
          notes: notesInput.value,
        }),
      });
      const feedback = document.getElementById("labs-feedback");
      feedback.textContent =
        `Updated Lab ${lab.lab_id} to "${updated.lab.status}" ` +
        `(${updated.completed_count}/${updated.total_count} completed).`;
      feedback.hidden = false;
      const refreshed = await apiRequest("/api/portal/labs");
      renderLabs(refreshed);
      const overview = await apiRequest("/api/portal/overview");
      renderOverview(overview);
    };

    select.addEventListener("change", saveLabUpdate);
    notesInput.addEventListener("change", saveLabUpdate);

    controlWrap.appendChild(select);
    controlWrap.appendChild(notesInput);
    controlTd.appendChild(controlWrap);
    tr.appendChild(controlTd);

    tbody.appendChild(tr);
  }
}

/* ---------------- Portal Data Hydration & Auth ---------------- */

async function loadPortalData() {
  const [overview, courses, timetable, fees, transcript, labs] = await Promise.all([
    apiRequest("/api/portal/overview"),
    apiRequest("/api/portal/courses"),
    apiRequest("/api/portal/timetable"),
    apiRequest("/api/portal/fees"),
    apiRequest("/api/portal/transcript"),
    apiRequest("/api/portal/labs"),
  ]);

  renderOverview(overview);
  renderCourses(courses);
  renderTimetable(timetable);
  renderFees(fees);
  renderTranscript(transcript);
  renderLabs(labs);
  renderSimulatorControls();
  await runGpaSimulation();
}

async function performLogin(studentId, password) {
  const errorBox = document.getElementById("login-error");
  errorBox.hidden = true;
  try {
    const res = await apiRequest("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ student_id: studentId, password }),
    });
    state.authenticated = Boolean(res.authenticated);
    document.getElementById("login-view").hidden = true;
    document.getElementById("portal-workspace").hidden = false;
    document.getElementById("sign-out-btn").hidden = false;
    document.getElementById("session-pill").textContent =
      `${res.student.student_id} • Active`;
    await loadPortalData();
    selectTab("tab-overview");
  } catch (err) {
    errorBox.textContent = err.message;
    errorBox.hidden = false;
  }
}

function setupAuthControls() {
  const form = document.getElementById("login-form");
  const demoBtn = document.getElementById("demo-login-btn");
  const signOutBtn = document.getElementById("sign-out-btn");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const idVal = document.getElementById("student-id-input").value;
    const passVal = document.getElementById("password-input").value;
    performLogin(idVal, passVal);
  });

  demoBtn.addEventListener("click", () => {
    document.getElementById("student-id-input").value = "24sp-038-se";
    document.getElementById("password-input").value = "uitu2026";
    performLogin("24sp-038-se", "uitu2026");
  });

  signOutBtn.addEventListener("click", () => {
    state.authenticated = false;
    document.getElementById("portal-workspace").hidden = true;
    document.getElementById("login-view").hidden = false;
    document.getElementById("sign-out-btn").hidden = true;
    document.getElementById("session-pill").textContent = "Signed Out";
  });
}

function setupPrintActions() {
  const printTranscriptBtn = document.getElementById("print-transcript-btn");
  const overviewPrintBtn = document.getElementById("overview-print-btn");
  const printChallanBtn = document.getElementById("print-challan-btn");

  printTranscriptBtn.addEventListener("click", () => {
    window.print();
  });

  overviewPrintBtn.addEventListener("click", () => {
    selectTab("tab-transcript");
    window.print();
  });

  printChallanBtn.addEventListener("click", () => {
    window.print();
  });
}

function init() {
  setupThemeToggle();
  setupTabs();
  setupAuthControls();
  setupSimulatorPresets();
  setupPrintActions();
}

init();
