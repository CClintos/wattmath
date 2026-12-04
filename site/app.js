let stations = [];
let region = (() => {
  try {
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
    return tz.startsWith("Australia/") ? "AU" : "US";
  } catch {
    return "AU";
  }
})();

const PRESETS = [
  { name: "12V Camp Fridge (45L)", watts: 45, duty: 40 },
  { name: "Starlink Standard", watts: 55, duty: 100 },
  { name: "Starlink Mini", watts: 25, duty: 100 },
  { name: "Laptop + Monitor", watts: 65, duty: 100 },
  { name: "CPAP (No Humidifier)", watts: 18, duty: 100 },
  { name: "LED Camp Lights", watts: 12, duty: 100 },
  { name: "Home Wi-Fi Router", watts: 15, duty: 100 },
  { name: "Full-Size Home Fridge", watts: 150, duty: 35 }
];

let loads = [
  { name: "12V Camp Fridge (45L)", watts: 45, duty: 40 },
  { name: "Starlink Standard", watts: 55, duty: 100 }
];

function money(val) {
  return (region === "AU" ? "A$" : "US$") + Math.round(val).toLocaleString();
}
function affLink(s) {
  return region === "AU" ? s.affiliate_au : s.affiliate_us;
}
function stationPrice(s) {
  return region === "AU" ? s.est_price_aud : s.est_price_usd;
}

async function init() {
  const basePath = document.body.dataset.basePath || "";
  const res = await fetch(basePath + "data/stations.json");
  const json = await res.json();
  stations = json.stations;

  setupTabs();
  setupRegionSwitch();
  setupPresets();
  bindControls();
  renderAll();

  const defaultTab = document.body.dataset.defaultTab;
  if (defaultTab) {
    const targetBtn = document.querySelector(`.tab[data-tab="${defaultTab}"]`);
    if (targetBtn) targetBtn.click();
  }
}

function setupTabs() {
  document.querySelectorAll(".tab").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach(b => { b.classList.remove("active"); b.setAttribute("aria-selected", "false"); });
      document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
    });
  });
}

function setupRegionSwitch() {
  document.querySelectorAll(".region-btn").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.region === region);
    btn.addEventListener("click", () => {
      document.querySelectorAll(".region-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      region = btn.dataset.region;
      document.querySelectorAll(".curr-label").forEach(el => el.textContent = region === "AU" ? "AUD" : "USD");
      renderAll();
    });
  });
  document.querySelectorAll(".curr-label").forEach(el => el.textContent = region === "AU" ? "AUD" : "USD");
}

function setupPresets() {
  const wrap = document.getElementById("appliance-presets");
  PRESETS.forEach(p => {
    const b = document.createElement("button");
    b.className = "preset-btn";
    b.textContent = `+ ${p.name}`;
    b.addEventListener("click", () => {
      loads.push({ ...p });
      renderLoadList();
      renderRuntime();
    });
    wrap.appendChild(b);
  });
}

function bindControls() {
  ["output-mode", "idle-draw"].forEach(id => document.getElementById(id).addEventListener("input", renderRuntime));
  ["solar-watts", "solar-eff", "sun-hours"].forEach(id => document.getElementById(id).addEventListener("input", renderSolar));
  ["sl-model", "sl-hours", "fridge-w", "sl-days"].forEach(id => document.getElementById(id).addEventListener("input", renderStarlink));
  ["cpap-mode", "cpap-hours", "cpap-nights"].forEach(id => document.getElementById(id).addEventListener("input", renderCpap));
}

function renderAll() {
  renderLoadList();
  renderRuntime();
  renderSolar();
  renderStarlink();
  renderCpap();
  renderTable();
}

function renderLoadList() {
  const list = document.getElementById("load-list");
  list.innerHTML = "";
  loads.forEach((item, idx) => {
    const row = document.createElement("div");
    row.className = "load-item";
    row.innerHTML = `
      <input type="text" value="${item.name}" aria-label="Appliance name" />
      <input type="number" value="${item.watts}" min="1" max="3000" title="Watts" aria-label="Watts" />
      <input type="number" value="${item.duty}" min="5" max="100" title="Duty cycle %" aria-label="Duty cycle percent" />
      <button class="remove-btn" title="Remove">×</button>
    `;
    const inputs = row.querySelectorAll("input");
    inputs[0].addEventListener("input", e => { loads[idx].name = e.target.value; });
    inputs[1].addEventListener("input", e => { loads[idx].watts = Number(e.target.value) || 0; renderRuntime(); });
    inputs[2].addEventListener("input", e => { loads[idx].duty = Math.min(100, Math.max(1, Number(e.target.value) || 100)); renderRuntime(); });
    row.querySelector(".remove-btn").addEventListener("click", () => {
      loads.splice(idx, 1);
      renderLoadList();
      renderRuntime();
    });
    list.appendChild(row);
  });
}

