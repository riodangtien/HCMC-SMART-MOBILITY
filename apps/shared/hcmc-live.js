"use strict";
/* Thin client for the HCMC Smart Mobility backend (this machine, or the campus network).
   The UI is served by the backend at /ui/, so every call is same-origin.
   Opened as a local file, or with the backend stopped, online() is false and screens keep DEMO data. */
window.HCMCLive = (() => {
  const TERMINAL = new Set(["COMPLETED", "FAILED", "CANCELLED", "BLOCKED"]);
  let probe = null;

  class ApiError extends Error {
    constructor(code, status) { super(code); this.code = code; this.status = status; }
  }

  async function request(path, init = {}) {
    const res = await fetch(path, {credentials: "same-origin", ...init});
    const body = (res.headers.get("content-type") || "").includes("json") ? await res.json().catch(() => null) : null;
    if (!res.ok) throw new ApiError(body?.error?.code ?? "HTTP_" + res.status, res.status);
    return body;
  }
  const get = path => request(path);
  const post = (path, data, headers = {}) => request(path, {
    method: "POST", headers: {"Content-Type": "application/json", ...headers}, body: JSON.stringify(data ?? {})
  });

  function online() {
    if (!probe) {
      probe = location.protocol.startsWith("http")
        ? fetch("/health/live", {cache: "no-store"}).then(r => r.ok).catch(() => false)
        : Promise.resolve(false);
    }
    return probe;
  }

  async function ready() {
    const res = await fetch("/health/ready", {cache: "no-store"});
    return res.json();
  }

  /** Page through recorded events of one kind (bounded). */
  async function replayAll(runId, kind, maxPages = 12, limit = 100) {
    let after = 0, out = [];
    for (let i = 0; i < maxPages; i++) {
      const q = "/v1/runs/" + encodeURIComponent(runId) + "/replay?limit=" + limit + "&after=" + after + (kind ? "&kind=" + kind : "");
      const page = await get(q);
      out = out.concat(page.events || []);
      // A kind filter scans a bounded window per call, so an empty page does not mean the end:
      // stop only when the cursor no longer moves.
      if (page.next_after == null || page.next_after <= after) break;
      after = page.next_after;
    }
    return out;
  }

  /** Live events over WebSocket with HTTP polling fallback. Returns a stop() function. */
  function stream(runId, {onEvent, onState, after = 0} = {}) {
    let stopped = false, socket = null, timer = null, last = after;
    const push = e => { if (e.sequence > last) { last = e.sequence; onEvent?.(e); } };
    async function poll() {
      if (stopped) return;
      try {
        const page = await get("/v1/runs/" + runId + "/events?after=" + last + "&limit=50");
        (page.events || []).forEach(push);
        onState?.({state: page.state, channel: "HTTP polling", terminal: page.terminal});
        if (!page.terminal || page.events.length === 50) timer = setTimeout(poll, 700);
      } catch (err) { onState?.({error: err.code || err.message}); }
    }
    try {
      socket = new WebSocket((location.protocol === "https:" ? "wss:" : "ws:") + "//" + location.host + "/v1/runs/" + runId + "/events?after=" + last);
      socket.onmessage = m => {
        const msg = JSON.parse(m.data);
        if (msg.type === "event") push(msg.event);
        else if (msg.type === "heartbeat") onState?.({state: msg.state, channel: "WebSocket"});
        else if (msg.type === "terminal") onState?.({state: msg.state, reason: msg.reason, channel: "WebSocket", terminal: true});
        else if (msg.type === "gap") onState?.({error: "EVENT_GAP"});
      };
      socket.onclose = ev => { if (!stopped && ev.code !== 1000) poll(); };
    } catch { poll(); }
    return () => { stopped = true; socket?.close(); clearTimeout(timer); };
  }

  async function startRun(spec) {
    const key = (crypto.randomUUID?.() || String(Date.now()) + Math.random()).replace(/[^A-Za-z0-9_.:-]/g, "");
    return post("/v1/runs", spec, {"Idempotency-Key": key.slice(0, 96)});
  }

  /** Project SUMO local-metre LineStrings into an SVG box, keeping aspect ratio (y flipped). */
  function project(geo, width = 640, height = 400, pad = 16) {
    const pts = geo.features.flatMap(f => f.geometry.type === "LineString" ? f.geometry.coordinates : [f.geometry.coordinates]);
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    const k = Math.min((width - 2 * pad) / (x1 - x0 || 1), (height - 2 * pad) / (y1 - y0 || 1));
    const ox = (width - (x1 - x0) * k) / 2, oy = (height - (y1 - y0) * k) / 2;
    const to = ([x, y]) => [ox + (x - x0) * k, height - (oy + (y - y0) * k)];
    return {to, scale: k};
  }

  return {
    TERMINAL, ApiError, get, post, online, ready, replayAll, stream, startRun, project,
    catalog: () => get("/v1/catalog"),
    capabilities: () => get("/v1/capabilities"),
    networks: () => get("/v1/networks"),
    map: (network, layer = "edges") => get("/v1/networks/" + network + "/map?layer=" + layer),
    runs: (limit = 30) => get("/v1/runs?limit=" + limit),
    run: id => get("/v1/runs/" + id),
    cancel: id => post("/v1/runs/" + id + "/cancel"),
    manifest: id => get("/v1/runs/" + id + "/artifacts/manifest"),
    dashboard: (screen, runId) => get("/v1/dashboard/" + screen + "?run_id=" + encodeURIComponent(runId)),
    citizen: screen => get("/v1/citizen/" + screen),
    models: () => get("/v1/models"),
    twin: (mode, runId, other) => get("/v1/twin/" + mode + "?run_id=" + encodeURIComponent(runId) + (other ? "&other_run_id=" + encodeURIComponent(other) : "")),
    dpla: runId => get("/v1/research/dpla/states?run_id=" + encodeURIComponent(runId)),
    dplaEvents: runId => get("/v1/research/dpla/events?run_id=" + encodeURIComponent(runId) + "&limit=20"),
    cms: runId => get("/v1/research/cms?run_id=" + encodeURIComponent(runId)),
    session: () => get("/v1/mock/session"),
    login: (ttl = 900) => post("/v1/mock/sessions", {ttl_s: ttl}),
    consent: (scopes, ttl = 300) => post("/v1/mock/consents", {scopes, ttl_s: ttl}),
    revoke: () => post("/v1/mock/consents/revoke"),
    logout: () => post("/v1/mock/session/logout"),
    routing: body => post("/v1/routing", body),
    departures: body => post("/v1/departures", body),
    tripSnapshot: (source = "auto") => get("/v1/trip-sim/snapshot?source=" + encodeURIComponent(source)),
    tripSim: body => post("/v1/trip-sim", body),
    citySnapshot: () => get("/v1/city/snapshot"),
    cityTrip: body => post("/v1/city/trip", body),
    cityMap: (w, s, e, n) => get("/v1/city/map?west=" + w + "&south=" + s + "&east=" + e + "&north=" + n),
    cityPlaces: q => get("/v1/city/places?q=" + encodeURIComponent(q)),
    incidents: (status, limit = 30) => get("/v1/mock/incidents?limit=" + limit + (status ? "&status=" + status : "")),
    report: body => post("/v1/mock/incidents", body),
    setIncident: (id, status) => post("/v1/mock/incidents/" + encodeURIComponent(id) + "/status", {status}),
    me: () => get("/v1/accounts/me"),
    register: (username, password) => post("/v1/accounts", {username, password}),
    signIn: (username, password) => post("/v1/accounts/login", {username, password}),
    trip: () => get("/v1/accounts/me/trip"),
    saveTrip: t => request("/v1/accounts/me/trip", {method: "PUT", headers: {"Content-Type": "application/json"}, body: JSON.stringify(t)})
  };
})();
