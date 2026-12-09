/* CareerViet SEO Scope Governance Dashboard — Logic */

let DATA = window.SCOPE_DATA || null;
let currentMode = "internal"; // "internal" | "client"
let currentTab = "exec";
let currentChartMetric = "pv"; // "pv" | "apply"
let ledgerFilter = "all";
let techFilter = "all";
let planSubView = "tasks"; // "tasks" | "okrs"
let currentScenario = "100"; // "100" | "80"
let currentRecoveryBase = "sheet"; // "sheet" | "contract"
let currentRecChartMetric = "pv"; // "pv" | "apply"

const fmtNum = (n) => (n === null || n === undefined || Number.isNaN(n) ? "—" : Number(n).toLocaleString("vi-VN"));
const fmtMil = (n) => {
  if (n === null || n === undefined) return "—";
  if (Math.abs(n) >= 1_000_000) return (n / 1_000_000).toFixed(2).replace(".", ",") + "M";
  if (Math.abs(n) >= 1_000) return (n / 1_000).toFixed(1).replace(".", ",") + "K";
  return fmtNum(n);
};
const fmtVnd = (n) => (n ? fmtNum(n) + "đ" : "—");
const esc = (s) =>
  String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

function showToast(msg, ms = 3800) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.remove("show"), ms);
}

function setMode(mode) {
  currentMode = mode;
  document.body.classList.toggle("client-mode", mode === "client");
  document.body.classList.toggle("internal-mode", mode === "internal");
  document.querySelectorAll(".mode-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.mode === mode);
  });
  if (mode === "client" && currentRecoveryBase === "contract") {
    currentRecoveryBase = "sheet";
    document.querySelectorAll("[data-base]").forEach((b) => b.classList.toggle("active", b.dataset.base === "sheet"));
  }
  const banner = document.getElementById("mode-banner");
  if (mode === "client") {
    banner.className = "mode-banner client";
    banner.innerHTML =
      "👁 <strong>CLIENT MODE (AN TOÀN HỌP C-LEVEL):</strong> Đã ẩn 100% giá trị hợp đồng, đơn giá nguyên liệu, lịch thanh toán và ghi chú nội bộ GTV. Sẵn sàng trình bày & in PDF.";
  } else {
    banner.className = "mode-banner internal";
    banner.innerHTML =
      "🔒 <strong>INTERNAL MODE (NỘI BỘ GTV):</strong> Đang hiển thị giá trị hợp đồng (1,804 tỷ), đơn giá 14 hạng mục nguyên liệu & cảnh báo lệch số KPI. Chuyển sang <strong>Client Mode</strong> trước khi chia sẻ màn hình với khách hàng.";
  }
  renderAll();
}

