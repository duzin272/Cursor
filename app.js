const STORAGE_KEY = "riskops-console-state-v1";

const riskStatuses = ["Identified", "Mitigating", "Monitoring", "Accepted"];
const incidentStatuses = ["Open", "Investigating", "Resolved"];

const seedState = {
  risks: [
    {
      id: "risk-1",
      title: "Third-party payment processor concentration",
      category: "Vendor",
      owner: "Finance Ops",
      likelihood: 4,
      impact: 5,
      mitigation: "Qualify a backup processor and rehearse failover.",
      dueDate: "2026-05-09",
      status: "Mitigating",
    },
    {
      id: "risk-2",
      title: "Privileged access review backlog",
      category: "Cyber",
      owner: "Security",
      likelihood: 3,
      impact: 5,
      mitigation: "Automate quarterly access recertification workflow.",
      dueDate: "2026-04-23",
      status: "Identified",
    },
    {
      id: "risk-3",
      title: "Regional warehouse weather disruption",
      category: "Operational",
      owner: "Supply Chain",
      likelihood: 4,
      impact: 4,
      mitigation: "Shift safety stock and update crisis playbook.",
      dueDate: "2026-05-18",
      status: "Monitoring",
    },
    {
      id: "risk-4",
      title: "Delayed evidence collection for ISO audits",
      category: "Compliance",
      owner: "Internal Audit",
      likelihood: 2,
      impact: 4,
      mitigation: "Introduce monthly evidence requests and reminders.",
      dueDate: "2026-04-27",
      status: "Mitigating",
    },
  ],
  incidents: [
    {
      id: "incident-1",
      title: "API latency spike",
      severity: "High",
      owner: "Platform",
      summary: "Latency exceeded SLA in the checkout service for 18 minutes.",
      riskId: "risk-1",
      status: "Investigating",
      createdAt: "2026-04-11",
    },
    {
      id: "incident-2",
      title: "Unexpected admin MFA reset",
      severity: "Critical",
      owner: "Security",
      summary: "Admin account reset without validated service ticket.",
      riskId: "risk-2",
      status: "Open",
      createdAt: "2026-04-12",
    },
  ],
  controls: [
    {
      id: "control-1",
      name: "Quarterly access certification",
      framework: "ISO 27001",
      owner: "Security",
      effectiveness: "Moderate",
      nextReview: "2026-04-20",
    },
    {
      id: "control-2",
      name: "Critical vendor continuity review",
      framework: "SOC 2",
      owner: "Procurement",
      effectiveness: "Strong",
      nextReview: "2026-05-05",
    },
    {
      id: "control-3",
      name: "Incident command simulation",
      framework: "NIST CSF",
      owner: "Platform",
      effectiveness: "Weak",
      nextReview: "2026-04-18",
    },
  ],
};

const elements = {
  kpiGrid: document.querySelector("#kpi-grid"),
  heatmap: document.querySelector("#heatmap"),
  riskTable: document.querySelector("#risk-table-body"),
  incidentTable: document.querySelector("#incident-table-body"),
  controlTable: document.querySelector("#control-table-body"),
  riskSearch: document.querySelector("#risk-search"),
  riskStatusFilter: document.querySelector("#risk-status-filter"),
  riskCategoryFilter: document.querySelector("#risk-category-filter"),
  riskForm: document.querySelector("#risk-form"),
  incidentForm: document.querySelector("#incident-form"),
  controlForm: document.querySelector("#control-form"),
  incidentRiskLink: document.querySelector("#incident-risk-link"),
  exportButton: document.querySelector("#export-json"),
  resetButton: document.querySelector("#reset-demo"),
};

let state = loadState();