function renderRuntime() {
  const eff = Number(document.getElementById("output-mode").value);
  const idle = Number(document.getElementById("idle-draw").value) || 0;
  const effLoad = loads.reduce((sum, l) => sum + (l.watts * (l.duty / 100)), 0);
  const totalDraw = effLoad + (effLoad > 0 ? idle : 0);

  document.getElementById("total-watts").textContent = `${Math.round(totalDraw)} W`;
  document.getElementById("daily-wh").textContent = `${Math.round(totalDraw * 24).toLocaleString()} Wh`;

  const out = document.getElementById("runtime-results");
  if (totalDraw <= 0) {
    out.innerHTML = `<p class="muted">Add at least one appliance above to calculate runtime.</p>`;
    return;
  }

  const rows = stations.map(s => {
    const usable = s.capacity_wh * eff;
    const hrs = usable / totalDraw;
    return { s, hrs, overload: effLoad > s.ac_output_w };
  });
  const maxHrs = Math.max(...rows.map(r => r.hrs), 1);

  out.innerHTML = rows.map(r => `
    <div class="bar-row">
      <div class="bar-head">
        <span class="bar-title">${r.s.brand} ${r.s.model} (${r.s.capacity_wh.toLocaleString()} Wh)</span>
        <span class="bar-val">${r.overload ? "Overload" : r.hrs.toFixed(1) + " hrs"}</span>
      </div>
      <div class="bar-track"><div class="bar-fill ${r.overload ? "fail" : ""}" style="width:${r.overload ? 100 : (r.hrs / maxHrs * 100).toFixed(1)}%"></div></div>
      <div class="bar-meta">
        <span>${r.overload ? `Exceeds ${r.s.ac_output_w}W AC limit` : `${(r.hrs / 24).toFixed(2)} days • ${r.s.weight_kg} kg`}</span>
        <a class="cta-link" href="${affLink(r.s)}" target="_blank" rel="nofollow sponsored">Check Price (${money(stationPrice(r.s))})</a>
      </div>
    </div>
  `).join("");
}

function renderSolar() {
  const panelW = Number(document.getElementById("solar-watts").value);
  const eff = Number(document.getElementById("solar-eff").value) / 100;
  const sunHrs = Number(document.getElementById("sun-hours").value);

  document.getElementById("solar-watts-val").textContent = `${panelW} W`;
  document.getElementById("solar-eff-val").textContent = `${Math.round(eff * 100)}%`;
  document.getElementById("sun-hours-val").textContent = `${sunHrs.toFixed(1)} hrs`;

  const realW = panelW * eff;
  document.getElementById("real-solar-w").textContent = `${Math.round(realW)} W`;
  document.getElementById("daily-solar-wh").textContent = `${Math.round(realW * sunHrs).toLocaleString()} Wh`;

  const rows = stations.map(s => {
    const acceptedW = Math.min(realW, s.max_solar_w);
    const clipped = panelW > s.max_solar_w;
    const hrs = (s.capacity_wh / acceptedW) * 1.1; // ~10% charge efficiency overhead
    const days = hrs / sunHrs;
    return { s, acceptedW, clipped, hrs, days };
  });
  const maxHrs = Math.max(...rows.map(r => r.hrs), 1);

  document.getElementById("solar-results").innerHTML = rows.map(r => `
    <div class="bar-row">
      <div class="bar-head">
        <span class="bar-title">${r.s.brand} ${r.s.model} (Max ${r.s.max_solar_w}W Solar)</span>
        <span class="bar-val">${r.hrs.toFixed(1)} sun hrs (${r.days.toFixed(1)} days)</span>
      </div>
      <div class="bar-track"><div class="bar-fill ${r.clipped ? "fail" : "pass"}" style="width:${(r.hrs / maxHrs * 100).toFixed(1)}%"></div></div>
      <div class="bar-meta">
        <span>${r.clipped ? `<span class="badge warn">Clipped at ${r.s.max_solar_w}W cap</span>` : `<span class="badge ok">No clipping (${Math.round(r.acceptedW)}W in)</span>`}</span>
        <a class="cta-link" href="${affLink(r.s)}" target="_blank" rel="nofollow sponsored">Check Price</a>
      </div>
    </div>
  `).join("");
}