function switchTab(tab) {
  currentTab = tab;
  document.querySelectorAll(".nav-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${tab}`));
}

function setChartMetric(metric) {
  currentChartMetric = metric;
  document.querySelectorAll("[data-chart]").forEach((b) => b.classList.toggle("active", b.dataset.chart === metric));
  renderRunrateChart();
}

function setScenario(scen) {
  currentScenario = scen;
  document.querySelectorAll("[data-scen]").forEach((b) => b.classList.toggle("active", b.dataset.scen === scen));
  renderRunrateChart();
  renderRecovery();
}

function setRecoveryBase(base) {
  currentRecoveryBase = base;
  document.querySelectorAll("[data-base]").forEach((b) => b.classList.toggle("active", b.dataset.base === base));
  renderRunrateChart();
  renderRecovery();
}

function setRecChartMetric(metric) {
  currentRecChartMetric = metric;
  document.querySelectorAll("[data-rec-chart]").forEach((b) => b.classList.toggle("active", b.dataset.recChart === metric));
  renderRecoveryChart();
}

function filterLedger(val) {
  ledgerFilter = val;
  document.querySelectorAll("#ledger-filters .pill").forEach((b) => b.classList.toggle("active", b.dataset.val === val));
  renderLedger();
}

function filterTech(val) {
  techFilter = val;
  document.querySelectorAll("#tech-prio-pills .pill").forEach((b) => b.classList.toggle("active", b.dataset.val === val));
  renderTech();
}

function setPlanView(view) {
  planSubView = view;
  document.getElementById("sub-plan-btn").classList.toggle("active", view === "tasks");
  document.getElementById("sub-okr-btn").classList.toggle("active", view === "okrs");
  document.getElementById("plan-tasks-view").style.display = view === "tasks" ? "" : "none";
  document.getElementById("plan-okrs-view").style.display = view === "okrs" ? "" : "none";
}

function statusBadge(st) {
  const s = (st || "").toLowerCase();
  if (s.includes("verified") || s.includes("hoàn thành") || s.includes("done")) {
    return `<span class="badge badge-green">${esc(st)}</span>`;
  }
  if (s.includes("fail") || s.includes("chậm") || s.includes("quá hạn")) {
    return `<span class="badge badge-red">${esc(st)}</span>`;
  }
  if (s.includes("partial") || s.includes("đang") || s.includes("chờ gtv")) {
    return `<span class="badge badge-amber">${esc(st)}</span>`;
  }
  if (s.includes("pending") || s.includes("chưa")) {
    return `<span class="badge badge-slate">${esc(st)}</span>`;
  }
  return `<span class="badge badge-blue">${esc(st || "—")}</span>`;
}

function prioBadge(p) {
  if (p === "P0") return `<span class="badge badge-p0">P0</span>`;
  if (p === "P1") return `<span class="badge badge-p1">P1</span>`;
  return `<span class="badge badge-p2">${esc(p || "P2")}</span>`;
}

function renderHeaderMeta() {
  const m = DATA.meta;
  document.getElementById("meta-period").textContent = m.period;
  document.getElementById("meta-current").textContent = `Hiện tại: ${m.current_month}`;
  document.getElementById("meta-synced").textContent = m.synced_at;
  document.getElementById("link-main-sheet").href = m.main_sheet_url;
  document.getElementById("link-tech-sheet").href = m.tech_sheet_url;

  document.getElementById("cnt-ledger").textContent = DATA.scope_ledger.length;
  document.getElementById("cnt-deps").textContent = DATA.crv_dependencies.length;
  document.getElementById("cnt-plan").textContent = DATA.master_plan.filter((t) => t.month_code === "T8").length;
  document.getElementById("cnt-tech").textContent = DATA.tech_items.length;
}

function renderExec() {
  const rr = DATA.runrate;
  const fin = DATA.meta.contract_financials;

  // Internal summary strip
  document.getElementById("internal-financial-summary").innerHTML =
    `Tổng giá trị HĐ: <strong>${fmtVnd(fin.total_with_vat_vnd)}</strong> (gồm VAT 8%) = Gói công việc <strong>${fmtVnd(fin.work_fee_vnd)}</strong> (14 hạng mục) + Gói KPI cam kết <strong>${fmtVnd(fin.kpi_fee_vnd)}</strong> (PV 60% = ${fmtVnd(fin.kpi_pv_fee_vnd)} · Apply 40% = ${fmtVnd(fin.kpi_apply_fee_vnd)}).`;

  document.getElementById("internal-discrepancy-summary").innerHTML =
    `Kế hoạch Sheet 12T: <strong>${fmtNum(rr.pv.sheet_annual_target)} PV</strong> / <strong>${fmtNum(rr.apply.sheet_annual_target)} Apply</strong> vs Cam kết HĐ 2904: <strong>${fmtNum(rr.pv.contract_annual_target)} PV</strong> / <strong>${fmtNum(rr.apply.contract_annual_target)} Apply</strong> (Chênh <strong>+${fmtNum(rr.pv.discrepancy)} PV</strong> & <strong>+${fmtNum(rr.apply.discrepancy)} Apply</strong>). Cần chốt 1 bộ số chính thức trước nghiệm thu.`;

  const overdueDeps = DATA.crv_dependencies.filter((d) => d.overdue_days > 0).length;
  const p0OpenTech = DATA.tech_items.filter((t) => t.priority === "P0" && t.two_step_status !== "Live Verified").length;
  const inScopeDone = DATA.scope_ledger.filter((x) => x.scope_type.startsWith("In-Scope") && x.status === "Hoàn thành").length;
  const inScopeTotal = DATA.scope_ledger.filter((x) => x.scope_type.startsWith("In-Scope")).length;
  const extraCount = DATA.scope_ledger.filter((x) => x.scope_type.startsWith("Extra")).length;

  const lastM = rr.months[rr.months_reported - 1] || {};

  document.getElementById("exec-kpi-cards").innerHTML = `
    <div class="card">
      <div class="kpi-label">Organic Pageview lũy kế (${rr.months_reported}T)</div>
      <div class="kpi-value" style="color:${rr.pv.cum_runrate_pct < 90 ? "#b91c1c" : "#15803d"}">${rr.pv.cum_runrate_pct}%</div>
      <div class="kpi-sub">Đạt <strong>${fmtMil(rr.pv.cum_actual)}</strong> / ${fmtMil(rr.pv.cum_target)} KH lũy kế · ${lastM.label}: <strong>${lastM.pv_pct ?? "—"}%</strong></div>
      <div class="progress-track"><div class="progress-fill ${rr.pv.cum_runrate_pct < 85 ? "red" : "amber"}" style="width:${Math.min(100, rr.pv.cum_runrate_pct)}%"></div></div>
    </div>
    <div class="card">
      <div class="kpi-label">Apply CV lũy kế (${rr.months_reported}T)</div>
      <div class="kpi-value" style="color:${rr.apply.cum_runrate_pct < 90 ? "#b45309" : "#15803d"}">${rr.apply.cum_runrate_pct}%</div>
      <div class="kpi-sub">Đạt <strong>${fmtNum(rr.apply.cum_actual)}</strong> / ${fmtNum(rr.apply.cum_target)} · ${lastM.label}: YoY <strong>+${lastM.apply_yoy_pct ?? "—"}%</strong> · CR <strong>${lastM.cr_pct ?? "—"}%</strong></div>
      <div class="progress-track"><div class="progress-fill amber" style="width:${Math.min(100, rr.apply.cum_runrate_pct)}%"></div></div>
    </div>
    <div class="card">
      <div class="kpi-label">Phạm vi Đầu mục HĐ</div>
      <div class="kpi-value">${inScopeDone}/${inScopeTotal} <span style="font-size:14px;font-weight:600;color:#64748b">xong hoàn toàn</span></div>
      <div class="kpi-sub">Đang chạy song song <strong>+${extraCount} hạng mục Extra</strong> · Thời gian đã đi <strong>${rr.time_runrate_pct}%</strong> (7/12T)</div>
      <div class="progress-track"><div class="progress-fill green" style="width:${Math.round((inScopeDone / inScopeTotal) * 100)}%"></div></div>
    </div>
    <div class="card">
      <div class="kpi-label">Điểm nghẽn CRV & Technical P0</div>
      <div class="kpi-value" style="color:#b91c1c">${overdueDeps} <span style="font-size:14px;font-weight:600;color:#64748b">quá hạn SLA</span></div>
      <div class="kpi-sub">Tổng <strong>${DATA.crv_dependencies.length}</strong> đầu việc chờ CRV · <strong>${p0OpenTech} lỗi Tech P0</strong> chưa Live Verified</div>
      <div class="progress-track"><div class="progress-fill red" style="width:${Math.min(100, Math.round((overdueDeps / Math.max(1, DATA.crv_dependencies.length)) * 100))}%"></div></div>
    </div>
  `;

  renderRunrateChart();

  // Top 5 Blockers
  const topDeps = DATA.crv_dependencies.slice(0, 6);
  document.getElementById("exec-top-blockers").innerHTML = topDeps
    .map(
      (d) => `
      <div class="mini-item">
        <div class="mini-item-head">
          <div>${prioBadge(d.priority)} <span class="badge badge-slate">${esc(d.crv_team)}</span> ${d.overdue_days > 0 ? `<span class="badge badge-red">Trễ ${d.overdue_days} ngày</span>` : ""}</div>
          ${statusBadge(d.status_2step)}
        </div>
        <div class="mini-item-title">${esc(d.title)}</div>
        <div class="mini-item-desc">Tác động: ${esc(d.kpi_impact)} · Hạn: <strong>${esc(d.deadline)}</strong></div>
      </div>`
    )
    .join("");

  // Decisions (filter out internal-only when in Client Mode)
  const visibleDecs = DATA.decisions.filter((d) => currentMode === "internal" || d.mode !== "internal");
  document.getElementById("exec-decisions").innerHTML = visibleDecs
    .map(
      (d) => `
      <div class="mini-item">
        <div class="mini-item-head">
          <div>${prioBadge(d.priority)} <strong>${esc(d.id)}</strong></div>
          <span class="badge badge-blue">Hạn: ${esc(d.deadline)}</span>
        </div>
        <div class="mini-item-title">${esc(d.topic)}</div>
        <div class="mini-item-desc" style="margin-top:4px;">${esc(d.detail)}</div>
        <div class="mini-item-desc" style="margin-top:4px;"><strong>Người chốt:</strong> ${esc(d.owner)}</div>
      </div>`
    )
    .join("");
}

function getActiveRecoveryPlan() {
  const rec = DATA.recovery_scenarios;
  if (!rec || !rec.plans) return null;
  const base = currentMode === "client" ? "sheet" : currentRecoveryBase;
  return rec.plans[`${base}_${currentScenario}`] || rec.plans.sheet_100;
}

function renderRunrateChart() {
  const months = DATA.runrate.months;
  const isPv = currentChartMetric === "pv";
  const recPlan = getActiveRecoveryPlan();
  const recMap = {};
  if (recPlan) recPlan.months.forEach((rm) => (recMap[rm.code] = rm));

  const maxVal = Math.max(
    ...months.flatMap((m) => [
      isPv ? m.pv_target : m.apply_target,
      isPv ? m.pv_actual || 0 : m.apply_actual || 0,
      isPv ? m.pv_yoy || 0 : m.apply_yoy || 0,
      recMap[m.code] ? (isPv ? recMap[m.code].pv_target : recMap[m.code].apply_target) : 0,
    ]),
    1
  );

  const W = 980;
  const H = 265;
  const padL = 62;
  const padR = 20;
  const padT = 22;
  const padB = 46;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const slotW = plotW / months.length;
  const barW = Math.min(24, slotW * 0.34);

  const yPos = (v) => padT + plotH - (v / (maxVal * 1.12)) * plotH;

  // Gridlines
  let gridSvg = "";
  for (let i = 0; i <= 4; i++) {
    const val = (maxVal * 1.12 * i) / 4;
    const y = yPos(val);
    gridSvg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3,3" />`;
    gridSvg += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="11" fill="#64748b">${fmtMil(val)}</text>`;
  }

  // Bars + YoY line points
  let barsSvg = "";
  const yoyPts = [];

  months.forEach((m, idx) => {
    const cx = padL + slotW * idx + slotW / 2;
    const target = isPv ? m.pv_target : m.apply_target;
    const actual = isPv ? m.pv_actual : m.apply_actual;
    const pct = isPv ? m.pv_pct : m.apply_pct;
    const yoy = isPv ? m.pv_yoy : m.apply_yoy;

    const yt = yPos(target);
    barsSvg += `<rect x="${cx - barW - 1}" y="${yt}" width="${barW}" height="${padT + plotH - yt}" rx="3" fill="#cbd5e1"><title>${m.label} KH gốc: ${fmtNum(target)}</title></rect>`;

    if (actual !== null && actual !== undefined) {
      const ya = yPos(actual);
      const col = pct >= 100 ? "#16a34a" : pct >= 70 ? "#d97706" : "#dc2626";
      barsSvg += `<rect x="${cx + 1}" y="${ya}" width="${barW}" height="${padT + plotH - ya}" rx="3" fill="${col}"><title>${m.label} Thực tế: ${fmtNum(actual)} (${pct}% KH)</title></rect>`;
      barsSvg += `<text x="${cx + 1 + barW / 2}" y="${ya - 5}" text-anchor="middle" font-size="10" font-weight="700" fill="${col}">${pct}%</text>`;
    } else if (recMap[m.code]) {
      const recVal = isPv ? recMap[m.code].pv_target : recMap[m.code].apply_target;
      const yr = yPos(recVal);
      const recCol = currentScenario === "100" ? "#2563eb" : "#f59e0b";
      barsSvg += `<rect x="${cx + 1}" y="${yr}" width="${barW}" height="${padT + plotH - yr}" rx="3" fill="${recCol}" fill-opacity="0.82"><title>${m.label} Kịch bản ${currentScenario}%: ${fmtNum(recVal)}</title></rect>`;
      barsSvg += `<text x="${cx + 1 + barW / 2}" y="${yr - 5}" text-anchor="middle" font-size="9.5" font-weight="700" fill="${recCol}">${fmtMil(recVal)}</text>`;
    }

    if (yoy) {
      yoyPts.push({ x: cx, y: yPos(yoy), label: m.label, val: yoy });
    }

    barsSvg += `<text x="${cx}" y="${H - 24}" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">${m.code}</text>`;
    barsSvg += `<text x="${cx}" y="${H - 10}" text-anchor="middle" font-size="10" fill="#64748b">${m.label.replace("/20", "/")}</text>`;
  });

  const polyPts = yoyPts.map((p) => `${p.x},${p.y}`).join(" ");
  let yoySvg = `<polyline fill="none" stroke="#1d4ed8" stroke-width="2" stroke-dasharray="4,2" points="${polyPts}" />`;
  yoyPts.forEach((p) => {
    yoySvg += `<circle cx="${p.x}" cy="${p.y}" r="3.5" fill="#1d4ed8" stroke="#fff" stroke-width="1.5"><title>${p.label} Cùng kỳ 2025: ${fmtNum(p.val)}</title></circle>`;
  });

  document.getElementById("runrate-chart").innerHTML = `
    <svg viewBox="0 0 ${W} ${H}" style="width:100%;min-width:740px;height:auto;display:block;">
      ${gridSvg}
      ${barsSvg}
      ${yoySvg}
    </svg>
  `;
}