function loadState() {
  const stored = window.localStorage.getItem(STORAGE_KEY);
  if (!stored) {
    return cloneData(seedState);
  }

  try {
    const parsed = JSON.parse(stored);
    return {
      risks: Array.isArray(parsed.risks) ? parsed.risks : cloneData(seedState.risks),
      incidents: Array.isArray(parsed.incidents)
        ? parsed.incidents
        : cloneData(seedState.incidents),
      controls: Array.isArray(parsed.controls)
        ? parsed.controls
        : cloneData(seedState.controls),
    };
  } catch (error) {
    console.warn("Falling back to seed data after storage parse failure.", error);
    return cloneData(seedState);
  }
}

function saveState() {
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function init() {
  bindEvents();
  render();
}

function bindEvents() {
  elements.riskSearch.addEventListener("input", renderRiskTable);
  elements.riskStatusFilter.addEventListener("change", renderRiskTable);
  elements.riskCategoryFilter.addEventListener("change", renderRiskTable);

  elements.riskForm.addEventListener("submit", handleRiskSubmit);
  elements.incidentForm.addEventListener("submit", handleIncidentSubmit);
  elements.controlForm.addEventListener("submit", handleControlSubmit);

  elements.riskTable.addEventListener("click", handleRiskActions);
  elements.incidentTable.addEventListener("click", handleIncidentActions);
  elements.controlTable.addEventListener("click", handleControlActions);

  elements.exportButton.addEventListener("click", exportSnapshot);
  elements.resetButton.addEventListener("click", resetDemoData);
}

function render() {
  populateRiskFilters();
  populateRiskOptions();
  renderKpis();
  renderHeatmap();
  renderRiskTable();
  renderIncidentTable();
  renderControlTable();
}

function populateRiskFilters() {
  const selectedStatus = elements.riskStatusFilter.value || "all";
  const selectedCategory = elements.riskCategoryFilter.value || "all";
  const categories = [...new Set(state.risks.map((risk) => risk.category))].sort();

  elements.riskStatusFilter.innerHTML = [
    '<option value="all">All statuses</option>',
    ...riskStatuses.map(
      (status) =>
        `<option value="${escapeHtml(status)}"${status === selectedStatus ? " selected" : ""}>${escapeHtml(status)}</option>`,
    ),
  ].join("");

  elements.riskCategoryFilter.innerHTML = [
    '<option value="all">All categories</option>',
    ...categories.map(
      (category) =>
        `<option value="${escapeHtml(category)}"${category === selectedCategory ? " selected" : ""}>${escapeHtml(category)}</option>`,
    ),
  ].join("");
}

function populateRiskOptions() {
  const selectedRiskId = elements.incidentRiskLink.value || "none";
  elements.incidentRiskLink.innerHTML = [
    '<option value="none">No linked risk</option>',
    ...state.risks.map(
      (risk) =>
        `<option value="${escapeHtml(risk.id)}"${risk.id === selectedRiskId ? " selected" : ""}>${escapeHtml(risk.title)}</option>`,
    ),
  ].join("");
}

function renderKpis() {
  const totalExposure = state.risks.reduce(
    (sum, risk) => sum + risk.likelihood * risk.impact,
    0,
  );
  const criticalRisks = state.risks.filter((risk) => getExposureLevel(risk) === "Critical").length;
  const openIncidents = state.incidents.filter((incident) => incident.status !== "Resolved").length;
  const overdueActions = countOverdueActions();
  const averageExposure = state.risks.length
    ? (totalExposure / state.risks.length).toFixed(1)
    : "0.0";

  const kpis = [
    {
      label: "Registered risks",
      value: state.risks.length,
      detail: `${criticalRisks} critical exposure items`,
    },
    {
      label: "Average exposure score",
      value: averageExposure,
      detail: "Likelihood x impact across portfolio",
    },
    {
      label: "Open incidents",
      value: openIncidents,
      detail: "Open plus investigating incidents",
    },
    {
      label: "Overdue actions",
      value: overdueActions,
      detail: "Risk mitigations and control reviews past due",
    },
  ];

  elements.kpiGrid.innerHTML = kpis
    .map(
      (kpi) => `
        <article class="kpi-card">
          <p>${escapeHtml(kpi.label)}</p>
          <span class="kpi-value">${escapeHtml(String(kpi.value))}</span>
          <p>${escapeHtml(kpi.detail)}</p>
        </article>
      `,
    )
    .join("");
}

function renderHeatmap() {
  const cells = ['<div class="heatmap-label">Impact / Likelihood</div>'];

  for (let likelihood = 1; likelihood <= 5; likelihood += 1) {
    cells.push(`<div class="heatmap-label">L${likelihood}</div>`);
  }

  for (let impact = 5; impact >= 1; impact -= 1) {
    cells.push(`<div class="heatmap-label">I${impact}</div>`);

    for (let likelihood = 1; likelihood <= 5; likelihood += 1) {
      const count = state.risks.filter(
        (risk) => risk.likelihood === likelihood && risk.impact === impact,
      ).length;
      const heatClass = getHeatClass(likelihood * impact);

      cells.push(`
        <div class="heatmap-cell ${heatClass}">
          <strong>${count}</strong>
          <span class="muted">score ${likelihood * impact}</span>
        </div>
      `);
    }
  }

  elements.heatmap.innerHTML = cells.join("");
}

function renderRiskTable() {
  const search = elements.riskSearch.value.trim().toLowerCase();
  const statusFilter = elements.riskStatusFilter.value;
  const categoryFilter = elements.riskCategoryFilter.value;

  const filteredRisks = state.risks
    .filter((risk) => {
      const matchesSearch =
        !search ||
        risk.title.toLowerCase().includes(search) ||
        risk.owner.toLowerCase().includes(search);
      const matchesStatus = statusFilter === "all" || risk.status === statusFilter;
      const matchesCategory =
        categoryFilter === "all" || risk.category === categoryFilter;

      return matchesSearch && matchesStatus && matchesCategory;
    })
    .sort((left, right) => right.impact * right.likelihood - left.impact * left.likelihood);

  if (!filteredRisks.length) {
    elements.riskTable.innerHTML = `
      <tr>
        <td colspan="6" class="muted">No risks match the active filters.</td>
      </tr>
    `;
    return;
  }

  elements.riskTable.innerHTML = filteredRisks
    .map((risk) => {
      const score = risk.likelihood * risk.impact;
      const exposure = getExposureLevel(risk);
      const dueMeta = isPastDate(risk.dueDate) && risk.status !== "Accepted" ? "Overdue" : "On track";

      return `
        <tr>
          <td>
            <span class="table-primary">${escapeHtml(risk.title)}</span>
            <span class="table-meta">${escapeHtml(risk.category)} | ${escapeHtml(risk.mitigation)}</span>
          </td>
          <td>${escapeHtml(risk.owner)}</td>
          <td>
            <div class="stack">
              <span class="badge ${badgeClass(exposure)}">${escapeHtml(exposure)} (${score})</span>
              <span class="table-meta">L${risk.likelihood} x I${risk.impact}</span>
            </div>
          </td>
          <td><span class="badge ${badgeClass(risk.status)}">${escapeHtml(risk.status)}</span></td>
          <td>
            <span>${escapeHtml(formatDate(risk.dueDate))}</span>
            <span class="table-meta">${dueMeta}</span>
          </td>
          <td>
            <button class="secondary" data-action="advance-risk" data-id="${escapeHtml(risk.id)}">
              ${risk.status === "Accepted" ? "Re-open" : "Advance"}
            </button>
          </td>
        </tr>
      `;
    })
    .join("");
}

function renderIncidentTable() {
  if (!state.incidents.length) {
    elements.incidentTable.innerHTML = `
      <tr>
        <td colspan="5" class="muted">No incidents have been logged.</td>
      </tr>
    `;
    return;
  }

  elements.incidentTable.innerHTML = state.incidents
    .slice()
    .sort((left, right) => new Date(right.createdAt) - new Date(left.createdAt))
    .map((incident) => {
      const linkedRisk = state.risks.find((risk) => risk.id === incident.riskId);

      return `
        <tr>
          <td>
            <span class="table-primary">${escapeHtml(incident.title)}</span>
            <span class="table-meta">${escapeHtml(incident.summary)}</span>
          </td>
          <td><span class="badge ${badgeClass(incident.severity)}">${escapeHtml(incident.severity)}</span></td>
          <td>${linkedRisk ? escapeHtml(linkedRisk.title) : '<span class="muted">None</span>'}</td>
          <td><span class="badge ${badgeClass(incident.status)}">${escapeHtml(incident.status)}</span></td>
          <td>
            <button class="secondary" data-action="advance-incident" data-id="${escapeHtml(incident.id)}">
              ${incident.status === "Resolved" ? "Re-open" : "Advance"}
            </button>
          </td>
        </tr>
      `;
    })
    .join("");
}

function renderControlTable() {
  if (!state.controls.length) {
    elements.controlTable.innerHTML = `
      <tr>
        <td colspan="6" class="muted">No controls have been registered.</td>
      </tr>
    `;
    return;
  }

  elements.controlTable.innerHTML = state.controls
    .slice()
    .sort((left, right) => new Date(left.nextReview) - new Date(right.nextReview))
    .map((control) => {
      const reviewMeta = isPastDate(control.nextReview) ? "Review overdue" : "Scheduled";

      return `
        <tr>
          <td class="table-primary">${escapeHtml(control.name)}</td>
          <td>${escapeHtml(control.framework)}</td>
          <td>${escapeHtml(control.owner)}</td>
          <td><span class="badge ${badgeClass(control.effectiveness)}">${escapeHtml(control.effectiveness)}</span></td>
          <td>
            <span>${escapeHtml(formatDate(control.nextReview))}</span>
            <span class="table-meta">${reviewMeta}</span>
          </td>
          <td>
            <button class="secondary" data-action="review-control" data-id="${escapeHtml(control.id)}">
              Complete review
            </button>
          </td>
        </tr>
      `;
    })
    .join("");
}

function handleRiskSubmit(event) {
  event.preventDefault();
  const form = new FormData(event.currentTarget);

  state.risks.unshift({
    id: createId("risk"),
    title: String(form.get("title")).trim(),
    category: String(form.get("category")).trim(),
    owner: String(form.get("owner")).trim(),
    likelihood: clampScore(Number(form.get("likelihood"))),
    impact: clampScore(Number(form.get("impact"))),
    mitigation: String(form.get("mitigation")).trim(),
    dueDate: String(form.get("dueDate")),
    status: "Identified",
  });

  saveState();
  event.currentTarget.reset();
  render();
}

function handleIncidentSubmit(event) {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  const riskId = String(form.get("riskId"));

  state.incidents.unshift({
    id: createId("incident"),
    title: String(form.get("title")).trim(),
    severity: String(form.get("severity")),
    owner: String(form.get("owner")).trim(),
    summary: String(form.get("summary")).trim(),
    riskId: riskId === "none" ? "" : riskId,
    status: "Open",
    createdAt: todayIso(),
  });

  saveState();
  event.currentTarget.reset();
  populateRiskOptions();
  renderIncidentTable();
  renderKpis();
}

function handleControlSubmit(event) {
  event.preventDefault();
  const form = new FormData(event.currentTarget);

  state.controls.unshift({
    id: createId("control"),
    name: String(form.get("name")).trim(),
    framework: String(form.get("framework")).trim(),
    owner: String(form.get("owner")).trim(),
    effectiveness: String(form.get("effectiveness")),
    nextReview: String(form.get("nextReview")),
  });

  saveState();
  event.currentTarget.reset();
  renderControlTable();
  renderKpis();
}

function handleRiskActions(event) {
  const button = event.target.closest("button[data-action='advance-risk']");
  if (!button) {
    return;
  }

  const risk = state.risks.find((item) => item.id === button.dataset.id);
  if (!risk) {
    return;
  }

  const currentIndex = riskStatuses.indexOf(risk.status);
  risk.status = riskStatuses[(currentIndex + 1) % riskStatuses.length];
  saveState();
  render();
}

function handleIncidentActions(event) {
  const button = event.target.closest("button[data-action='advance-incident']");
  if (!button) {
    return;
  }

  const incident = state.incidents.find((item) => item.id === button.dataset.id);
  if (!incident) {
    return;
  }

  const currentIndex = incidentStatuses.indexOf(incident.status);
  incident.status = incidentStatuses[(currentIndex + 1) % incidentStatuses.length];
  saveState();
  renderKpis();
  renderIncidentTable();
}

function handleControlActions(event) {
  const button = event.target.closest("button[data-action='review-control']");
  if (!button) {
    return;
  }

  const control = state.controls.find((item) => item.id === button.dataset.id);
  if (!control) {
    return;
  }

  control.nextReview = addDays(todayIso(), 90);
  if (control.effectiveness === "Weak") {
    control.effectiveness = "Moderate";
  } else if (control.effectiveness === "Moderate") {
    control.effectiveness = "Strong";
  }

  saveState();
  renderControlTable();
  renderKpis();
}

function exportSnapshot() {
  const payload = JSON.stringify(state, null, 2);
  const blob = new Blob([payload], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `riskops-snapshot-${todayIso()}.json`;
  link.click();
  URL.revokeObjectURL(url);
}

function resetDemoData() {
  window.localStorage.removeItem(STORAGE_KEY);
  state = cloneData(seedState);
  saveState();
  render();
}

function countOverdueActions() {
  const overdueRisks = state.risks.filter(
    (risk) => risk.status !== "Accepted" && isPastDate(risk.dueDate),
  ).length;
  const overdueControls = state.controls.filter((control) =>
    isPastDate(control.nextReview),
  ).length;

  return overdueRisks + overdueControls;
}

function getExposureLevel(risk) {
  const score = risk.likelihood * risk.impact;

  if (score >= 16) {
    return "Critical";
  }
  if (score >= 10) {
    return "High";
  }
  if (score >= 5) {
    return "Medium";
  }
  return "Low";
}

function getHeatClass(score) {
  if (score >= 16) {
    return "heat-critical";
  }
  if (score >= 10) {
    return "heat-high";
  }
  if (score >= 5) {
    return "heat-medium";
  }
  return "heat-low";
}

function badgeClass(value) {
  const token = value.toLowerCase();

  if (["strong", "accepted", "resolved", "low"].includes(token)) {
    return "success";
  }
  if (["moderate", "monitoring", "medium", "mitigating", "investigating"].includes(token)) {
    return "warning";
  }
  if (["weak", "identified", "open", "high"].includes(token)) {
    return "danger";
  }
  if (["critical"].includes(token)) {
    return "critical";
  }
  return "neutral";
}

function isPastDate(dateString) {
  return dateString < todayIso();
}

function formatDate(dateString) {
  return new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(new Date(`${dateString}T00:00:00`));
}

function todayIso() {
  return new Date().toISOString().slice(0, 10);
}

function addDays(dateString, days) {
  const date = new Date(`${dateString}T00:00:00`);
  date.setDate(date.getDate() + days);
  return date.toISOString().slice(0, 10);
}

function createId(prefix) {
  return `${prefix}-${Math.random().toString(36).slice(2, 9)}`;
}

function clampScore(value) {
  return Math.max(1, Math.min(5, Number.isFinite(value) ? value : 1));
}

function cloneData(value) {
  return JSON.parse(JSON.stringify(value));
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

init();
