"use strict";
const by = (id) => document.getElementById(id);
const terminal = new Set(["COMPLETED", "FAILED", "CANCELLED", "BLOCKED"]);
let catalog = [], run = null, socket = null, timer = null, playback = false, last = 0, log = [], generation = 0;
let renderFrame = null;
async function request(path, init) {
  const res = await fetch(path, init);
  if (!res.ok) {
    const payload = await res.json().catch(() => ({}));
    throw Error(payload.error?.code ?? ("HTTP " + res.status));
  }
  return res;
}
function message(err = "") {
  by("error").hidden = !err;
  by("error").textContent = err;
}
function options(element, values) {
  element.replaceChildren(...values.map(([value, label]) => new Option(label, value)));
}
function updateScenario() {
  const group = catalog.filter((x) => x.network_id === by("network").value);
  options(by("scenario"), group.map((x) => [x.scenario_id, x.scenario_id + (x.available ? "" : " (không khả dụng)")]));
  settings();
}
function settings() {
  const spec = catalog.find((x) => x.scenario_id === by("scenario").value);
  if (!spec) return;
  options(by("load"), spec.loads.map((x) => [x, x]));
  options(by("forecast"), spec.forecasts.map((x) => [x, x === "off" ? "Tắt" : x.toUpperCase()]));
  by("start").disabled = !spec.available;
  by("scope").textContent = spec.reason ?? (spec.data_class === "SYNTHETIC" ? "Mạng tổng hợp" : "Văn Thánh V2 · mô phỏng sơ bộ");
}
function add(items) {
  for (const e of items) {
    const prefix = e.sim_time_s == null ? "" : "t=" + e.sim_time_s + " s ";
    log.push("#" + e.sequence + " " + prefix + e.kind + " " + JSON.stringify(e.payload));
    if (e.kind === "kpi_summary") {
      const p = e.payload;
      by("kpis").replaceChildren(...[
        ["Hoàn tất", p.completed], ["Lập lịch", p.scheduled],
        ["Trễ người (người-giây)", p.person_delay_person_s], ["Trễ xe (giây)", p.vehicle_delay_s]
      ].filter((x) => x[1] != null).map(([name, value]) => {
        const item = document.createElement("span");
        item.textContent = name + " " + Number(value).toLocaleString("vi-VN", {maximumFractionDigits: 1});
        return item;
      }));
    }
  }
  log = log.slice(-40);
  if (renderFrame === null) {
    renderFrame = requestAnimationFrame(() => {
      renderFrame = null;
      by("events").textContent = log.join("\n") || "Chưa có dữ liệu.";
    });
  }
}
function showId(id) {
  by("run-id").textContent = "Run ID " + id;
  by("run-id").hidden = false;
}
function reset() {
  generation += 1;
  if (socket) socket.close();
  if (timer) clearTimeout(timer);
  socket = timer = null;
  log = [];
  last = 0;
  add([]);
  by("kpis").replaceChildren();
  return generation;
}
async function status() {
  if (!run || playback) return;
  const r = await (await request("/v1/runs/" + run)).json();
  by("state").textContent = r.scenario_id + " · " + r.state + (r.sim_time_s === null ? "" : " · " + r.sim_time_s + " s")
    + (r.reason ? " · " + r.reason : "");
  by("cancel").disabled = terminal.has(r.state);
  by("replay").disabled = by("export").disabled = !terminal.has(r.state);
}
async function poll(epoch) {
  if (playback || epoch !== generation) return;
  try {
    const data = await (await request("/v1/runs/" + run + "/events?after=" + last)).json();
    if (epoch !== generation) return;
    add(data.events);
    last = data.next_after;
    if (data.gap) throw Error("Khoảng trống trong luồng sự kiện");
    await status();
    if (!data.terminal || data.events.length === 50) timer = setTimeout(() => poll(epoch), 650);
  } catch (err) { message(err.message); }
}
function connect(epoch) {
  by("channel").textContent = "Đang kết nối WebSocket";
  const ws = new WebSocket((location.protocol === "https:" ? "wss:" : "ws:") + "//" + location.host + "/v1/runs/" + run + "/events?after=" + last);
  socket = ws;
  ws.onmessage = (incoming) => {
    if (epoch !== generation) return;
    const msg = JSON.parse(incoming.data);
    by("channel").textContent = "LIVE SIMULATION · WebSocket";
    if (msg.type === "event" && msg.event.sequence > last) {
      last = msg.event.sequence;
      add([msg.event]);
      if (msg.event.kind === "simulation_status" && msg.event.payload.status === "RUNNING") {
        const seconds = msg.event.sim_time_s;
        if (seconds !== null) by("state").textContent = msg.event.scenario_id + " · RUNNING · " + seconds + " s";
      }
    } else if (msg.type === "terminal" || msg.type === "heartbeat") {
      status().catch((err) => message(err.message));
    } else if (msg.type === "gap") {
      message("Khoảng trống trong luồng sự kiện.");
    }
  };
  ws.onclose = () => {
    if (epoch === generation && !playback) {
      by("channel").textContent = "HTTP polling · dự phòng";
      poll(epoch);
    }
  };
}
by("network").addEventListener("change", updateScenario);
by("scenario").addEventListener("change", settings);
by("launch").addEventListener("submit", async (e) => {
  e.preventDefault();
  message();
  const data = {scenario_id: by("scenario").value, network_id: by("network").value,
    seed: Number(by("seed").value), load: by("load").value, forecast: by("forecast").value,
    streaming: by("streaming").checked};
  by("start").disabled = true;
  try {
    const res = await request("/v1/runs", {method: "POST",
      headers: {"Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID()}, body: JSON.stringify(data)});
    const result = await res.json();
    const epoch = reset();
    playback = false;
    run = result.run_id;
    showId(run);
    await status();
    connect(epoch);
  } catch (err) { message(err.message); }
  finally { settings(); }
});
by("cancel").addEventListener("click", async () => {
  try { await request("/v1/runs/" + run + "/cancel", {method: "POST"}); await status(); }
  catch (err) { message(err.message); }
});
async function showReplay() {
  message();
  playback = true;
  reset();
  showId(run);
  try {
    const replay = await (await request("/v1/runs/" + run + "/replay?limit=40")).json();
    let cursor = 0;
    for (let page = 0; page < 8; page++) {
      const kpi = await (await request("/v1/runs/" + run + "/replay?kind=kpi_summary&limit=10&after=" + cursor)).json();
      add(kpi.events);
      if (kpi.events.length || kpi.next_after === cursor) break;
      cursor = kpi.next_after;
    }
    add(replay.events);
    by("channel").textContent = "RECORDED REPLAY";
    by("state").textContent = replay.source_run_id + " · " + replay.state + " · đã kiểm tra checksum";
    by("cancel").disabled = true;
    by("export").disabled = false;
  } catch (err) { message(err.message); }
}
by("replay").addEventListener("click", showReplay);
by("archive").addEventListener("change", () => {
  if (by("archive").value) { run = by("archive").value; showReplay(); }
});
by("export").addEventListener("click", async () => {
  try {
    const res = await request("/v1/runs/" + run + "/export");
    const url = URL.createObjectURL(await res.blob());
    const a = document.createElement("a");
    a.href = url; a.download = run + "-evidence.zip"; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (err) { message(err.message); }
});
async function init() {
  const health = await fetch("/health/ready");
  const readiness = await health.json();
  by("health").textContent = readiness.status === "READY" ? "Sẵn sàng · 127.0.0.1" : "Chưa sẵn sàng · kiểm tra Swagger /health/ready";
  catalog = (await (await request("/v1/catalog")).json()).scenarios;
  const labels = {"van-thanh-v2": "Văn Thánh V2", "dpla-lab-v1": "DPLA Lab"};
  options(by("network"), [...new Set(catalog.map((x) => x.network_id))].map((x) => [x, labels[x]]));
  updateScenario();
  const caps = await (await request("/v1/capabilities")).json();
  options(by("archive"), [["", "Bản ghi lịch sử"], ...caps.historical_replay_ids.map((id) => [id, id])]);
}
init().catch((err) => message(err.message));