function renderLedger() {
  const q = (document.getElementById("ledger-search").value || "").toLowerCase();
  const rows = DATA.scope_ledger.filter((item) => {
    if (ledgerFilter === "in-scope" && !item.scope_type.startsWith("In-Scope")) return false;
    if (ledgerFilter === "extra" && !item.scope_type.startsWith("Extra")) return false;
    if (ledgerFilter === "risk" && !item.status.toLowerCase().includes("chậm") && item.pct_complete >= 70) return false;
    if (q && !`${item.code} ${item.name} ${item.category} ${item.note} ${item.desc}`.toLowerCase().includes(q)) return false;
    return true;
  });

  const tbody = document.getElementById("ledger-tbody");
  tbody.innerHTML = rows
    .map((item) => {
      const isExtra = item.scope_type.startsWith("Extra");
      const pctColor = item.pct_complete >= 100 ? "green" : item.pct_complete >= 60 ? "amber" : "red";
      return `
        <tr class="${isExtra ? "extra-row" : ""}">
          <td><strong>${esc(item.code)}</strong></td>
          <td><span class="badge ${isExtra ? "badge-purple" : "badge-blue"}">${esc(item.scope_type)}</span></td>
          <td>${esc(item.category)}</td>
          <td>
            <div style="font-weight:700">${esc(item.name)}</div>
            <div style="font-size:12px;color:#64748b;margin-top:2px">${esc(item.desc.slice(0, 150))}${item.desc.length > 150 ? "…" : ""}</div>
          </td>
          <td>${esc(item.unit)}</td>
          <td class="num">${item.qty_committed ? fmtNum(item.qty_committed) : "Extra"}</td>
          <td class="num"><strong>${fmtNum(item.qty_actual)}</strong></td>
          <td class="num">${fmtNum(item.qty_signed)}</td>
          <td class="num" style="min-width:100px">
            <div style="font-weight:700">${item.qty_committed ? item.pct_complete + "%" : "Extra"}</div>
            <div class="progress-track" style="margin-top:4px"><div class="progress-fill ${pctColor}" style="width:${Math.min(100, item.pct_complete)}%"></div></div>
          </td>
          <td class="num internal-only">${fmtVnd(item.unit_price_vnd)}</td>
          <td class="num internal-only"><strong>${fmtVnd(item.total_vnd)}</strong></td>
          <td>${statusBadge(item.status)}</td>
          <td style="font-size:12.5px;color:#475569;max-width:260px">${esc(item.note)}</td>
        </tr>`;
    })
    .join("");

  // Payment tranches (internal only)
  document.getElementById("tranches-tbody").innerHTML = DATA.meta.contract_financials.payment_tranches
    .map(
      (t) => `
      <tr>
        <td><strong>${esc(t.tranche)}</strong></td>
        <td>${esc(t.timing)}</td>
        <td class="num"><strong>${fmtVnd(t.amount_vnd)}</strong></td>
        <td>${statusBadge(t.status)}</td>
      </tr>`
    )
    .join("");
}