function renderStarlink() {
  const slW = Number(document.getElementById("sl-model").value);
  const slHrs = Number(document.getElementById("sl-hours").value);
  const fridgeW = Number(document.getElementById("fridge-w").value);
  const days = Number(document.getElementById("sl-days").value);

  document.getElementById("sl-hours-val").textContent = `${slHrs} hrs`;
  document.getElementById("fridge-w-val").textContent = `${fridgeW} W`;
  document.getElementById("sl-days-val").textContent = `${days} days`;

  const dailyWh = (slW * slHrs) + (fridgeW * 24);
  const totalWh = dailyWh * days;
  const minStationWh = totalWh / 0.85;

  document.getElementById("sl-needed-wh").textContent = `${Math.round(totalWh).toLocaleString()} Wh`;
  document.getElementById("sl-min-wh").textContent = `${Math.round(minStationWh).toLocaleString()} Wh`;

  document.getElementById("starlink-results").innerHTML = stations.map(s => {
    const usable = s.capacity_wh * 0.85;
    const pct = Math.min(100, (usable / totalWh) * 100);
    const pass = usable >= totalWh;
    const actualDays = usable / dailyWh;
    return `
      <div class="bar-row">
        <div class="bar-head">
          <span class="bar-title">${s.brand} ${s.model} (${s.capacity_wh.toLocaleString()} Wh)</span>
          <span class="bar-val">${actualDays.toFixed(1)} days</span>
        </div>
        <div class="bar-track"><div class="bar-fill ${pass ? "pass" : "fail"}" style="width:${pct.toFixed(1)}%"></div></div>
        <div class="bar-meta">
          <span>${pass ? `<span class="badge ok">Covers full ${days}-day trip</span>` : `<span class="badge warn">Needs solar top-up (${Math.round(totalWh - usable)} Wh short)</span>`}</span>
          <a class="cta-link" href="${affLink(s)}" target="_blank" rel="nofollow sponsored">Check Price</a>
        </div>
      </div>
    `;
  }).join("");
}

function renderCpap() {
  const cpapW = Number(document.getElementById("cpap-mode").value);
  const hrs = Number(document.getElementById("cpap-hours").value);
  const nights = Number(document.getElementById("cpap-nights").value);

  document.getElementById("cpap-hours-val").textContent = `${hrs} hrs`;
  document.getElementById("cpap-nights-val").textContent = `${nights} nights`;

  const perNight = cpapW * hrs;
  const totalNeeded = perNight * nights * 1.15;

  document.getElementById("cpap-night-wh").textContent = `${Math.round(perNight)} Wh`;
  document.getElementById("cpap-total-wh").textContent = `${Math.round(totalNeeded).toLocaleString()} Wh`;

  const rows = stations.map(s => {
    const usable = s.capacity_wh * 0.88;
    const n = usable / perNight;
    return { s, n, pass: n >= nights };
  });
  const maxN = Math.max(...rows.map(r => r.n), nights);

  document.getElementById("cpap-results").innerHTML = rows.map(r => `
    <div class="bar-row">
      <div class="bar-head">
        <span class="bar-title">${r.s.brand} ${r.s.model} (${r.s.weight_kg} kg)</span>
        <span class="bar-val">${r.n.toFixed(1)} nights</span>
      </div>
      <div class="bar-track"><div class="bar-fill ${r.pass ? "pass" : "fail"}" style="width:${Math.min(100, r.n / maxN * 100).toFixed(1)}%"></div></div>
      <div class="bar-meta">
        <span>${r.pass ? `<span class="badge ok">Meets ${nights}-night target</span>` : `<span class="badge warn">Short of ${nights}-night target</span>`}</span>
        <a class="cta-link" href="${affLink(r.s)}" target="_blank" rel="nofollow sponsored">Check Price</a>
      </div>
    </div>
  `).join("");
}

function renderTable() {
  const tbody = document.querySelector("#spec-table tbody");
  tbody.innerHTML = "";
  stations.forEach((s, i) => {
    const price = stationPrice(s);
    const cpw = (price / s.capacity_wh).toFixed(2);
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${s.brand} ${s.model}</strong><br><small class="muted">${s.tier}</small></td>
      <td>${s.capacity_wh.toLocaleString()} Wh</td>
      <td>${s.ac_output_w.toLocaleString()} W</td>
      <td>${s.max_solar_w.toLocaleString()} W</td>
      <td>${s.cycles.toLocaleString()}+</td>
      <td>${s.weight_kg} kg</td>
      <td><input class="price-input" type="number" value="${price}" min="50" step="10" data-idx="${i}" /></td>
      <td class="cpw-cell"><strong>${region === "AU" ? "A$" : "US$"}${cpw}</strong> / Wh</td>
      <td><a class="cta-link" href="${affLink(s)}" target="_blank" rel="nofollow sponsored">Check Live Price</a></td>
    `;
    tr.querySelector(".price-input").addEventListener("input", e => {
      const v = Number(e.target.value) || 0;
      if (region === "AU") stations[i].est_price_aud = v;
      else stations[i].est_price_usd = v;
      tr.querySelector(".cpw-cell").innerHTML = `<strong>${region === "AU" ? "A$" : "US$"}${(v / s.capacity_wh).toFixed(2)}</strong> / Wh`;
      renderRuntime();
    });
    tbody.appendChild(tr);
  });
}

init();
