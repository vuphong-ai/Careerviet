/* CareerViet.vn Backlink Health Command Center — Frontend Engine */
(() => {
  let DATA = window.BACKLINK_DATA || null;
  let viewMode = "internal";
  let radarFilter = "all";
  let vendorFilter = "all";
  let vendorQuery = "";
  let simMode = "before";

  const fmtInt = n => (n === null || n === undefined || n === "" || isNaN(n)) ? "—" : Math.round(Number(n)).toLocaleString("en-US");
  const fmtDec = (n, d = 1) => (n === null || n === undefined || n === "" || isNaN(n)) ? "—" : Number(n).toFixed(d);
  const fmtPct = (n, d = 1) => (n === null || n === undefined || n === "" || isNaN(n)) ? "—" : (Number(n) * 100).toFixed(d) + "%";
  const esc = s => String(s ?? "").replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));

  function showToast(msg, ms = 3600) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.remove("show"), ms);
  }

  function statusBadge(text) {
    const t = String(text || "");
    if (t.includes("🔴")) return `<span class="badge b-red">${esc(t)}</span>`;
    if (t.includes("🟡") || t.includes("🟠")) return `<span class="badge b-amber">${esc(t)}</span>`;
    if (t.includes("🟢")) return `<span class="badge b-green">${esc(t)}</span>`;
    if (t.includes("⏳")) return `<span class="badge b-gray">${esc(t)}</span>`;
    return `<span class="badge b-blue">${esc(t || "—")}</span>`;
  }

  function prioBadge(p) {
    if (p === "P0") return `<span class="badge b-red">P0</span>`;
    if (p === "P1") return `<span class="badge b-amber">P1</span>`;
    return `<span class="badge b-gray">${esc(p || "P2")}</span>`;
  }

  /* ================== TOPBAR & HEADER ================== */
  function renderHeader() {
    const meta = DATA.meta || {};
    const ah = DATA.ahrefs || {};
    document.getElementById("sync-status-label").textContent =
      `Synced: ${meta.synced_at || "09/12/2026"} · Kỳ: ${meta.latest_period || "T12/2026"}`;
    const rem = ah.units_remaining ?? 22;
    const lim = ah.units_limit ?? 800000;
    document.getElementById("ahrefs-pill").textContent =
      `Ahrefs API: ${fmtInt(rem)} / ${fmtInt(lim)} units (Reset ${ah.reset_date || "2026-12-17"})`;

    const dangers = (DATA.radar || []).filter(r => r.status.includes("🔴")).length;
    document.getElementById("badge-alerts").textContent = dangers;

    const badgeSt = document.getElementById("ahrefs-badge-status");
    if (badgeSt) {
      if (ah.live_pulled) {
        badgeSt.className = "badge b-green";
        badgeSt.textContent = "Live Pulled OK";
      } else if (rem >= 500) {
        badgeSt.className = "badge b-green";
        badgeSt.textContent = `Sẵn sàng (${fmtInt(rem)} units)`;
      } else {
        badgeSt.className = "badge b-amber";
        badgeSt.textContent = `Còn ${fmtInt(rem)} units · Reset ${ah.reset_date || "17/12"}`;
      }
    }
  }

  /* ================== TAB 1: OVERVIEW ================== */
  function renderKPIs() {
    const k = DATA.kpis;
    const score = Number(k.health_score || 0);
    const radius = 28;
    const circ = 2 * Math.PI * radius;
    const dash = circ * (Math.min(100, Math.max(0, score)) / 100);
    const ringColor = score >= 80 ? "#34d399" : score >= 60 ? "#fbbf24" : "#f87171";

    document.getElementById("kpi-strip").innerHTML = `
      <div class="kpi-card health-card">
        <svg width="70" height="70" viewBox="0 0 70 70" style="flex-shrink:0">
          <circle cx="35" cy="35" r="${radius}" fill="none" stroke="rgba(255,255,255,0.18)" stroke-width="7"/>
          <circle cx="35" cy="35" r="${radius}" fill="none" stroke="${ringColor}" stroke-width="7"
            stroke-dasharray="${dash.toFixed(1)} ${circ.toFixed(1)}" stroke-linecap="round" transform="rotate(-90 35 35)"/>
          <text x="35" y="39" text-anchor="middle" fill="#fff" font-size="18" font-weight="800">${score}</text>
        </svg>
        <div>
          <div class="kpi-label">Backlink Health Score</div>
          <div style="font-size:15px;font-weight:800;margin:3px 0;">${esc(k.health_sub || "Trung bình")}</div>
          <div class="kpi-sub">Thang điểm 100 · 5 trụ cột</div>
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Domain Rating (DR)</div>
        <div class="kpi-val">${fmtInt(k.dr)}</div>
        <div class="kpi-sub">${esc(k.dr_sub)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Tổng RD Live (08/12)</div>
        <div class="kpi-val">${fmtInt(k.total_rd)}</div>
        <div class="kpi-sub">${esc(k.total_rd_sub)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">RD Sạch (DR ≥ 30)</div>
        <div class="kpi-val" style="color:var(--green)">${fmtInt(k.clean_rd)}</div>
        <div class="kpi-sub">${esc(k.clean_rd_sub)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Tỉ Lệ Dofollow RD</div>
        <div class="kpi-val">${fmtPct(k.df_rd_pct)}</div>
        <div class="kpi-sub">${esc(k.df_rd_sub)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">DR Trung Vị (Median)</div>
        <div class="kpi-val" style="color:var(--accent)">${fmtDec(k.median_dr, 1)}</div>
        <div class="kpi-sub">${esc(k.median_dr_sub)}</div>
      </div>
    `;
  }

  function renderRDTrendChart() {
    const rows = (DATA.monthly_rd || []).filter(r => r.total_rd && r.total_rd > 0);
    const W = 580, H = 250, padL = 46, padR = 46, padT = 22, padB = 34;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const maxY = Math.max(...rows.map(r => r.total_rd), 1000) * 1.1;
    const slotW = plotW / Math.max(rows.length, 1);
    const barW = Math.min(54, slotW * 0.52);

    let grid = "";
    for (let i = 0; i <= 4; i++) {
      const y = padT + (plotH * i) / 4;
      const val = Math.round(maxY * (1 - i / 4));
      grid += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3 3"/>`;
      grid += `<text x="${padL - 6}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="#64748b">${fmtInt(val)}</text>`;
    }

    let bars = "";
    const linePts = [];
    rows.forEach((r, idx) => {
      const cx = padL + slotW * (idx + 0.5);
      const x = cx - barW / 2;
      const clean = (r.dr70 || 0) + (r.dr50_69 || 0) + (r.dr30_49 || 0);
      const mid = r.dr10_29 || 0;
      const weak = r.dr_lt10 || 0;

      const hClean = (clean / maxY) * plotH;
      const hMid = (mid / maxY) * plotH;
      const hWeak = (weak / maxY) * plotH;

      const yClean = padT + plotH - hClean;
      const yMid = yClean - hMid;
      const yWeak = yMid - hWeak;

      bars += `<rect x="${x}" y="${yClean}" width="${barW}" height="${hClean}" fill="#10b981"><title>${esc(r.period)} · Sạch DR≥30: ${fmtInt(clean)}</title></rect>`;
      bars += `<rect x="${x}" y="${yMid}" width="${barW}" height="${hMid}" fill="#f59e0b"><title>${esc(r.period)} · DR 10–29: ${fmtInt(mid)}</title></rect>`;
      bars += `<rect x="${x}" y="${yWeak}" width="${barW}" height="${hWeak}" fill="#ef4444" rx="3"><title>${esc(r.period)} · Yếu/Rác DR&lt;10: ${fmtInt(weak)}</title></rect>`;
      bars += `<text x="${cx}" y="${yWeak - 5}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0f294a">${fmtInt(r.total_rd)}</text>`;
      bars += `<text x="${cx}" y="${H - 12}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#475569">${esc(r.period.split(" ")[0])}</text>`;

      const pctY = padT + plotH - ((r.clean_pct || 0) / 0.6) * plotH;
      linePts.push({ cx, y: Math.max(padT + 8, pctY), pct: r.clean_pct || 0 });
    });

    let poly = "";
    if (linePts.length > 1) {
      poly += `<polyline fill="none" stroke="#1b4d89" stroke-width="2.5" points="${linePts.map(p => `${p.cx},${p.y}`).join(" ")}"/>`;
    }
    linePts.forEach(p => {
      poly += `<circle cx="${p.cx}" cy="${p.y}" r="4.5" fill="#1b4d89" stroke="#fff" stroke-width="1.5"/>`;
      poly += `<text x="${p.cx}" y="${p.y - 8}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1b4d89">${fmtPct(p.pct)}</text>`;
    });

    document.getElementById("chart-rd-trend").innerHTML = `
      <svg viewBox="0 0 ${W} ${H}" width="100%" style="max-height:260px;">
        ${grid}${bars}${poly}
      </svg>`;
  }

  function renderCompOverviewChart() {
    const cs = DATA.comp_score || [];
    const getRow = kw => cs.find(r => r.metric.toLowerCase().includes(kw)) || {};
    const rClean = getRow("rd sạch");
    const rDf = getRow("dofollow rd");
    const rEdu = getRow("trường đại học");
    const rComp = getRow("company page");

    const brands = [
      { label: "CareerViet", vals: [rClean.crv_num || 557, rDf.crv_num || 404, rEdu.crv_num || 112, rComp.crv_num || 5] },
      { label: "TopCV", vals: [rClean.topcv_num || 587, rDf.topcv_num || 383, rEdu.topcv_num || 76, rComp.topcv_num || 134] },
      { label: "Vieclam24h", vals: [rClean.vl24h_num || 566, rDf.vl24h_num || 385, rEdu.vl24h_num || 72, rComp.vl24h_num || 45] },
      { label: "VietnamWorks", vals: [rClean.vnw_num || 642, rDf.vnw_num || 448, rEdu.vnw_num || 80, rComp.vnw_num || 49] },
    ];
    const colors = ["#1b4d89", "#10b981", "#8b5cf6", "#f97316"];
    const names = ["RD Sạch", "DF Sạch", "Trường ĐH", "Company Page"];

    const W = 580, H = 250, padL = 42, padR = 16, padT = 22, padB = 34;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const maxY = 700;
    const groupW = plotW / brands.length;
    const barW = 22;

    let svg = "";
    for (let i = 0; i <= 4; i++) {
      const y = padT + (plotH * i) / 4;
      const v = Math.round(maxY * (1 - i / 4));
      svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3 3"/>`;
      svg += `<text x="${padL - 6}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="#64748b">${v}</text>`;
    }

    brands.forEach((b, bi) => {
      const gStart = padL + groupW * bi + (groupW - barW * 4 - 9) / 2;
      b.vals.forEach((v, vi) => {
        const x = gStart + vi * (barW + 3);
        const h = (v / maxY) * plotH;
        const y = padT + plotH - h;
        svg += `<rect x="${x}" y="${y}" width="${barW}" height="${Math.max(2, h)}" fill="${colors[vi]}" rx="3"><title>${b.label} · ${names[vi]}: ${v}</title></rect>`;
        if (v >= 40 || vi === 3) {
          svg += `<text x="${x + barW / 2}" y="${y - 4}" text-anchor="middle" font-size="9.5" font-weight="700" fill="${colors[vi]}">${v}</text>`;
        }
      });
      svg += `<text x="${padL + groupW * (bi + 0.5)}" y="${H - 12}" text-anchor="middle" font-size="11" font-weight="${bi === 0 ? "800" : "600"}" fill="${bi === 0 ? "#0b1f3a" : "#475569"}">${b.label}</text>`;
    });

    document.getElementById("chart-comp-overview").innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="max-height:260px;">${svg}</svg>`;
  }

  function renderRadar() {
    const internalCodes = new Set(["EW-03", "EW-06", "EW-07"]);
    const rows = (DATA.radar || []).filter(r => {
      if (viewMode === "client" && internalCodes.has(r.code)) return false;
      if (radarFilter === "danger") return r.status.includes("🔴");
      if (radarFilter === "warn") return r.status.includes("🟡");
      if (radarFilter === "P0") return r.priority === "P0";
      return true;
    });

    document.getElementById("radar-tbody").innerHTML = rows.map(r => `
      <tr>
        <td class="mono" style="font-weight:700;color:var(--blue)">${esc(r.code)}</td>
        <td><span class="badge b-gray">${esc(r.pillar)}</span></td>
        <td style="font-weight:600;color:var(--navy)">${esc(r.metric)}</td>
        <td class="num" style="font-weight:800">${esc(r.current)}</td>
        <td class="center"><span class="mono">${esc(r.threshold)}</span></td>
        <td class="center">${statusBadge(r.status)}</td>
        <td class="center">${prioBadge(r.priority)}</td>
        <td style="font-size:12.4px">${esc(r.action)}</td>
        <td style="white-space:nowrap">${esc(r.owner)}</td>
        <td style="white-space:nowrap;font-weight:600">${esc(r.deadline)}</td>
      </tr>
    `).join("") || `<tr><td colspan="10" class="center" style="padding:20px;color:var(--muted)">Không có cảnh báo nào khớp bộ lọc.</td></tr>`;
  }

  /* ================== TAB 2: QUALITY & VELOCITY ================== */
  function renderVelocityChart() {
    const vel = DATA.velocity || [];
    const W = 580, H = 250, padL = 38, padR = 16, padT = 22, padB = 34;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const maxY = Math.max(...vel.map(v => v.total), 120) * 1.12;
    const slotW = plotW / Math.max(vel.length, 1);
    const barW = Math.min(28, slotW * 0.62);

    let svg = "";
    for (let i = 0; i <= 4; i++) {
      const y = padT + (plotH * i) / 4;
      const v = Math.round(maxY * (1 - i / 4));
      svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3 3"/>`;
      svg += `<text x="${padL - 6}" y="${y + 4}" text-anchor="end" font-size="10" fill="#64748b">${v}</text>`;
    }

    vel.forEach((v, idx) => {
      const cx = padL + slotW * (idx + 0.5);
      const x = cx - barW / 2;
      const h50 = (v.dr50 / maxY) * plotH;
      const h30 = (v.dr30_49 / maxY) * plotH;
      const h0 = (v.dr_lt10 / maxY) * plotH;
      const y50 = padT + plotH - h50;
      const y30 = y50 - h30;
      const y0 = y30 - h0;

      svg += `<rect x="${x}" y="${y50}" width="${barW}" height="${h50}" fill="#1b4d89"><title>${v.month} · DR≥50: ${v.dr50}</title></rect>`;
      svg += `<rect x="${x}" y="${y30}" width="${barW}" height="${h30}" fill="#10b981"><title>${v.month} · DR 30-49: ${v.dr30_49}</title></rect>`;
      svg += `<rect x="${x}" y="${y0}" width="${barW}" height="${h0}" fill="#cbd5e1" rx="2"><title>${v.month} · DR&lt;10: ${v.dr_lt10}</title></rect>`;
      const cleanSum = v.dr50 + v.dr30_49;
      if (cleanSum >= 15) {
        svg += `<text x="${cx}" y="${y30 - 4}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0f294a">${cleanSum}</text>`;
      }
      const lbl = v.month.slice(5, 7);
      svg += `<text x="${cx}" y="${H - 12}" text-anchor="middle" font-size="10" font-weight="600" fill="#475569">T${lbl}</text>`;
    });

    // Competitor pace line (21 clean RD/month)
    const yBench = padT + plotH - (21 / maxY) * plotH;
    svg += `<line x1="${padL}" y1="${yBench}" x2="${W - padR}" y2="${yBench}" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="5 4"/>`;
    svg += `<text x="${W - padR - 4}" y="${yBench - 5}" text-anchor="end" font-size="10" font-weight="700" fill="#dc2626">Nhịp sạch đối thủ (~21/tháng)</text>`;

    document.getElementById("chart-velocity").innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="max-height:260px;">${svg}</svg>`;
  }

  function renderTiers() {
    const tiers = (DATA.tiers || []).filter(t => !t.tier.startsWith("TỔNG"));
    const colors = ["#10b981", "#2563eb", "#f59e0b", "#ef4444"];
    document.getElementById("tiers-visual").innerHTML = tiers.map((t, i) => `
      <div style="margin-bottom:14px;">
        <div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:4px;">
          <strong style="color:var(--navy)">${esc(t.tier)}</strong>
          <span><strong>${fmtInt(t.rd_oct)}</strong> RD (${fmtPct(t.pct_oct)}) · Mất T10→T12: <strong style="color:${i === 0 ? "#dc2626" : "#059669"}">-${fmtInt(t.lost_oct_dec)}</strong> (${fmtPct(t.pct_lost)})</span>
        </div>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.min(100, (t.pct_oct || 0) * 100)}%;background:${colors[i]}"></div></div>
        <div style="font-size:11.8px;color:var(--muted);margin-top:4px;">${esc(t.note)}</div>
      </div>
    `).join("");
  }

  function renderMonthlyRDTable() {
    document.getElementById("monthly-rd-tbody").innerHTML = (DATA.monthly_rd || []).map((r, i) => {
      const isLatest = r.period.includes("12/2026");
      const isFuture = !r.total_rd;
      const cls = isLatest ? "row-hl" : isFuture ? "row-muted" : "";
      return `
        <tr class="${cls}">
          <td style="font-weight:700">${esc(r.period)}</td>
          <td>${esc(r.filter)}</td>
          <td class="num">${fmtInt(r.dr)}</td>
          <td class="num"><strong>${fmtInt(r.total_rd)}</strong></td>
          <td class="num">${esc(r.mom || "—")}</td>
          <td class="num">${fmtInt(r.df_rd)}</td>
          <td class="num">${fmtPct(r.df_pct)}</td>
          <td class="num">${fmtDec(r.median_dr, 1)}</td>
          <td class="num">${fmtInt(r.dr70)}</td>
          <td class="num">${fmtInt(r.dr50_69)}</td>
          <td class="num">${fmtInt(r.dr30_49)}</td>
          <td class="num">${fmtInt(r.dr_lt10)}</td>
          <td class="num" style="font-weight:700;color:var(--green)">${fmtPct(r.clean_pct)}</td>
          <td class="num">${fmtPct(r.tr100_pct)}</td>
          <td class="num">${fmtInt(r.disavow_overlap)}</td>
          <td>${statusBadge(r.status)}</td>
        </tr>`;
    }).join("");
  }

  function renderVendorQA() {
    const q = vendorQuery.trim().toLowerCase();
    const rows = (DATA.vendor_qa || []).filter(r => {
      if (r.is_total) return true;
      if (vendorFilter === "bad" && !r.status.includes("🔴")) return false;
      if (vendorFilter === "ok" && !r.status.includes("🟢")) return false;
      if (q && !r.domain.toLowerCase().includes(q) && !r.action.toLowerCase().includes(q)) return false;
      return true;
    });

    document.getElementById("vendor-qa-tbody").innerHTML = rows.map(r => `
      <tr class="${r.is_total ? "row-tot" : ""}">
        <td class="mono" style="font-weight:700;color:var(--navy)">${esc(r.domain)}</td>
        <td>${esc(r.pkg)}</td>
        <td class="num">${fmtDec(r.dr, r.is_total ? 1 : 0)}</td>
        <td class="num"><strong>${fmtInt(r.links)}</strong></td>
        <td class="num" style="color:var(--green);font-weight:700">${fmtInt(r.df)}</td>
        <td class="num" style="color:${r.nf > 0 ? "var(--red)" : "var(--muted)"};font-weight:${r.nf > 0 ? "700" : "400"}">${fmtInt(r.nf)}</td>
        <td class="num" style="color:${r.nf_pct > 0.1 ? "var(--red)" : "var(--text)"};font-weight:700">${fmtPct(r.nf_pct)}</td>
        <td>${statusBadge(r.status)}</td>
        <td style="font-size:12.3px">${esc(r.action)}</td>
      </tr>
    `).join("");
  }

  /* ================== TAB 3: ANCHOR TEXT ================== */
  function renderAnchorChart() {
    const groups = (DATA.anchor_groups || []).filter(g => !g.is_total);
    const W = 920, rowH = 38, padL = 230, padR = 56, padT = 10;
    const H = padT + groups.length * rowH + 20;
    const plotW = W - padL - padR;
    const maxPct = 0.60;

    let svg = "";
    [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6].forEach(p => {
      const x = padL + (p / maxPct) * plotW;
      svg += `<line x1="${x}" y1="${padT}" x2="${x}" y2="${H - 18}" stroke="#e2e8f0" stroke-dasharray="3 3"/>`;
      svg += `<text x="${x}" y="${H - 4}" text-anchor="middle" font-size="10.5" fill="#64748b">${Math.round(p * 100)}%</text>`;
    });

    groups.forEach((g, i) => {
      const y0 = padT + i * rowH;
      const lbl = g.group.length > 32 ? g.group.slice(0, 31) + "…" : g.group;
      svg += `<text x="${padL - 8}" y="${y0 + 18}" text-anchor="end" font-size="11.5" font-weight="600" fill="#1e293b">${esc(lbl)}</text>`;
      const vals = [
        { v: g.crv_rd_pct, c: "#2563eb", dy: 4 },
        { v: g.serp_site_pct, c: "#10b981", dy: 14 },
        { v: g.serp_jl_pct, c: "#f59e0b", dy: 24 },
      ];
      vals.forEach(item => {
        const bw = Math.max(2, (Math.min(maxPct, item.v) / maxPct) * plotW);
        svg += `<rect x="${padL}" y="${y0 + item.dy}" width="${bw}" height="8" rx="3" fill="${item.c}"/>`;
        if (item.v >= 0.02) {
          svg += `<text x="${padL + bw + 5}" y="${y0 + item.dy + 7.5}" font-size="9.5" font-weight="700" fill="${item.c}">${fmtPct(item.v)}</text>`;
        }
      });
    });

    document.getElementById("chart-anchors").innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%">${svg}</svg>`;
  }

  function renderAnchorTables() {
    const risks = (DATA.anchor_risks || []).filter(r => {
      if (viewMode === "client" && (r.scope.includes("Textlink") || r.anchor.includes("Bình Bương") || r.anchor.includes("tim việc làm"))) return false;
      return true;
    });
    document.getElementById("anchor-risks-tbody").innerHTML = risks.map(r => `
      <tr>
        <td style="font-weight:700;color:var(--navy)">${esc(r.anchor)}</td>
        <td>${esc(r.scope)}</td>
        <td class="num" style="font-weight:800">${esc(r.value)}</td>
        <td class="num">${esc(r.ceiling)}</td>
        <td>${statusBadge(r.status)}</td>
        <td style="font-size:12.2px;color:var(--muted)">${esc(r.source)}</td>
        <td style="font-size:12.4px">${esc(r.action)}</td>
      </tr>
    `).join("");

    document.getElementById("anchor-groups-tbody").innerHTML = (DATA.anchor_groups || []).map(g => `
      <tr class="${g.is_total ? "row-tot" : ""}">
        <td style="font-weight:700">${esc(g.group)}</td>
        <td><span class="badge ${g.bucket === "AN TOÀN" ? "b-green" : g.bucket === "TỪ KHÓA" ? "b-amber" : "b-gray"}">${esc(g.bucket)}</span></td>
        <td class="num">${fmtInt(g.crv_rd)}</td>
        <td class="num" style="font-weight:700">${fmtPct(g.crv_rd_pct)}</td>
        <td class="num">${fmtInt(g.crv_links)}</td>
        <td class="num">${fmtPct(g.crv_links_pct)}</td>
        <td>${esc(g.gtv_target)}</td>
        <td class="num">${fmtPct(g.serp_site_pct)}</td>
        <td class="num">${fmtPct(g.serp_jl_pct)}</td>
        <td style="font-size:12.2px">${esc(g.verdict)}</td>
      </tr>
    `).join("");
  }

  /* ================== TAB 4: BACKLINK RATIOS & SIMULATOR ================== */
  function renderSimulator() {
    const isAfter = simMode === "after";
    const cards = isAfter ? [
      { lbl: "Domain Rating (DR)", val: "72", sub: "Giữ nguyên 72 (xấu nhất 71)", col: "var(--green)" },
      { lbl: "Tổng DF Backlinks", val: "566,128", sub: "−94.2% link ảo mirror/canonical", col: "var(--navy)" },
      { lbl: "Tập Trung Top 3 Domains", val: "43.4%", sub: "🟢 Về dưới ngưỡng an toàn <50%!", col: "var(--green)" },
      { lbl: "Tỉ Lệ Link / RD", val: "450", sub: "Sạch hơn gấp 17 lần (từ 7,826)", col: "var(--accent)" },
    ] : [
      { lbl: "Domain Rating (DR)", val: "72", sub: "953 DF RDs (43 DR≥80)", col: "var(--navy)" },
      { lbl: "Tổng DF Backlinks", val: "9,860,641", sub: "Riêng tuoitre.vn: 9,294,513", col: "var(--navy)" },
      { lbl: "Tập Trung Top 1 Domain", val: "94.3%", sub: "🔴 Vượt xa ngưỡng an toàn <30%", col: "var(--red)" },
      { lbl: "Tỉ Lệ Link / RD", val: "7,826", sub: "🔴 Quá cao do mirror vieclam.tuoitre.vn", col: "var(--red)" },
    ];
    document.getElementById("sim-cards").innerHTML = cards.map(c => `
      <div class="kpi-card">
        <div class="kpi-label">${c.lbl}</div>
        <div class="kpi-val" style="color:${c.col}">${c.val}</div>
        <div class="kpi-sub">${c.sub}</div>
      </div>
    `).join("");
  }

  function renderAttrBars() {
    const attrs = (DATA.bl_attrs || []).filter(a => !(viewMode === "client" && a.level.includes("Textlink Vendor")));
    document.getElementById("attr-bars").innerHTML = attrs.map(a => `
      <div style="margin-bottom:16px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px;gap:8px;flex-wrap:wrap;">
          <strong style="font-size:12.8px;color:var(--navy)">${esc(a.level)}</strong>
          ${statusBadge(a.status)}
        </div>
        <div style="display:flex;height:14px;border-radius:999px;overflow:hidden;background:#e2e8f0;">
          <div style="width:${(a.df_pct * 100).toFixed(1)}%;background:#10b981;" title="Dofollow: ${fmtPct(a.df_pct)}"></div>
          <div style="width:${(a.nf_pct * 100).toFixed(1)}%;background:#f43f5e;" title="Nofollow: ${fmtPct(a.nf_pct)}"></div>
        </div>
        <div style="display:flex;justify-content:space-between;font-size:11.8px;color:var(--muted);margin-top:4px;">
          <span>Dofollow: <strong style="color:var(--green)">${fmtInt(a.df)} (${fmtPct(a.df_pct)})</strong></span>
          <span>Nofollow: <strong style="color:var(--red)">${fmtInt(a.nf)} (${fmtPct(a.nf_pct)})</strong> · Chuẩn: ${esc(a.benchmark)}</span>
        </div>
      </div>
    `).join("");
  }

  function renderTargetsChart() {
    const rows = (DATA.bl_targets || []).filter(r => !r.is_total);
    const W = 580, H = 250, padL = 42, padR = 12, padT = 18, padB = 46;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const maxY = 0.65;
    const gW = plotW / rows.length;
    const bW = 12;
    const cols = ["#2563eb", "#10b981", "#f59e0b", "#8b5cf6"];

    let svg = "";
    [0, 0.2, 0.4, 0.6].forEach(p => {
      const y = padT + plotH - (p / maxY) * plotH;
      svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3 3"/>`;
      svg += `<text x="${padL - 5}" y="${y + 4}" text-anchor="end" font-size="10" fill="#64748b">${Math.round(p * 100)}%</text>`;
    });

    rows.forEach((r, ri) => {
      const vals = [r.crv_pct, r.topcv_pct, r.vl24h_pct, r.vnw_pct];
      const gx = padL + ri * gW + (gW - bW * 4 - 6) / 2;
      vals.forEach((v, vi) => {
        const h = Math.max(1, (Math.min(maxY, v) / maxY) * plotH);
        svg += `<rect x="${gx + vi * (bW + 2)}" y="${padT + plotH - h}" width="${bW}" height="${h}" fill="${cols[vi]}" rx="2"><title>${r.group}: ${fmtPct(v)}</title></rect>`;
      });
      const shortLbl = r.group.split("(")[0].trim().slice(0, 12);
      svg += `<text x="${padL + gW * (ri + 0.5)}" y="${H - 18}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#475569">${esc(shortLbl)}</text>`;
    });

    document.getElementById("chart-targets").innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="max-height:260px;">${svg}</svg>`;
  }

  function renderConcTable() {
    document.getElementById("conc-tbody").innerHTML = (DATA.bl_conc || []).map(c => `
      <tr class="${c.metric.startsWith("TỔNG") ? "row-tot" : ""}">
        <td style="font-weight:700">${esc(c.metric)}</td>
        <td class="mono">${esc(c.domain)}</td>
        <td class="num"><strong>${fmtInt(c.df_links)}</strong></td>
        <td class="num" style="font-weight:700">${c.pct !== null ? fmtPct(c.pct) : "—"}</td>
        <td>${esc(c.threshold)}</td>
        <td>${statusBadge(c.status)}</td>
        <td style="font-size:12.3px">${esc(c.post_tuoitre)}</td>
      </tr>
    `).join("");
  }

  /* ================== TAB 5: COMPETITOR BENCHMARK ================== */
  function renderCompetitors() {
    document.getElementById("comp-score-tbody").innerHTML = (DATA.comp_score || []).map(r => `
      <tr>
        <td style="font-weight:700;color:var(--navy)">${esc(r.metric)}</td>
        <td class="num" style="background:#eff6ff;font-weight:800;color:var(--navy)">${esc(r.crv)}</td>
        <td class="num">${esc(r.topcv)}</td>
        <td class="num">${esc(r.vl24h)}</td>
        <td class="num">${esc(r.vnw)}</td>
        <td class="num" style="font-weight:700">${esc(r.avg3)}</td>
        <td class="num" style="font-weight:800;color:${String(r.gap).startsWith("-") ? "var(--red)" : "var(--green)"}">${esc(r.gap)}</td>
        <td>${statusBadge(r.status)}</td>
      </tr>
    `).join("");

    document.getElementById("comp-gap-tbody").innerHTML = (DATA.comp_gap || []).map(r => `
      <tr>
        <td style="font-weight:700">${esc(r.page)}</td>
        <td class="num" style="background:#eff6ff;font-weight:800">${fmtInt(r.crv)}</td>
        <td class="num">${fmtInt(r.topcv)}</td>
        <td class="num">${fmtInt(r.vl24h)}</td>
        <td class="num">${fmtInt(r.vnw)}</td>
        <td class="num" style="font-weight:700">${fmtInt(r.max_comp)}</td>
        <td class="internal-only" style="font-size:12px">${esc(r.t10_pushed)}</td>
        <td style="font-size:12.3px">${esc(r.note)}</td>
      </tr>
    `).join("");

    document.getElementById("comp-ws-cards").innerHTML = (DATA.comp_ws || []).map(w => `
      <div style="border:1px solid var(--border);border-radius:12px;padding:15px;background:#fafcff;display:flex;flex-direction:column;gap:8px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
          <strong style="color:var(--navy);font-size:13.5px">${esc(w.workstream)}</strong>
          ${statusBadge(w.status)}
        </div>
        <div style="font-size:12.2px;color:var(--muted)">Đối thủ làm mẫu: <strong>${esc(w.model_comp)}</strong> · Tiềm năng: <strong>${esc(w.potential)}</strong></div>
        <div style="font-size:12.5px;color:var(--text);background:#fff;border:1px solid var(--border);border-radius:8px;padding:9px 11px;">
          <strong>Hành động Q1/2027:</strong> ${esc(w.action)}
        </div>
      </div>
    `).join("");
  }

  /* ================== TAB 6: SYNC & AHREFS ================== */
  function renderAhrefsPanel() {
    const ah = DATA.ahrefs || {};
    const pctUsed = ah.units_limit ? ((ah.units_used / ah.units_limit) * 100).toFixed(2) : "99.99";
    let compLiveHtml = "";
    if (ah.competitor_metrics && ah.competitor_metrics.length) {
      compLiveHtml = `<div style="margin-top:8px;font-weight:700;color:var(--green)">✅ Dữ liệu Live Ahrefs vừa kéo:</div>` +
        ah.competitor_metrics.map(c =>
          `<div class="mono">• ${esc(c.name)} (${esc(c.domain)}): DR ${c.domain_rating} · Live RD ${fmtInt(c.live_refdomains)} · Links ${fmtInt(c.live_backlinks)}</div>`
        ).join("");
    }
    document.getElementById("ahrefs-detail-box").innerHTML = `
      <div style="margin-bottom:8px;"><strong>Gói:</strong> ${esc(ah.subscription || "Standard, billed yearly")} · <strong>Reset:</strong> ${esc(ah.reset_date || "2026-12-17")}</div>
      <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px;">
        <span>Đã dùng: <strong>${fmtInt(ah.units_used)}</strong> / ${fmtInt(ah.units_limit)} units (${pctUsed}%)</span>
        <span style="color:${(ah.units_remaining || 0) >= 500 ? "var(--green)" : "var(--amber)"};font-weight:700">Còn lại: ${fmtInt(ah.units_remaining)} units</span>
      </div>
      <div class="bar-track"><div class="bar-fill" style="width:${Math.min(100, Number(pctUsed))}%;background:${(ah.units_remaining || 0) >= 500 ? "#10b981" : "#f59e0b"}"></div></div>
      <div style="font-size:12.2px;color:var(--muted);margin-top:8px;">${esc(ah.note)}</div>
      ${compLiveHtml}
    `;
  }

  /* ================== MASTER RENDER ================== */
  function renderAll() {
    if (!DATA) return;
    renderHeader();
    renderKPIs();
    renderRDTrendChart();
    renderCompOverviewChart();
    renderRadar();
    renderVelocityChart();
    renderTiers();
    renderMonthlyRDTable();
    renderVendorQA();
    renderAnchorChart();
    renderAnchorTables();
    renderSimulator();
    renderAttrBars();
    renderTargetsChart();
    renderConcTable();
    renderCompetitors();
    renderAhrefsPanel();
  }

  /* ================== GLOBAL ACTIONS ================== */
  window.setViewMode = mode => {
    viewMode = mode;
    document.body.classList.toggle("client-mode", mode === "client");
    document.getElementById("mode-internal").classList.toggle("active", mode === "internal");
    document.getElementById("mode-client").classList.toggle("active", mode === "client");
    renderRadar();
    renderAnchorTables();
    renderAttrBars();
    showToast(mode === "client" ? "👤 Đã chuyển sang Client View (ẩn mục nội bộ vendor)" : "🔒 Đã chuyển sang Internal Team Mode");
  };

  window.setSimMode = mode => {
    simMode = mode;
    document.getElementById("sim-before").classList.toggle("active", mode === "before");
    document.getElementById("sim-after").classList.toggle("active", mode === "after");
    renderSimulator();
  };

  async function tryBrowserGVizSync() {
    const sid = DATA.meta.spreadsheet_id;
    const url = `https://docs.google.com/spreadsheets/d/${sid}/gviz/tq?tqx=out:json&sheet=${encodeURIComponent("01 · Dashboard Tổng quan")}`;
    const resp = await fetch(url);
    if (!resp.ok) throw new Error("Sheet ở chế độ riêng tư — chạy serve.py local để sync bằng gsheets.");
    const txt = await resp.text();
    const jsonStr = txt.substring(txt.indexOf("{"), txt.lastIndexOf("}") + 1);
    const parsed = JSON.parse(jsonStr);
    const rows = (parsed.table && parsed.table.rows) || [];
    if (rows.length >= 5) {
      const c = rows[4].c || [];
      if (c[0] && c[0].v != null) DATA.kpis.dr = Number(c[0].v);
      if (c[2] && c[2].v != null) DATA.kpis.total_rd = Number(c[2].v);
      if (c[4] && c[4].v != null) DATA.kpis.clean_rd = Number(c[4].v);
      if (c[6] && c[6].v != null) DATA.kpis.df_rd_pct = Number(c[6].v);
      if (c[8] && c[8].v != null) DATA.kpis.median_dr = Number(c[8].v);
      if (c[10] && c[10].v != null) DATA.kpis.health_score = Number(c[10].v);
      DATA.meta.synced_at = new Date().toLocaleString("vi-VN") + " (Browser Live)";
      renderAll();
      return true;
    }
    throw new Error("Không đọc được bảng KPI.");
  }

  window.triggerSheetSync = async () => {
    const btn = document.getElementById("btn-sync-sheet");
    btn.disabled = true;
    showToast("🔄 Đang đồng bộ dữ liệu trực tiếp từ Google Sheet...");
    try {
      const resp = await fetch("/api/sync-sheet", { method: "POST" });
      if (resp.ok) {
        const res = await resp.json();
        if (res.ok && res.data) {
          DATA = res.data;
          renderAll();
          showToast("✅ Đồng bộ thành công toàn bộ 5 tab từ Google Sheet!");
          return;
        }
      }
      throw new Error("no-local-server");
    } catch {
      try {
        await tryBrowserGVizSync();
        showToast("✅ Đã cập nhật KPI trực tiếp từ Google Sheet (GViz)!");
      } catch (e) {
        showToast("ℹ️ Đang xem bản tĩnh/Sheet riêng tư. Chạy `python3 serve.py` để bật Sync 1-click toàn bộ 5 tab!", 5000);
      }
    } finally {
      btn.disabled = false;
    }
  };

  window.triggerAhrefsSync = async () => {
    const btn = document.getElementById("btn-sync-ahrefs");
    btn.disabled = true;
    showToast("⚡ Đang kiểm tra hạn mức & kéo Ahrefs API v3 cho 4 sàn...");
    try {
      const resp = await fetch("/api/sync-ahrefs", { method: "POST" });
      if (!resp.ok) throw new Error("no-local-server");
      const res = await resp.json();
      if (res.ok && res.data) {
        DATA = res.data;
        renderAll();
        showToast("⚡ " + (DATA.ahrefs.note || "Đã kiểm tra Ahrefs API!"), 5000);
      } else {
        showToast("⚠️ Lỗi Ahrefs API: " + (res.error || "Unknown"), 5000);
      }
    } catch {
      showToast("ℹ️ Nút Pull Ahrefs cần chạy qua local server (`python3 serve.py`) để bảo mật API Key không lộ lên trình duyệt!", 5500);
    } finally {
      btn.disabled = false;
    }
  };

  window.downloadJSON = () => {
    const blob = new Blob([JSON.stringify(DATA, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "careerviet-backlink-health-snapshot.json";
    a.click();
  };

  /* ================== EVENT WIRING ================== */
  document.querySelectorAll("#main-tabs .nav-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#main-tabs .nav-tab").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("panel-" + btn.dataset.tab).classList.add("active");
    });
  });

  document.querySelectorAll("#radar-filters .chip").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#radar-filters .chip").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      radarFilter = btn.dataset.rf;
      renderRadar();
    });
  });

  document.querySelectorAll("#vendor-filters .chip").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#vendor-filters .chip").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      vendorFilter = btn.dataset.vf;
      renderVendorQA();
    });
  });

  const vs = document.getElementById("vendor-search");
  if (vs) vs.addEventListener("input", e => { vendorQuery = e.target.value; renderVendorQA(); });

  renderAll();
})();