function renderDeps() {
  const deps = DATA.crv_dependencies;
  const total = deps.length;
  const overdue = deps.filter((d) => d.overdue_days > 0).length;
  const qaIssues = deps.filter((d) => d.status_2step.includes("QA Fail") || d.status_2step.includes("QA Partial")).length;
  const devCount = deps.filter((d) => d.crv_team === "Dev CRV").length;

  document.getElementById("deps-kpi-cards").innerHTML = `
    <div class="card"><div class="kpi-label">Tổng đầu việc chờ CRV</div><div class="kpi-value">${total}</div><div class="kpi-sub">Đang theo dõi trong T8 (12/2026)</div></div>
    <div class="card"><div class="kpi-label">Quá hạn SLA (&gt;0 ngày)</div><div class="kpi-value" style="color:#b91c1c">${overdue}</div><div class="kpi-sub">Cần escalate trong Weekly Sync</div></div>
    <div class="card"><div class="kpi-label">QA Fail / Cần bổ sung</div><div class="kpi-value" style="color:#b45309">${qaIssues}</div><div class="kpi-sub">Dev báo deploy nhưng kiểm live chưa đạt hết</div></div>
    <div class="card"><div class="kpi-label">Phụ thuộc Team Dev CRV</div><div class="kpi-value">${devCount}</div><div class="kpi-sub">Product / Team CRV khác: ${total - devCount}</div></div>
  `;

  const prio = document.getElementById("dep-prio").value;
  const team = document.getElementById("dep-team").value;
  const st = document.getElementById("dep-status").value;
  const q = (document.getElementById("dep-search").value || "").toLowerCase();

  const filtered = deps.filter((d) => {
    if (prio && d.priority !== prio) return false;
    if (team && d.crv_team !== team) return false;
    if (st === "overdue" && d.overdue_days <= 0) return false;
    if (st && st !== "overdue" && d.status_2step !== st) return false;
    if (q && !`${d.id} ${d.title} ${d.stream} ${d.crv_team} ${d.gtv_pic} ${d.kpi_impact} ${d.note}`.toLowerCase().includes(q)) return false;
    return true;
  });

  document.getElementById("deps-tbody").innerHTML = filtered
    .map(
      (d) => `
      <tr>
        <td><strong>${esc(d.id)}</strong></td>
        <td>${prioBadge(d.priority)}</td>
        <td>${esc(d.stream)}</td>
        <td>
          <div style="font-weight:700">${esc(d.title)}</div>
          ${d.note ? `<div style="font-size:12px;color:#64748b;margin-top:2px">${esc(d.note)}</div>` : ""}
          ${d.link ? `<div style="margin-top:3px"><a class="ext" href="${esc(d.link)}" target="_blank" rel="noopener">Mở Spec / Ticket ↗</a></div>` : ""}
        </td>
        <td><span class="badge badge-slate">${esc(d.crv_team)}</span></td>
        <td>${esc(d.gtv_pic)}</td>
        <td style="white-space:nowrap">${esc(d.deadline)}</td>
        <td class="num">${d.overdue_days > 0 ? `<span class="badge badge-red">+${d.overdue_days} ngày</span>` : `<span style="color:#64748b">Đúng hạn</span>`}</td>
        <td>${statusBadge(d.status_2step)}</td>
        <td style="font-size:12.5px;max-width:240px">${esc(d.kpi_impact)}</td>
      </tr>`
    )
    .join("");
}

