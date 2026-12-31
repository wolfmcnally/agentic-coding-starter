(() => {
  "use strict";

  const STATUS_META = [
    { key: "in-progress", label: "In Progress", colorName: "blue" },
    { key: "ready", label: "Ready", colorName: "amber" },
    { key: "waiting", label: "Waiting", colorName: "red" },
    { key: "deferred", label: "Deferred", colorName: "purple" },
    { key: "complete", label: "Complete", colorName: "green" },
  ];

  const FIT_FLOOR_SCALE = 0.05;
  const MAX_SCALE = 1.0;
  const SCALE_EPSILON = 1e-6;
  const DRAG_THRESHOLD_PX = 6;
  const STORAGE_KEY_DAG_TOGGLES = "starter-tracker.dag-toggles.v1";

  function loadDagToggles() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY_DAG_TOGGLES);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object") {
          return {
            deferred: Boolean(parsed.deferred),
            complete: Boolean(parsed.complete),
          };
        }
      }
    } catch (_err) {
      // Fall back to defaults when storage is unavailable.
    }
    return { deferred: false, complete: false };
  }

  function saveDagToggles(toggles) {
    try {
      window.localStorage.setItem(STORAGE_KEY_DAG_TOGGLES, JSON.stringify(toggles));
    } catch (_err) {
      // Ignore storage quota / privacy-mode errors.
    }
  }

  const state = {
    snapshot: null,
    expandedIds: new Set(),
    activeFilters: new Set(),
    dagToggles: loadDagToggles(),
    lastDagSignature: null,
    theme: "light",
    svgWidth: 0,
    svgHeight: 0,
    fitScale: 1,
    transform: { x: 0, y: 0, scale: 1 },
    renderSeq: 0,
  };

  const els = {
    shortTitle: document.getElementById("project-short-title"),
    fullTitle: document.getElementById("project-full-title"),
    projectPath: document.getElementById("project-path"),
    liveIndicator: document.getElementById("live-indicator"),
    liveLabel: document.getElementById("live-label"),
    legend: document.getElementById("status-legend"),
    clearFilterBtn: document.getElementById("clear-filter-btn"),
    dagSubtitle: document.getElementById("dag-subtitle"),
    dagShowDeferred: document.getElementById("dag-show-deferred"),
    dagShowComplete: document.getElementById("dag-show-complete"),
    dagViewport: document.getElementById("dag-viewport"),
    dagStage: document.getElementById("dag-stage"),
    dagEmpty: document.getElementById("dag-empty"),
    dagScale: document.getElementById("dag-scale"),
    dagFit: document.getElementById("dag-fit"),
    dagReset: document.getElementById("dag-reset"),
    dagZoomIn: document.getElementById("dag-zoom-in"),
    dagZoomOut: document.getElementById("dag-zoom-out"),
    tableSummary: document.getElementById("table-summary"),
    tbody: document.getElementById("task-tbody"),
  };

  function activeDagVariant() {
    if (!state.snapshot) {
      return null;
    }
    const dag = state.snapshot.dag;
    const variants = dag.variants || {};
    const { deferred, complete } = state.dagToggles;
    if (deferred && complete && variants.all) {
      return variants.all;
    }
    if (deferred && !complete && variants.deferred) {
      return variants.deferred;
    }
    if (!deferred && complete && variants.complete) {
      return variants.complete;
    }
    return variants.active || dag;
  }

  const darkMedia = window.matchMedia("(prefers-color-scheme: dark)");
  state.theme = darkMedia.matches ? "dark" : "light";

  function clamp(value, lo, hi) {
    return Math.min(hi, Math.max(lo, value));
  }

  function computeFitScale() {
    if (!state.svgWidth || !state.svgHeight) {
      return MAX_SCALE;
    }
    const rect = els.dagViewport.getBoundingClientRect();
    const pad = 28;
    const availW = Math.max(60, rect.width - pad * 2);
    const availH = Math.max(60, rect.height - pad * 2);
    return clamp(
      Math.min(availW / state.svgWidth, availH / state.svgHeight, MAX_SCALE),
      FIT_FLOOR_SCALE,
      MAX_SCALE
    );
  }

  function applyTransform() {
    const { x, y, scale } = state.transform;
    const minScale = Math.min(state.fitScale, MAX_SCALE);
    els.dagStage.style.transform = `translate3d(${x}px, ${y}px, 0) scale(${scale})`;
    els.dagScale.textContent = `${Math.round(scale * 100)}%`;
    els.dagZoomOut.disabled = scale <= minScale + SCALE_EPSILON;
    els.dagZoomIn.disabled = scale >= MAX_SCALE - SCALE_EPSILON;
  }

  function zoomAt(clientX, clientY, factor) {
    const prevScale = state.transform.scale;
    const minScale = Math.min(state.fitScale, MAX_SCALE);
    const nextScale = clamp(prevScale * factor, minScale, MAX_SCALE);
    if (Math.abs(nextScale - prevScale) <= SCALE_EPSILON) {
      return false;
    }
    const rect = els.dagViewport.getBoundingClientRect();
    const px = clientX - rect.left;
    const py = clientY - rect.top;
    const ratio = nextScale / prevScale;
    state.transform.x = px - (px - state.transform.x) * ratio;
    state.transform.y = py - (py - state.transform.y) * ratio;
    state.transform.scale = nextScale;
    applyTransform();
    return true;
  }

  function fitToViewport() {
    if (!state.svgWidth || !state.svgHeight) {
      state.fitScale = MAX_SCALE;
      state.transform = { x: 0, y: 0, scale: MAX_SCALE };
      applyTransform();
      return;
    }
    const rect = els.dagViewport.getBoundingClientRect();
    const scale = computeFitScale();
    state.fitScale = scale;
    const x = (rect.width - state.svgWidth * scale) / 2;
    const y = (rect.height - state.svgHeight * scale) / 2;
    state.transform = { x, y, scale };
    applyTransform();
  }

  function resetToOneToOne() {
    const rect = els.dagViewport.getBoundingClientRect();
    const scale = MAX_SCALE;
    const x = Math.max(16, (rect.width - state.svgWidth * scale) / 2);
    const y = Math.max(16, (rect.height - state.svgHeight * scale) / 2);
    state.transform = { x, y, scale };
    applyTransform();
  }

  function setupViewportInteractions() {
    const pointers = new Map();
    let dragStart = null;
    let moved = false;
    let pinchStart = null;

    function pointerDistance(a, b) {
      return Math.hypot(b.x - a.x, b.y - a.y);
    }

    function pointerMidpoint(a, b) {
      return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
    }

    els.dagViewport.addEventListener("pointerdown", (ev) => {
      if (ev.button !== 0 && ev.pointerType === "mouse") {
        return;
      }
      els.dagViewport.setPointerCapture(ev.pointerId);
      pointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
      if (pointers.size === 1) {
        moved = false;
        dragStart = {
          clientX: ev.clientX,
          clientY: ev.clientY,
          originX: state.transform.x,
          originY: state.transform.y,
        };
        pinchStart = null;
      } else if (pointers.size === 2) {
        const [p1, p2] = Array.from(pointers.values());
        pinchStart = {
          dist: Math.max(1, pointerDistance(p1, p2)),
          mid: pointerMidpoint(p1, p2),
          scale: state.transform.scale,
          x: state.transform.x,
          y: state.transform.y,
        };
        dragStart = null;
        moved = true;
      }
    });

    els.dagViewport.addEventListener("pointermove", (ev) => {
      if (!pointers.has(ev.pointerId)) {
        return;
      }
      pointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
      if (pointers.size === 2 && pinchStart) {
        const [p1, p2] = Array.from(pointers.values());
        const dist = Math.max(1, pointerDistance(p1, p2));
        const mid = pointerMidpoint(p1, p2);
        const rect = els.dagViewport.getBoundingClientRect();
        const minScale = Math.min(state.fitScale, MAX_SCALE);
        const nextScale = clamp(pinchStart.scale * (dist / pinchStart.dist), minScale, MAX_SCALE);
        const ratio = nextScale / pinchStart.scale;
        const startLocalX = pinchStart.mid.x - rect.left;
        const startLocalY = pinchStart.mid.y - rect.top;
        const curLocalX = mid.x - rect.left;
        const curLocalY = mid.y - rect.top;
        state.transform.scale = nextScale;
        state.transform.x = curLocalX - (startLocalX - pinchStart.x) * ratio;
        state.transform.y = curLocalY - (startLocalY - pinchStart.y) * ratio;
        applyTransform();
      } else if (pointers.size === 1 && dragStart) {
        const dx = ev.clientX - dragStart.clientX;
        const dy = ev.clientY - dragStart.clientY;
        if (!moved && Math.hypot(dx, dy) >= DRAG_THRESHOLD_PX) {
          moved = true;
          els.dagViewport.classList.add("dragging");
        }
        if (moved) {
          state.transform.x = dragStart.originX + dx;
          state.transform.y = dragStart.originY + dy;
          applyTransform();
        }
      }
    });

    function releasePointer(ev) {
      const wasSingleClick = pointers.size === 1 && !moved && ev.type === "pointerup";
      pointers.delete(ev.pointerId);
      if (pointers.size < 2) {
        pinchStart = null;
      }
      if (pointers.size === 0) {
        dragStart = null;
        els.dagViewport.classList.remove("dragging");
      } else if (pointers.size === 1) {
        const [remaining] = Array.from(pointers.values());
        dragStart = {
          clientX: remaining.x,
          clientY: remaining.y,
          originX: state.transform.x,
          originY: state.transform.y,
        };
      }
      if (wasSingleClick) {
        handleDagTap(ev.clientX, ev.clientY);
      }
    }

    els.dagViewport.addEventListener("pointerup", releasePointer);
    els.dagViewport.addEventListener("pointercancel", releasePointer);

    els.dagViewport.addEventListener(
      "wheel",
      (ev) => {
        if (!state.svgWidth || !state.svgHeight || ev.deltaY === 0) {
          return;
        }
        const delta = -ev.deltaY;
        const sensitivity = ev.ctrlKey ? 0.01 : 0.0018;
        const factor = Math.exp(delta * sensitivity);
        if (zoomAt(ev.clientX, ev.clientY, factor)) {
          ev.preventDefault();
        }
      },
      { passive: false }
    );

    els.dagFit.addEventListener("click", fitToViewport);
    els.dagReset.addEventListener("click", resetToOneToOne);
    els.dagZoomIn.addEventListener("click", () => {
      const rect = els.dagViewport.getBoundingClientRect();
      zoomAt(rect.left + rect.width / 2, rect.top + rect.height / 2, 1.25);
    });
    els.dagZoomOut.addEventListener("click", () => {
      const rect = els.dagViewport.getBoundingClientRect();
      zoomAt(rect.left + rect.width / 2, rect.top + rect.height / 2, 0.8);
    });
  }

  function resolvePhaseFromNodeElement(target) {
    const dag = activeDagVariant();
    if (!dag || !target) {
      return null;
    }
    const nodeGroup = target.closest("g.node");
    if (!nodeGroup) {
      return null;
    }
    const nodeMap = dag.node_map || {};
    const dataId = nodeGroup.getAttribute("data-id") || "";
    if (dataId && Object.prototype.hasOwnProperty.call(nodeMap, dataId)) {
      return nodeMap[dataId];
    }
    const domId = nodeGroup.id || "";
    for (const [mermaidId, phaseId] of Object.entries(nodeMap)) {
      if (
        domId === mermaidId ||
        domId.startsWith(`flowchart-${mermaidId}-`) ||
        domId.includes(`-${mermaidId}-`)
      ) {
        return phaseId;
      }
    }
    const text = (nodeGroup.textContent || "").trim();
    if (Object.values(nodeMap).includes(text)) {
      return text;
    }
    return null;
  }

  function handleDagTap(clientX, clientY) {
    const el = document.elementFromPoint(clientX, clientY);
    const phaseId = resolvePhaseFromNodeElement(el);
    if (phaseId) {
      jumpToPhaseRow(phaseId);
    }
  }

  function jumpToPhaseRow(phaseId) {
    if (state.activeFilters.size > 0 && state.snapshot) {
      const phase = state.snapshot.phases.find((p) => p.id === phaseId);
      if (phase && !state.activeFilters.has(phase.status)) {
        state.activeFilters.clear();
        renderLegend();
      }
    }
    state.expandedIds.add(phaseId);
    renderTable();
    const row = els.tbody.querySelector(`tr.task-row[data-phase-id="${CSS.escape(phaseId)}"]`);
    if (row) {
      row.scrollIntoView({ behavior: "smooth", block: "center" });
      row.classList.remove("highlight");
      void row.offsetWidth;
      row.classList.add("highlight");
    }
  }

  function renderHeader() {
    const proj = state.snapshot.project;
    els.shortTitle.textContent = proj.short_title;
    els.fullTitle.textContent = proj.full_title;
    els.projectPath.textContent = proj.path;
    document.title = `${proj.short_title} — ${proj.full_title}`;
  }

  function renderLegend() {
    const counts = state.snapshot.counts;
    els.legend.replaceChildren();
    for (const meta of STATUS_META) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "legend-pill" + (state.activeFilters.has(meta.key) ? " active" : "");
      btn.setAttribute("aria-pressed", state.activeFilters.has(meta.key) ? "true" : "false");
      btn.title = `${meta.label} (${meta.colorName}): click to filter`;

      const dot = document.createElement("span");
      dot.className = `light light-${meta.key}`;
      dot.setAttribute("aria-hidden", "true");

      const label = document.createElement("span");
      label.textContent = meta.label;

      const count = document.createElement("span");
      count.className = "legend-count";
      count.textContent = String(counts[meta.key] ?? 0);

      btn.append(dot, label, count);
      btn.addEventListener("click", () => {
        if (state.activeFilters.has(meta.key)) {
          state.activeFilters.delete(meta.key);
        } else {
          state.activeFilters.add(meta.key);
        }
        renderLegend();
        renderTable();
      });
      els.legend.appendChild(btn);
    }
    els.clearFilterBtn.classList.toggle("hidden", state.activeFilters.size === 0);
  }

  async function renderDag(forceFit) {
    const dag = activeDagVariant();
    if (!dag) {
      return;
    }
    const included = dag.included_ids || [];
    const signature = `${included.join(",")}|${dag.edge_count}`;
    const topologyChanged = signature !== state.lastDagSignature;
    state.lastDagSignature = signature;

    els.dagSubtitle.textContent =
      included.length === 0
        ? "No phases shown in graph"
        : `${included.length} phase${included.length === 1 ? "" : "s"}, ${dag.edge_count} edge${dag.edge_count === 1 ? "" : "s"}`;

    if (included.length === 0) {
      els.dagStage.replaceChildren();
      els.dagEmpty.replaceChildren();
      const msg = document.createElement("p");
      msg.textContent =
        state.snapshot.counts.total > 0
          ? "No active or pending phases — toggle Deferred or Complete above to view them in the graph."
          : "No phases defined under plan/ yet.";
      els.dagEmpty.appendChild(msg);
      els.dagEmpty.classList.remove("hidden");
      state.svgWidth = 0;
      state.svgHeight = 0;
      state.fitScale = MAX_SCALE;
      state.transform = { x: 0, y: 0, scale: MAX_SCALE };
      applyTransform();
      return;
    }

    const source = state.theme === "dark" ? dag.mermaid_dark : dag.mermaid_light;
    if (!window.mermaid || typeof window.mermaid.render !== "function") {
      els.dagStage.replaceChildren();
      els.dagEmpty.replaceChildren();
      const msg = document.createElement("p");
      msg.textContent =
        "Offline Mermaid.js bundle is not cached yet. Run `./bin/tracker setup-assets` when online to enable graphical DAG rendering.";
      const pre = document.createElement("pre");
      pre.textContent = source;
      els.dagEmpty.append(msg, pre);
      els.dagEmpty.classList.remove("hidden");
      return;
    }

    els.dagEmpty.classList.add("hidden");
    const seq = ++state.renderSeq;
    try {
      window.mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        theme: state.theme === "dark" ? "dark" : "default",
        flowchart: {
          htmlLabels: true,
          curve: "basis",
          useMaxWidth: false,
        },
      });
      const { svg } = await window.mermaid.render(`tracker-dag-${seq}`, source);
      if (seq !== state.renderSeq) {
        return;
      }
      els.dagStage.innerHTML = svg;
      const svgEl = els.dagStage.querySelector("svg");
      if (svgEl) {
        // Preserve Mermaid v13 CSS custom properties (--_l, --_sw, --_ah, etc.) on svg.style;
        // only remove width constraints so pan/zoom controls own the SVG dimensions.
        svgEl.style.maxWidth = "none";
        const viewBox = svgEl.viewBox && svgEl.viewBox.baseVal;
        if (viewBox && viewBox.width > 0 && viewBox.height > 0) {
          state.svgWidth = viewBox.width;
          state.svgHeight = viewBox.height;
          svgEl.setAttribute("width", String(viewBox.width));
          svgEl.setAttribute("height", String(viewBox.height));
        } else {
          const bbox = svgEl.getBBox();
          state.svgWidth = Math.max(100, bbox.width + 24);
          state.svgHeight = Math.max(80, bbox.height + 24);
        }
        annotateDagTooltips();
        if (forceFit || topologyChanged) {
          fitToViewport();
        } else {
          state.fitScale = computeFitScale();
          const minScale = Math.min(state.fitScale, MAX_SCALE);
          state.transform.scale = clamp(state.transform.scale, minScale, MAX_SCALE);
          applyTransform();
        }
      }
    } catch (err) {
      els.dagStage.replaceChildren();
      els.dagEmpty.replaceChildren();
      const msg = document.createElement("p");
      msg.textContent = `Could not render Mermaid diagram: ${err && err.message ? err.message : String(err)}`;
      const pre = document.createElement("pre");
      pre.textContent = source;
      els.dagEmpty.append(msg, pre);
      els.dagEmpty.classList.remove("hidden");
    }
  }

  function annotateDagTooltips() {
    const byId = new Map(state.snapshot.phases.map((p) => [p.id, p]));
    const nodeGroups = els.dagStage.querySelectorAll("g.node");
    for (const group of nodeGroups) {
      const phaseId = resolvePhaseFromNodeElement(group);
      if (!phaseId) {
        continue;
      }
      const phase = byId.get(phaseId);
      if (!phase) {
        continue;
      }
      const titleText = `${phase.id}: ${phase.title} (${phase.status})`;
      const titleEl = document.createElementNS("http://www.w3.org/2000/svg", "title");
      titleEl.textContent = titleText;
      group.appendChild(titleEl);
    }
  }

  function buildDetailRow(phase) {
    const tr = document.createElement("tr");
    tr.className = "detail-row";
    const td = document.createElement("td");
    td.colSpan = 4;

    const panel = document.createElement("div");
    panel.className = "detail-panel";

    const metaGrid = document.createElement("div");
    metaGrid.className = "meta-grid";

    const metaEntries = [
      ["Status", phase.status],
      ["Canonical state", phase.canonical_state],
      ["Order", phase.order],
      ["Owner", phase.owner || "unassigned"],
      ["Events", String(phase.event_count)],
    ];
    if (phase.parent) {
      metaEntries.push(["Parent", phase.parent]);
    }
    for (const [label, value] of metaEntries) {
      const item = document.createElement("span");
      item.className = "meta-item";
      const strong = document.createElement("strong");
      strong.textContent = `${label}: `;
      item.append(strong, document.createTextNode(value));
      metaGrid.appendChild(item);
    }
    panel.appendChild(metaGrid);

    if (phase.reason) {
      const reasonLine = document.createElement("div");
      reasonLine.className = "meta-item";
      const strong = document.createElement("strong");
      strong.textContent = "Latest event: ";
      const suffix = phase.writer ? ` (${phase.writer})` : "";
      reasonLine.append(strong, document.createTextNode(`${phase.reason}${suffix}`));
      panel.appendChild(reasonLine);
    }

    if (phase.dependencies && phase.dependencies.length > 0) {
      const depGroup = document.createElement("div");
      depGroup.className = "dep-group";
      const lbl = document.createElement("strong");
      lbl.textContent = "Depends on:";
      depGroup.appendChild(lbl);
      for (const dep of phase.dependencies) {
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "dep-chip";
        chip.title = `${dep.title} (${dep.status})`;
        const dot = document.createElement("span");
        dot.className = `light light-${dep.status}`;
        dot.setAttribute("aria-hidden", "true");
        chip.append(dot, document.createTextNode(dep.id));
        chip.addEventListener("click", (ev) => {
          ev.stopPropagation();
          jumpToPhaseRow(dep.id);
        });
        depGroup.appendChild(chip);
      }
      panel.appendChild(depGroup);
    }

    if (phase.informs && phase.informs.length > 0) {
      const infGroup = document.createElement("div");
      infGroup.className = "dep-group";
      const lbl = document.createElement("strong");
      lbl.textContent = "Informs:";
      infGroup.appendChild(lbl);
      for (const targetId of phase.informs) {
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "dep-chip";
        chip.textContent = targetId;
        chip.addEventListener("click", (ev) => {
          ev.stopPropagation();
          jumpToPhaseRow(targetId);
        });
        infGroup.appendChild(chip);
      }
      panel.appendChild(infGroup);
    }

    if (phase.sections && phase.sections.length > 0) {
      const grid = document.createElement("div");
      grid.className = "detail-sections";
      for (const section of phase.sections) {
        const card = document.createElement("div");
        card.className = "detail-card";
        const heading = document.createElement("h3");
        heading.textContent = section.heading;
        const body = document.createElement("div");
        body.innerHTML = section.html;
        card.append(heading, body);
        grid.appendChild(card);
      }
      panel.appendChild(grid);
    }

    td.appendChild(panel);
    tr.appendChild(td);
    return tr;
  }

  function renderTable() {
    const allPhases = state.snapshot.phases || [];
    const visible =
      state.activeFilters.size === 0
        ? allPhases
        : allPhases.filter((p) => state.activeFilters.has(p.status));

    els.tableSummary.textContent =
      state.activeFilters.size === 0
        ? `${allPhases.length} total`
        : `Showing ${visible.length} of ${allPhases.length}`;

    els.tbody.replaceChildren();
    if (visible.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 4;
      td.className = "empty-table";
      td.textContent =
        allPhases.length === 0
          ? "No phases defined under plan/ yet."
          : "No phases match the active status filter.";
      tr.appendChild(td);
      els.tbody.appendChild(tr);
      return;
    }

    for (const phase of visible) {
      const expanded = state.expandedIds.has(phase.id);
      const tr = document.createElement("tr");
      tr.className = "task-row";
      tr.dataset.phaseId = phase.id;
      tr.tabIndex = 0;
      tr.setAttribute("role", "button");
      tr.setAttribute("aria-expanded", expanded ? "true" : "false");

      const tdLight = document.createElement("td");
      tdLight.className = "col-light";
      const dot = document.createElement("span");
      dot.className = `light light-${phase.status}`;
      dot.title = phase.status;
      const sr = document.createElement("span");
      sr.className = "sr-only";
      sr.textContent = phase.status;
      tdLight.append(dot, sr);

      const tdId = document.createElement("td");
      tdId.className = "col-id";
      const idWrap = document.createElement("div");
      idWrap.className = "phase-id-cell";
      const idCode = document.createElement("span");
      idCode.className = "phase-id-code";
      idCode.textContent = phase.id;
      idWrap.appendChild(idCode);
      if (phase.is_next) {
        const nextBadge = document.createElement("span");
        nextBadge.className = "badge " + (phase.next_blocked_warning ? "badge-warn" : "badge-next");
        nextBadge.textContent = phase.next_blocked_warning ? "next (blocked)" : "next";
        idWrap.appendChild(nextBadge);
      }
      if (phase.parent) {
        const parentBadge = document.createElement("span");
        parentBadge.className = "badge badge-meta";
        parentBadge.textContent = `sub: ${phase.parent}`;
        idWrap.appendChild(parentBadge);
      }
      tdId.appendChild(idWrap);

      const tdDesc = document.createElement("td");
      tdDesc.className = "col-desc";
      tdDesc.textContent = phase.title;

      const tdToggle = document.createElement("td");
      tdToggle.className = "col-toggle";
      const chev = document.createElement("span");
      chev.className = "chevron";
      chev.setAttribute("aria-hidden", "true");
      chev.textContent = "▸";
      tdToggle.appendChild(chev);

      const toggleRow = () => {
        if (state.expandedIds.has(phase.id)) {
          state.expandedIds.delete(phase.id);
        } else {
          state.expandedIds.add(phase.id);
        }
        renderTable();
      };
      tr.addEventListener("click", toggleRow);
      tr.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          toggleRow();
        }
      });

      tr.append(tdLight, tdId, tdDesc, tdToggle);
      els.tbody.appendChild(tr);

      if (expanded) {
        els.tbody.appendChild(buildDetailRow(phase));
      }
    }
  }

  async function fetchSnapshot(forceFit) {
    try {
      const response = await fetch("/api/snapshot", { cache: "no-store" });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const next = await response.json();
      const firstLoad = state.snapshot === null;
      const changed = firstLoad || next.revision !== state.snapshot.revision;
      state.snapshot = next;
      if (changed) {
        renderHeader();
        renderLegend();
        renderTable();
        await renderDag(firstLoad || Boolean(forceFit));
      }
    } catch (err) {
      els.liveIndicator.classList.remove("connected");
      els.liveLabel.textContent = `Offline (${err && err.message ? err.message : "error"})`;
    }
  }

  function connectEvents() {
    if (typeof EventSource === "undefined") {
      els.liveLabel.textContent = "Polling";
      window.setInterval(() => fetchSnapshot(false), 3000);
      return;
    }
    const source = new EventSource("/events");
    source.addEventListener("open", () => {
      els.liveIndicator.classList.add("connected");
      els.liveLabel.textContent = "Live";
    });
    source.addEventListener("update", () => {
      fetchSnapshot(false);
    });
    source.addEventListener("error", () => {
      els.liveIndicator.classList.remove("connected");
      els.liveLabel.textContent = "Reconnecting…";
    });
  }

  els.clearFilterBtn.addEventListener("click", () => {
    state.activeFilters.clear();
    renderLegend();
    renderTable();
  });

  darkMedia.addEventListener("change", (ev) => {
    state.theme = ev.matches ? "dark" : "light";
    if (state.snapshot) {
      renderDag(false);
    }
  });

  window.addEventListener("resize", () => {
    if (state.svgWidth && state.svgHeight) {
      fitToViewport();
    }
  });

  function setupDagToggles() {
    if (els.dagShowDeferred) {
      els.dagShowDeferred.checked = state.dagToggles.deferred;
      els.dagShowDeferred.addEventListener("change", () => {
        state.dagToggles.deferred = els.dagShowDeferred.checked;
        saveDagToggles(state.dagToggles);
        if (state.snapshot) {
          renderDag(true);
        }
      });
    }
    if (els.dagShowComplete) {
      els.dagShowComplete.checked = state.dagToggles.complete;
      els.dagShowComplete.addEventListener("change", () => {
        state.dagToggles.complete = els.dagShowComplete.checked;
        saveDagToggles(state.dagToggles);
        if (state.snapshot) {
          renderDag(true);
        }
      });
    }
  }

  setupDagToggles();
  setupViewportInteractions();
  fetchSnapshot(true).then(connectEvents);
})();