function renderPlan() {
  const mFilter = document.getElementById("plan-month").value;
  const oFilter = document.getElementById("plan-owner").value;
  const sFilter = document.getElementById("plan-status").value;
  const q = (document.getElementById("plan-search").value || "").toLowerCase();

  const filtered = DATA.master_plan.filter((t) => {
    if (mFilter !== "ALL" && t.month_code !== mFilter) return false;
    if (oFilter && t.owner_team !== oFilter) return false;
    if (sFilter && t.status !== sFilter) return false;
    if (q && !`${t.id} ${t.contract_code} ${t.category} ${t.detail} ${t.pic} ${t.okr} ${t.note}`.toLowerCase().includes(q)) return false;
    return true;
  });

  document.getElementById("plan-tbody").innerHTML = filtered
    .map(
      (t) => `
      <tr>
        <td style="white-space:nowrap"><strong>${esc(t.id)}</strong></td>
        <td><span class="badge badge-slate">${esc(t.month_code)}</span></td>
        <td><span class="badge ${t.contract_code.startsWith("EX") ? "badge-purple" : "badge-blue"}">${esc(t.contract_code)}</span></td>
        <td style="font-weight:600">${esc(t.category)}</td>
        <td>
          <div>${esc(t.detail.slice(0, 220))}${t.detail.length > 220 ? "…" : ""}</div>
          ${t.note ? `<div style="font-size:12px;color:#64748b;margin-top:3px">Note: ${esc(t.note.slice(0, 140))}</div>` : ""}
          ${t.link ? `<div style="margin-top:2px"><a class="ext" href="${esc(t.link)}" target="_blank" rel="noopener">Link tài liệu ↗</a></div>` : ""}
        </td>
        <td><span class="badge ${t.owner_team === "CRV" ? "badge-amber" : "badge-slate"}">${esc(t.owner_team)}</span></td>
        <td>${esc(t.pic)}</td>
        <td style="white-space:nowrap">
          ${esc(t.deadline || "—")}
          ${t.overdue_days > 0 ? `<div><span class="badge badge-red">Trễ ${t.overdue_days}N</span></div>` : ""}
        </td>
        <td>${statusBadge(t.status)}</td>
      </tr>`
    )
    .join("");

  // OKR Q3 table
  document.getElementById("okr-tbody").innerHTML = DATA.q3_okrs
    .map(
      (o) => `
      <tr>
        <td style="font-weight:700">${esc(o.objective)}</td>
        <td>
          <div style="font-weight:600">${esc(o.kr)}</div>
          <details style="margin-top:4px"><summary>Xem chi tiết KR</summary><pre>${esc(o.kr_full)}</pre></details>
        </td>
        <td>${esc(o.pic)}</td>
        <td style="white-space:nowrap">${esc(o.deadline)}</td>
        <td>${statusBadge(o.status)}</td>
        <td style="font-size:12px;color:#475569">${esc(o.note)}</td>
      </tr>`
    )
    .join("");
}

function renderTech() {
  const items = DATA.tech_items;
  const p0 = items.filter((t) => t.priority === "P0").length;
  const verified = items.filter((t) => t.two_step_status === "Live Verified").length;
  const qaFail = items.filter((t) => t.two_step_status.includes("Fail") || t.two_step_status.includes("Partial")).length;
  const pending = items.filter((t) => t.two_step_status === "Pending CRV").length;

  document.getElementById("tech-kpi-cards").innerHTML = `
    <div class="card"><div class="kpi-label">Tổng lỗi Technical</div><div class="kpi-value">${items.length}</div><div class="kpi-sub">P0: ${p0} · P1: ${items.filter((t) => t.priority === "P1").length} · P2: ${items.filter((t) => t.priority === "P2").length}</div></div>
    <div class="card"><div class="kpi-label">Live Verified (Đạt)</div><div class="kpi-value" style="color:#15803d">${verified}</div><div class="kpi-sub">Đã kiểm chứng production đạt tiêu chí</div></div>
    <div class="card"><div class="kpi-label">QA Fail / Cần bổ sung</div><div class="kpi-value" style="color:#b91c1c">${qaFail}</div><div class="kpi-sub">Dev đã deploy nhưng còn lỗi tồn (check 04/12)</div></div>
    <div class="card"><div class="kpi-label">Chưa bắt đầu (Pending)</div><div class="kpi-value">${pending}</div><div class="kpi-sub">Trong đó có P0 #19 (JL 0 tin mở index)</div></div>
  `;

  const q = (document.getElementById("tech-search").value || "").toLowerCase();
  const filtered = items.filter((t) => {
    if (techFilter === "qa_issue" && !t.two_step_status.includes("Fail") && !t.two_step_status.includes("Partial")) return false;
    if (["P0", "P1", "P2"].includes(techFilter) && t.priority !== techFilter) return false;
    if (q && !`${t.id} ${t.title} ${t.page_group} ${t.ticket} ${t.qa_result}`.toLowerCase().includes(q)) return false;
    return true;
  });

  document.getElementById("tech-tbody").innerHTML = filtered
    .map(
      (t) => `
      <tr>
        <td><strong>${esc(t.id)}</strong></td>
        <td>${prioBadge(t.priority)}</td>
        <td>
          <div style="font-weight:700">${esc(t.title)}</div>
          <div style="font-size:12px;color:#64748b;margin-top:2px">Nhóm trang: ${esc(t.page_group)}</div>
        </td>
        <td>${esc(t.owner)}</td>
        <td><span class="badge badge-slate">${esc(t.dev_status)}</span></td>
        <td>${statusBadge(t.two_step_status)}</td>
        <td>${t.ticket ? `<a class="ext" href="${esc(t.ticket)}" target="_blank" rel="noopener">${esc(t.ticket.split("/").pop())} ↗</a>` : "—"}</td>
        <td style="max-width:340px">
          ${t.qa_result ? `<div style="font-size:12.5px;margin-bottom:4px">${esc(t.qa_result.slice(0, 160))}${t.qa_result.length > 160 ? "…" : ""}</div>` : '<span style="color:#94a3b8;font-size:12px">Chưa có kết quả QA</span>'}
          <details>
            <summary>Xem đầy đủ Spec / QA / Hướng xử lý</summary>
            ${t.qa_result ? `<pre><strong>GTV Fact-check:</strong>\n${esc(t.qa_result)}</pre>` : ""}
            ${t.gtv_next ? `<pre><strong>Hướng xử lý:</strong>\n${esc(t.gtv_next)}</pre>` : ""}
            ${t.action ? `<pre><strong>Việc cần làm:</strong>\n${esc(t.action)}</pre>` : ""}
          </details>
        </td>
      </tr>`
    )
    .join("");

  // Change Log timeline
  document.getElementById("changelog-list").innerHTML = DATA.changelog
    .map(
      (ev) => `
      <div class="tl-item ${esc(ev.severity)}">
        <div>
          <div class="tl-date">${esc(ev.date)}</div>
          <div style="margin-top:4px"><span class="badge ${ev.severity === "critical" ? "badge-red" : ev.severity === "warning" ? "badge-amber" : "badge-blue"}">${esc(ev.type)}</span></div>
        </div>
        <div>
          <div style="font-weight:700">${esc(ev.scope)}</div>
          <div style="font-size:13px;color:#334155;margin-top:3px">${esc(ev.summary)}</div>
          <div style="font-size:12px;color:#64748b;margin-top:4px"><strong>Tác động:</strong> ${esc(ev.impact)}</div>
        </div>
      </div>`
    )
    .join("");
}

function renderRecoveryChart() {
  const el = document.getElementById("rec-chart");
  if (!el || !DATA.recovery_scenarios) return;
  const plan = getActiveRecoveryPlan();
  if (!plan) return;

  const isPv = currentRecChartMetric === "pv";
  const recMap = {};
  plan.months.forEach((rm) => (recMap[rm.code] = rm));

  const months = DATA.runrate.months;
  const maxVal = Math.max(
    ...months.map((m) => {
      const actual = isPv ? m.pv_actual || 0 : m.apply_actual || 0;
      const recVal = recMap[m.code] ? (isPv ? recMap[m.code].pv_target : recMap[m.code].apply_target) : 0;
      const yoy = isPv ? m.pv_yoy || 0 : m.apply_yoy || 0;
      return Math.max(actual, recVal, yoy);
    }),
    1
  );

  const W = 980;
  const H = 260;
  const padL = 62;
  const padR = 20;
  const padT = 24;
  const padB = 46;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const slotW = plotW / months.length;
  const barW = Math.min(34, slotW * 0.52);
  const yPos = (v) => padT + plotH - (v / (maxVal * 1.15)) * plotH;

  let gridSvg = "";
  for (let i = 0; i <= 4; i++) {
    const val = (maxVal * 1.15 * i) / 4;
    const y = yPos(val);
    gridSvg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3,3" />`;
    gridSvg += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="11" fill="#64748b">${fmtMil(val)}</text>`;
  }

  let barsSvg = "";
  const yoyPts = [];
  months.forEach((m, idx) => {
    const cx = padL + slotW * idx + slotW / 2;
    const actual = isPv ? m.pv_actual : m.apply_actual;
    const yoy = isPv ? m.pv_yoy : m.apply_yoy;

    if (actual !== null && actual !== undefined) {
      const ya = yPos(actual);
      barsSvg += `<rect x="${cx - barW / 2}" y="${ya}" width="${barW}" height="${padT + plotH - ya}" rx="4" fill="#64748b"><title>${m.label} Thực tế: ${fmtNum(actual)}</title></rect>`;
      barsSvg += `<text x="${cx}" y="${ya - 5}" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">${fmtMil(actual)}</text>`;
    } else if (recMap[m.code]) {
      const val = isPv ? recMap[m.code].pv_target : recMap[m.code].apply_target;
      const yr = yPos(val);
      const col = currentScenario === "100" ? "#2563eb" : "#d97706";
      barsSvg += `<rect x="${cx - barW / 2}" y="${yr}" width="${barW}" height="${padT + plotH - yr}" rx="4" fill="${col}"><title>${m.label} Mục tiêu ${currentScenario}%: ${fmtNum(val)}</title></rect>`;
      barsSvg += `<text x="${cx}" y="${yr - 5}" text-anchor="middle" font-size="10" font-weight="700" fill="${col}">${fmtMil(val)}</text>`;
    }

    if (yoy) yoyPts.push({ x: cx, y: yPos(yoy), label: m.label, val: yoy });
    barsSvg += `<text x="${cx}" y="${H - 24}" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">${m.code}</text>`;
    barsSvg += `<text x="${cx}" y="${H - 10}" text-anchor="middle" font-size="10" fill="#64748b">${m.label.replace("/20", "/")}</text>`;
  });

  const polyPts = yoyPts.map((p) => `${p.x},${p.y}`).join(" ");
  let yoySvg = `<polyline fill="none" stroke="#16a34a" stroke-width="2" stroke-dasharray="4,2" points="${polyPts}" />`;
  yoyPts.forEach((p) => {
    yoySvg += `<circle cx="${p.x}" cy="${p.y}" r="3.5" fill="#16a34a" stroke="#fff" stroke-width="1.5"><title>${p.label} Cùng kỳ 2025: ${fmtNum(p.val)}</title></circle>`;
  });

  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;min-width:740px;height:auto;display:block;">${gridSvg}${barsSvg}${yoySvg}</svg>`;
}

function renderRecovery() {
  const rec = DATA.recovery_scenarios;
  const plan = getActiveRecoveryPlan();
  if (!rec || !plan) return;

  const is100 = plan.scenario_pct === 100;
  const accent = is100 ? "#2563eb" : "#b45309";
  const avgCr = ((plan.apply_5m_need / Math.max(1, plan.pv_5m_need)) * 100).toFixed(2);

  document.getElementById("rec-table-title").textContent = `${plan.label} — Lộ trình từng tháng T12/2026 – T04/2027`;

  document.getElementById("rec-kpi-cards").innerHTML = `
    <div class="card">
      <div class="kpi-label">Mục tiêu PV cả năm (${plan.scenario_pct}%)</div>
      <div class="kpi-value" style="color:${accent}">${fmtMil(plan.pv_annual_goal)}</div>
      <div class="kpi-sub">Đã đạt 7T: <strong>${fmtMil(rec.baseline_7m_pv)}</strong> · Còn thiếu 5T: <strong>${fmtMil(plan.pv_5m_need)}</strong></div>
    </div>
    <div class="card">
      <div class="kpi-label">BQ PV cần đẩy mỗi tháng (5T)</div>
      <div class="kpi-value" style="color:${accent}">${fmtMil(plan.pv_avg_month)}</div>
      <div class="kpi-sub">Gấp <strong>${(plan.pv_avg_month / rec.t11_pv).toFixed(2)}x</strong> so với T11 (${fmtMil(rec.t11_pv)})</div>
    </div>
    <div class="card">
      <div class="kpi-label">Mục tiêu Apply cả năm (${plan.scenario_pct}%)</div>
      <div class="kpi-value" style="color:${accent}">${fmtNum(plan.apply_annual_goal)}</div>
      <div class="kpi-sub">Đã đạt 7T: <strong>${fmtNum(rec.baseline_7m_apply)}</strong> · Còn thiếu 5T: <strong>${fmtNum(plan.apply_5m_need)}</strong></div>
    </div>
    <div class="card">
      <div class="kpi-label">BQ Apply/tháng & CR cần giữ</div>
      <div class="kpi-value" style="color:#15803d">${fmtNum(plan.apply_avg_month)}</div>
      <div class="kpi-sub">CR yêu cầu BQ: <strong>${avgCr}%</strong> (hiện T11 đang đạt <strong>1,79%</strong>)</div>
    </div>
  `;

  renderRecoveryChart();

  const rowsHtml = plan.months
    .map(
      (rm) => `
      <tr>
        <td><strong>${esc(rm.code)}</strong></td>
        <td><strong>${esc(rm.label)}</strong> <span style="color:#64748b;font-size:11.5px">(${rm.days}N)</span></td>
        <td class="num">${rm.weight_pv_pct}%</td>
        <td class="num"><strong style="color:${accent}">${fmtNum(rm.pv_target)}</strong></td>
        <td class="num">${fmtNum(rm.pv_per_day)}</td>
        <td class="num"><span class="badge ${rm.pv_vs_t11_x >= 3 ? "badge-red" : rm.pv_vs_t11_x >= 2 ? "badge-amber" : "badge-blue"}">${rm.pv_vs_t11_x}x</span></td>
        <td class="num">${rm.pv_yoy_pct !== null ? (rm.pv_yoy_pct >= 0 ? "+" : "") + rm.pv_yoy_pct + "%" : "—"}</td>
        <td class="num">${rm.weight_ap_pct}%</td>
        <td class="num"><strong style="color:${accent}">${fmtNum(rm.apply_target)}</strong></td>
        <td class="num">${fmtNum(rm.apply_per_day)}</td>
        <td class="num"><span class="badge badge-green">${rm.req_cr_pct}%</span></td>
        <td style="font-size:12.5px">${esc(rm.phase)}</td>
      </tr>`
    )
    .join("");

  const totalRow = `
    <tr style="background:#f1f5f9;font-weight:700;">
      <td>TỔNG 5T</td>
      <td>T12/26–T4/27</td>
      <td class="num">100%</td>
      <td class="num">${fmtNum(plan.pv_5m_need)}</td>
      <td class="num">${fmtNum(Math.round(plan.pv_5m_need / 151))}</td>
      <td class="num">—</td>
      <td class="num">—</td>
      <td class="num">100%</td>
      <td class="num">${fmtNum(plan.apply_5m_need)}</td>
      <td class="num">${fmtNum(Math.round(plan.apply_5m_need / 151))}</td>
      <td class="num">${avgCr}%</td>
      <td>Khớp tổng thiếu 5 tháng để đạt ${plan.scenario_pct}%</td>
    </tr>`;

  document.getElementById("rec-tbody").innerHTML = rowsHtml + totalRow;

  document.getElementById("rec-engines").innerHTML = rec.engines
    .map(
      (e) => `
      <div class="mini-item">
        <div class="mini-item-head">
          <div><span class="badge badge-blue">${esc(e.id)}</span> <strong>${esc(e.scope)}</strong></div>
          <span class="badge badge-slate">Hạn: ${esc(e.deadline)}</span>
        </div>
        <div class="mini-item-title">${esc(e.name)}</div>
        <div class="mini-item-desc" style="margin-top:4px">${esc(e.actions)}</div>
        <div class="mini-item-desc" style="margin-top:4px;color:#15803d"><strong>Tác động:</strong> ${esc(e.impact)}</div>
      </div>`
    )
    .join("");

  document.getElementById("rec-gate").innerHTML = rec.gate_criteria
    .map(
      (g) => `
      <div class="mini-item">
        <div class="mini-item-head">
          <div><span class="badge badge-amber">${esc(g.id)}</span> <strong>${esc(g.owner)}</strong></div>
          <span class="badge badge-red">Mốc: ${esc(g.target_date)}</span>
        </div>
        <div class="mini-item-title">${esc(g.criterion)}</div>
      </div>`
    )
    .join("");
}

function renderAll() {
  if (!DATA) return;
  renderHeaderMeta();
  renderExec();
  renderLedger();
  renderDeps();
  renderPlan();
  renderTech();
  renderRecovery();
}

async function syncGoogleSheets() {
  const btn = document.getElementById("btn-sync");
  if (location.protocol === "file:") {
    showToast("Đang mở file tĩnh (file://). Chạy `python3 serve.py` tại thư mục scope-system để bật nút Sync 1-click, hoặc chạy trực tiếp `python3 sync_scope_data.py`.", 6000);
    return;
  }
  btn.disabled = true;
  btn.textContent = "↻ Đang kéo dữ liệu...";
  try {
    const res = await fetch("/api/sync", { method: "POST" });
    const json = await res.json();
    if (!json.ok || !json.data) throw new Error(json.stderr || "Sync failed");
    DATA = json.data;
    renderAll();
    showToast(`✅ Đã đồng bộ dữ liệu real-time từ 2 Google Sheet (${DATA.meta.synced_at})!`);
  } catch (err) {
    showToast(`❌ Lỗi sync: ${err.message}`, 5000);
  } finally {
    btn.disabled = false;
    btn.textContent = "↻ Sync Google Sheet";
  }
}

function exportActiveCsv() {
  let headers = [];
  let rows = [];
  let filename = `careerviet-scope-${currentTab}-${currentMode}.csv`;

  if (currentTab === "ledger") {
    headers = currentMode === "internal"
      ? ["Ma", "Pham vi", "Nhom", "Hang muc", "DVT", "Cam ket", "Thuc te", "Nghiem thu", "Tien do %", "Don gia", "Thanh tien", "Trang thai", "Ghi chu"]
      : ["Ma", "Pham vi", "Nhom", "Hang muc", "DVT", "Cam ket", "Thuc te", "Nghiem thu", "Tien do %", "Trang thai", "Ghi chu"];
    rows = DATA.scope_ledger.map((x) =>
      currentMode === "internal"
        ? [x.code, x.scope_type, x.category, x.name, x.unit, x.qty_committed, x.qty_actual, x.qty_signed, x.pct_complete, x.unit_price_vnd, x.total_vnd, x.status, x.note]
        : [x.code, x.scope_type, x.category, x.name, x.unit, x.qty_committed, x.qty_actual, x.qty_signed, x.pct_complete, x.status, x.note]
    );
  } else if (currentTab === "deps") {
    headers = ["Ma", "Priority", "Mang", "Dau viec", "Doi CRV", "PIC GTV", "Deadline", "Qua han (ngay)", "Trang thai 2 lop", "Tac dong KPI"];
    rows = DATA.crv_dependencies.map((d) => [d.id, d.priority, d.stream, d.title, d.crv_team, d.gtv_pic, d.deadline, d.overdue_days, d.status_2step, d.kpi_impact]);
  } else if (currentTab === "plan") {
    headers = ["Ma", "Thang", "Ma HD", "Hang muc", "Chi tiet", "Owner", "PIC", "Deadline", "Qua han", "Trang thai"];
    rows = DATA.master_plan.map((t) => [t.id, t.month_code, t.contract_code, t.category, t.detail, t.owner_team, t.pic, t.deadline, t.overdue_days, t.status]);
  } else if (currentTab === "tech") {
    headers = ["Ma", "Priority", "Loi ky thuat", "Nhom trang", "Doi", "Trang thai Dev", "QA 2 lop", "Ticket", "Ket qua QA"];
    rows = DATA.tech_items.map((t) => [t.id, t.priority, t.title, t.page_group, t.owner, t.dev_status, t.two_step_status, t.ticket, t.qa_result]);
  } else if (currentTab === "recovery") {
    const plan = getActiveRecoveryPlan();
    filename = `careerviet-kpi-recovery-${currentScenario}pct-${currentMode}.csv`;
    headers = ["Thang", "Ky", "Ty trong PV %", "PV Can dat", "PV/ngay", "Gap vs T11", "PV YoY %", "Ty trong Apply %", "Apply Can dat", "Apply/ngay", "CR yeu cau %", "Pha thuc thi"];
    rows = plan ? plan.months.map((rm) => [rm.code, rm.label, rm.weight_pv_pct, rm.pv_target, rm.pv_per_day, rm.pv_vs_t11_x, rm.pv_yoy_pct ?? "", rm.weight_ap_pct, rm.apply_target, rm.apply_per_day, rm.req_cr_pct, rm.phase]) : [];
  } else {
    headers = ["Thang", "Ky", "PV Muc tieu", "PV Thuc te", "% PV", "Apply Muc tieu", "Apply Thuc te", "% Apply", "CR %"];
    rows = DATA.runrate.months.map((m) => [m.code, m.label, m.pv_target, m.pv_actual ?? "", m.pv_pct ?? "", m.apply_target, m.apply_actual ?? "", m.apply_pct ?? "", m.cr_pct ?? ""]);
  }

  const csvCell = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const csv = "\uFEFF" + [headers.map(csvCell).join(","), ...rows.map((r) => r.map(csvCell).join(","))].join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  URL.revokeObjectURL(a.href);
  showToast(`⬇ Đã xuất file ${filename}`);
}

// Bootstrap: prefer fresh /api/data when served via serve.py, fallback to embedded window.SCOPE_DATA
(async function init() {
  if (location.protocol !== "file:") {
    try {
      const res = await fetch("/api/data");
      if (res.ok) DATA = await res.json();
    } catch (_) {
      // Fallback to embedded SCOPE_DATA
    }
  }
  renderAll();
})();
