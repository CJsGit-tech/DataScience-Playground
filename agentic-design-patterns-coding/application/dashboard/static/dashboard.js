"use strict";
const element = (id) => document.getElementById(id);
const status = element("status");
const error = element("error");
const refresh = element("refresh");
let snapshot = null;
let fetchedAt = 0;
let unavailable = false;
let pending = false;
let timer;
let heartbeat;
const formatter = new Intl.DateTimeFormat(undefined, {hour:"2-digit", minute:"2-digit", second:"2-digit", hour12:false});
element("timezone").textContent = `Times: ${Intl.DateTimeFormat().resolvedOptions().timeZone}`;

// The heartbeat calls setStatus four times a second; only write changed text.
function setText(node, text) {
  if (node.textContent !== text) node.textContent = text;
}
function setStatus(text) {
  const state = text.toLowerCase();
  setText(status, text);
  status.dataset.state = state;
  const health = element("health-status");
  setText(health, text);
  health.dataset.state = state;
  setText(element("freshness-note"), text === "Live" ? "Live · stored readings are arriving for the latest run"
    : text === "Stale" ? "Stale · no recent delivery. Values are last observed, not confirmed current"
    : text === "Unavailable" ? (snapshot ? "Unavailable · connection lost. Last known values are retained"
      : "Unavailable · no factory data has loaded yet")
    : "No data · no stored readings for this station");
  element("stream-banner").dataset.state = state;
  document.body.dataset.stream = state;
  // Every hero readout carries the same caveat while its value is unconfirmed.
  const caveat = text === "Stale" ? "Last observed · unconfirmed"
    : text === "Unavailable" && snapshot ? "Last known · unavailable" : "";
  document.querySelectorAll(".observed-flag").forEach(flag => {
    setText(flag, caveat);
    if (flag.hidden !== !caveat) flag.hidden = !caveat;
  });
  if (snapshot) renderAttention(snapshot, text);
}
function updateStatus() {
  if (unavailable) return setStatus("Unavailable");
  if (!snapshot) return;
  if (!snapshot.last_received) return setStatus("No data");
  // Use database time plus elapsed monotonic time, avoiding client clock skew.
  const age = (Date.parse(snapshot.server_time) - Date.parse(snapshot.last_received)) / 1000
    + (performance.now() - fetchedAt) / 1000;
  // An unparseable timestamp must never be presented as Live delivery.
  setStatus(!Number.isFinite(age) || age >= snapshot.stale_after ? "Stale" : "Live");
}
function fillTime(node, value) {
  node.textContent = formatter.format(new Date(value));
  node.dateTime = value;
  node.title = new Date(value).toLocaleString();
}
// Synthetic thermal test threshold in °C; readings at or above it fail.
const TEST_LIMIT = 45;
// Shows a temperature with a smaller unit; the text content stays "36.5 °C".
function setReading(node, value) {
  const unit = document.createElement("span");
  unit.className = "unit";
  unit.textContent = "°C";
  node.replaceChildren(`${value.toFixed(1)} `, unit);
}
function render(data) {
  element("threshold").textContent = `${data.stale_after} seconds`;
  const temperature = element("temperature");
  if (data.current) {
    const value = Number(data.current.event.value);
    setReading(temperature, value);
    temperature.dataset.state = value >= TEST_LIMIT ? "critical" : "normal";
    const margin = Math.abs(TEST_LIMIT - value).toFixed(1);
    element("limit-margin").textContent = value >= TEST_LIMIT
      ? `At or above the ${TEST_LIMIT} °C test limit by ${margin} °C`
      : `${margin} °C below the ${TEST_LIMIT} °C test limit`;
    element("sequence").textContent = data.current.event.sequence;
    element("scenario").textContent = data.current.event.scenario_id;
  } else {
    temperature.textContent = "—";
    temperature.dataset.state = "normal";
    element("limit-margin").textContent = "No stored reading in this run";
    element("sequence").textContent = "—";
    element("scenario").textContent = "—";
  }
  const received = element("received");
  if (data.last_received) fillTime(received, data.last_received);
  else {
    received.textContent = "—";
    received.removeAttribute("datetime");
    received.removeAttribute("title");
  }
  element("empty").hidden = data.recent.length !== 0;
  const rows = data.recent.map(({event, received_at}) => {
    const row = document.createElement("tr");
    const sequence = document.createElement("th");
    sequence.scope = "row";
    sequence.textContent = event.sequence;
    row.append(sequence);
    const temperature = document.createElement("td");
    temperature.textContent = `${Number(event.value).toFixed(1)} °C`;
    row.append(temperature);
    for (const timestamp of [event.occurred_at, received_at]) {
      const cell = document.createElement("td");
      const time = document.createElement("time");
      fillTime(time, timestamp);
      cell.append(time);
      row.append(cell);
    }
    return row;
  });
  element("readings").replaceChildren(...rows);
  renderChart(data.recent);
  renderTests(data);
  renderOrders(data);
  renderMaterials(data);
  renderOverview(data);
}

const orderLabels = {queued:"Queued", running:"Running", completed:"Completed", cancelled:"Cancelled", returned:"Returned", held:"Held"};
function orderCell(row, text, header = false) {
  const cell = document.createElement(header ? "th" : "td");
  if (header) cell.scope = "row";
  cell.textContent = text;
  row.append(cell);
  return cell;
}
function orderIdentity(row, id) {
  const cell = orderCell(row, "", true);
  const details = document.createElement("details");
  const summary = document.createElement("summary");
  summary.textContent = id.slice(0, 8);
  const full = document.createElement("code");
  full.textContent = id;
  details.append(summary, full);
  cell.append(details);
}
function orderTime(row, timestamp) {
  const cell = orderCell(row, "");
  const time = document.createElement("time");
  fillTime(time, timestamp);
  cell.append(time);
}
let lastOrderData = "";
function renderOrders(data) {
  const serialized = JSON.stringify([data.orders || [], data.order_events || []]);
  if (serialized === lastOrderData) return;
  lastOrderData = serialized;
  const focusedDetails = document.activeElement?.closest(".order-panel details");
  const focusedId = focusedDetails?.querySelector("code").textContent;
  const focusedTable = focusedDetails?.closest("tbody").id;
  const orders = data.orders || [];
  element("order-count").textContent = orders.length;
  element("cancelled-count").textContent = orders.filter(({event}) => event.status === "cancelled").length;
  element("returned-count").textContent = orders.filter(({event}) => event.status === "returned").length;
  element("orders-empty").hidden = orders.length > 0;
  // Preserve expanded identities across polling so users can read/copy them.
  const expanded = new Set([...document.querySelectorAll(".order-panel details[open] code")].map(node => node.textContent));
  element("order-rows").replaceChildren(...orders.map(({event}) => {
    const row = document.createElement("tr");
    orderIdentity(row, event.order_id);
    const state = orderCell(row, orderLabels[event.status] || event.status);
    state.dataset.orderStatus = event.status;
    if (event.scenario_id !== "rack-order-v3") {
      const legacy = document.createElement("small");
      legacy.className = "legacy-order";
      legacy.textContent = "Legacy ungated";
      state.append(legacy);
    }
    for (const value of [event.quantity, event.completed_quantity, event.returned_quantity ?? 0]) orderCell(row, value);
    orderTime(row, event.occurred_at);
    return row;
  }));
  element("order-activity").replaceChildren(...(data.order_events || []).map(({event, received_at}) => {
    const row = document.createElement("tr");
    orderIdentity(row, event.order_id);
    const change = event.previous_status ? `${orderLabels[event.previous_status]} → ${orderLabels[event.status]}` : "Placed → Queued";
    orderCell(row, change).dataset.orderStatus = event.status;
    orderTime(row, event.occurred_at);
    orderTime(row, received_at);
    return row;
  }));
  document.querySelectorAll(".order-panel details").forEach(details => {
    details.open = expanded.has(details.querySelector("code").textContent);
    if (focusedId === details.querySelector("code").textContent && focusedTable === details.closest("tbody").id) {
      details.querySelector("summary").focus({preventScroll:true});
    }
  });
}

let lastMaterials = "";
function renderMaterials(data) {
  const materials = data.materials || [];
  const serialized = JSON.stringify(materials);
  if (serialized === lastMaterials) return;
  lastMaterials = serialized;
  element("materials-empty").hidden = materials.length !== 0;
  const expanded = new Set([...document.querySelectorAll(".material-panel details[open]")].map(node => node.dataset.eventId));
  const focused = document.activeElement?.closest(".material-panel details")?.dataset.eventId;
  element("material-activity").replaceChildren(...materials.map(({event}) => {
    const row = document.createElement("tr");
    orderIdentity(row, event.order_id);
    const details = row.querySelector("details");
    details.dataset.eventId = event.event_id;
    details.open = expanded.has(event.event_id);
    const lot = document.createElement("code");
    lot.textContent = `Lot: ${event.lot_id}`;
    details.append(lot);
    for (const value of [event.movement, event.quantity, event.from_location, event.to_location]) orderCell(row, value);
    orderTime(row, event.occurred_at);
    return row;
  }));
  if (focused) [...document.querySelectorAll(".material-panel details")]
    .find(node => node.dataset.eventId === focused)?.querySelector("summary").focus({preventScroll:true});
}

function selectView(moveFocus = false) {
  const hash = location.hash;
  const view = ["#materials", "#materials-title"].includes(hash) ? "materials"
    : ["#orders", "#orders-title", "#order-activity-title"].includes(hash) ? "orders" : "temperature";
  const titles = {temperature:"Temperature", orders:"Orders", materials:"Materials"};
  const subtitles = {temperature:"Thermal readings, test outcomes and limit excursions",
    orders:"Order states, quality holds and lifecycle changes", materials:"Movement volume by route in the displayed window"};
  for (const name of Object.keys(titles)) element(`${name}-screen`).hidden = view !== name;
  element("page-title").textContent = titles[view];
  element("page-subtitle").textContent = subtitles[view];
  document.title = `${titles[view]} | AIoT with Agents`;
  document.querySelectorAll("nav a").forEach(link => {
    if (link.getAttribute("href") === `#${view}`) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  if (moveFocus) {
    window.scrollTo(0, 0);
    element("page-title").focus({preventScroll:true});
  }
  if (view === "temperature" && snapshot) renderChart(snapshot.recent);
}
window.addEventListener("hashchange", () => selectView(true));
selectView();

function renderTests(data) {
  const latest = data.latest_test;
  const result = element("test-outcome");
  result.textContent = latest ? (latest.event.result === "pass" ? "Pass" : "Fail") : "No tests yet";
  result.dataset.result = latest ? latest.event.result : "none";
  element("test-detail").textContent = latest
    ? `${Number(latest.event.value).toFixed(1)} °C · Received ${new Date(latest.received_at).toLocaleString()}`
    : "No thermal tests in this run.";
  element("test-scope").textContent = latest?.event.order_id
    ? `Test scope — Order: ${latest.event.order_id} · Lot: ${latest.event.lot_id}`
    : "Station-level tests do not authorize quality-gated order completion.";
  const rows = (data.tests || []).map(({event}) => {
    const row = document.createElement("tr");
    const sequence = document.createElement("th");
    sequence.scope = "row";
    sequence.textContent = event.sequence;
    row.append(sequence);
    for (const [index, value] of [event.result === "pass" ? "Pass" : "Fail", `${Number(event.value).toFixed(1)} °C`, `${event.threshold} °C`].entries()) {
      const cell = document.createElement("td");
      cell.textContent = value;
      if (index === 0) cell.dataset.result = event.result;
      row.append(cell);
    }
    const timestamp = document.createElement("td");
    const time = document.createElement("time");
    fillTime(time, event.occurred_at);
    timestamp.append(time);
    row.append(timestamp);
    return row;
  });
  element("test-results").replaceChildren(...rows);
  // Outcome strip, oldest to newest; each cell states its result in text.
  element("test-strip").replaceChildren(...(data.tests || []).toReversed().map(({event}) => {
    const cell = document.createElement("li");
    cell.dataset.result = event.result;
    cell.append(textNode("strong", event.result === "pass" ? "Pass" : "Fail"),
      textNode("span", `${Number(event.value).toFixed(1)}°`));
    return cell;
  }));
}

function renderChart(arrivals) {
  const chart = element("trend-chart");
  chart.querySelectorAll("g").forEach(node => node.remove());
  const data = arrivals.toReversed();
  if (!data.length) {
    element("trend-description").textContent = "No persisted readings in this run.";
    element("chart-note").textContent = "Waiting for source readings";
    return;
  }
  const width = Math.max(320, chart.clientWidth || 720);
  const height = width < 520 ? 240 : 300;
  chart.setAttribute("viewBox", `0 0 ${width} ${height}`);
  const right = width - 14, left = 34, top = 28, bottom = height - 30;
  const group = document.createElementNS("http://www.w3.org/2000/svg", "g");
  const add = (tag, attrs, text) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
    if (text !== undefined) node.textContent = text;
    group.append(node);
    return node;
  };
  const values = data.map(row => Number(row.event.value));
  const {low, high} = thermalScale(values);
  const times = data.map(row => Date.parse(row.event.occurred_at));
  const first = times[0], last = times.at(-1);
  const x = index => left + (last === first ? 0.5 : (times[index] - first) / (last - first)) * (right - left);
  const y = value => top + (high - value) / (high - low) * (bottom - top);
  add("rect", {x:left, y:top, width:right-left, height:y(TEST_LIMIT)-top, class:"fail-zone"});
  for (let value = low; value <= high; value += high - low > 40 ? 10 : 5) {
    add("line", {x1:left, x2:right, y1:y(value), y2:y(value), class:value === low ? "axis" : "grid"});
    add("text", {x:left-8, y:y(value)+3.5, "text-anchor":"end"}, String(value));
  }
  add("line", {x1:left, x2:right, y1:y(TEST_LIMIT), y2:y(TEST_LIMIT), class:"test-limit"});
  // Keep the label clear of fault points clustered just above the limit.
  add("text", {x:left, y:top-10, "text-anchor":"start", class:"limit-label"}, `${TEST_LIMIT} °C test limit`);
  for (const fraction of last === first ? [0.5] : [0, 0.5, 1]) {
    add("text", {x:left+fraction*(right-left), y:height-8, "text-anchor":fraction === 0 ? "start" : fraction === 1 ? "end" : "middle"},
      formatter.format(new Date(first + fraction * (last - first))));
  }
  // Split at missing sequence numbers: no line or area is drawn across a gap.
  const joinsPrevious = i => i > 0 && data[i].event.sequence === data[i-1].event.sequence + 1;
  const runs = [];
  data.forEach((row, i) => joinsPrevious(i) ? runs.at(-1).push(i) : runs.push([i]));
  const point = i => `${x(i).toFixed(1)},${y(values[i]).toFixed(1)}`;
  for (const run of runs) {
    if (run.length > 1) add("path", {class:"area",
      d:`M${x(run[0]).toFixed(1)},${bottom} L${run.map(point).join(" L")} L${x(run.at(-1)).toFixed(1)},${bottom} Z`});
  }
  add("path", {d:runs.map(run => `M${run.map(point).join(" L")}`).join(" "), class:"series"});
  // Segments joining two limit readings are redrawn in the critical stroke.
  const hotSegments = data.map((row, i) => joinsPrevious(i) && values[i] >= TEST_LIMIT && values[i-1] >= TEST_LIMIT
    ? `M${point(i-1)} L${point(i)}` : "").join("");
  if (hotSegments) add("path", {d:hotSegments, class:"series-hot"});
  const peak = Math.max(...values), lastIndex = data.length - 1;
  data.forEach((row, i) => {
    const hot = values[i] >= TEST_LIMIT, latest = i === lastIndex;
    // A sample with no neighbours has a zero-length path segment; mark it so it stays visible.
    const isolated = !joinsPrevious(i) && !(i + 1 < data.length && joinsPrevious(i + 1));
    if (!hot && !latest && !isolated) return;
    const cx = x(i), cy = y(values[i]);
    // Limit readings are diamonds, so their state does not rely on colour.
    const mark = hot ? add("path", {d:`M${cx},${cy-4} L${cx+4},${cy} L${cx},${cy+4} L${cx-4},${cy} Z`, class:"fault-point"})
      : add("circle", {cx, cy, r:latest ? 3.5 : 2.5, class:"point"});
    const title = document.createElementNS("http://www.w3.org/2000/svg", "title");
    title.textContent = `${formatter.format(new Date(row.event.occurred_at))} · ${values[i].toFixed(1)} °C`;
    mark.append(title);
  });
  const peakIndex = values.indexOf(peak);
  if (peakIndex !== lastIndex) add("text", {x:Math.min(right-16, Math.max(left+16, x(peakIndex))), y:y(peak)-9,
    "text-anchor":"middle", class:peak >= TEST_LIMIT ? "peak-label" : "peak-note"}, `peak ${peak.toFixed(1)}`);
  // Ring and value for the last observed reading; the label sits below unless it would leave the plot.
  const lastX = x(lastIndex), lastY = y(values[lastIndex]);
  add("circle", {cx:lastX, cy:lastY, r:8, class:"last-ring"});
  add("text", {x:Math.min(right, lastX+8), y:lastY + 24 > bottom ? lastY-14 : lastY+22, "text-anchor":"end", class:"callout"},
    `${values[lastIndex].toFixed(1)} °C`);
  chart.append(group);
  element("trend-description").textContent = `${data.length} most recent source readings from the latest run. Minimum ${Math.min(...values).toFixed(1)}, peak ${peak.toFixed(1)}, last observed ${values[lastIndex].toFixed(1)} degrees Celsius. ${values.filter(v=>v>=TEST_LIMIT).length} readings at or above the ${TEST_LIMIT} degree test limit. Exact readings are available in Explore event records.`;
  element("chart-note").textContent = `Scenario time · ${data.length} source readings · °C`;
}
// Shared by the chart and the hero range strip so both use one axis.
function thermalScale(values) {
  return {low: Math.min(30, Math.floor(Math.min(...values) / 5) * 5),
    high: Math.max(50, Math.ceil(Math.max(...values) / 5) * 5)};
}

function textNode(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}
function replaceIfChanged(node, key, children) {
  if (node.dataset.renderKey === key) return;
  node.dataset.renderKey = key;
  node.replaceChildren(...children);
}
// The tag names the evidence behind a flag (Hold, Limit, Delivery…), so severity never depends on colour alone.
function notice(tag, title, detail, severity = "info", href) {
  const item = document.createElement("li");
  item.dataset.severity = severity;
  item.append(textNode("span", tag, "tag"), textNode("strong", title), textNode("p", detail));
  if (href) {
    const link = textNode("a", "Review orders");
    link.href = href;
    item.append(link);
  }
  return item;
}
function logItem(tag, title, detail, timestamp, severity = "info") {
  const item = document.createElement("li");
  item.dataset.severity = severity;
  const time = document.createElement("time");
  fillTime(time, timestamp);
  item.append(time, textNode("span", tag, "tag"), textNode("strong", title), textNode("span", detail, "detail"));
  return item;
}
// Groups the loaded order changes into one left-to-right state track per order.
function lifecycleTracks(orderEvents) {
  const stepLabels = {...orderLabels, placed:"Placed"};
  const tracks = new Map();
  // The API lists changes newest first; reverse so each track reads in scenario order.
  for (const {event} of orderEvents.toReversed()) {
    if (!tracks.has(event.order_id)) tracks.set(event.order_id, []);
    tracks.get(event.order_id).push(event);
  }
  const step = (status, origin) => {
    const item = document.createElement("li");
    const chip = textNode("span", stepLabels[status] || status, "chip");
    chip.dataset.orderStatus = status;
    if (origin) chip.dataset.origin = "true";
    item.append(chip);
    return item;
  };
  const latest = changes => Date.parse(changes.at(-1).occurred_at);
  return [...tracks.values()].sort((a, b) => latest(b) - latest(a)).map(changes => {
    const item = document.createElement("li");
    if (changes.at(-1).status === "held") item.dataset.severity = "critical";
    const steps = document.createElement("ol");
    steps.className = "steps";
    steps.append(step(changes[0].previous_status || "placed", true), ...changes.map(change => step(change.status)));
    const time = document.createElement("time");
    fillTime(time, changes.at(-1).occurred_at);
    item.append(textNode("span", `Order ${changes[0].order_id.slice(0, 8)}`, "track-id"), steps, time);
    return item;
  });
}
function timeWindow(data) {
  const scope = data.scope;
  return scope?.window_start ? `${formatter.format(new Date(scope.window_start))} – ${formatter.format(new Date(scope.window_end))}` : "No samples yet";
}
// One stacked bar of the run's order states; the legend carries every count as text.
function renderComposition(id, rows) {
  const bar = document.createElement("div");
  bar.className = "composition-bar";
  bar.setAttribute("aria-hidden", "true");
  const legend = document.createElement("ul");
  legend.className = "composition-legend";
  for (const {label, value, state} of rows) {
    if (value) {
      const segment = document.createElement("span");
      segment.dataset.state = state;
      segment.style.flexGrow = value;
      bar.append(segment);
    }
    const item = document.createElement("li");
    item.dataset.state = state;
    item.dataset.empty = value === 0;
    item.append(document.createElement("i"), textNode("span", label), textNode("strong", String(value)));
    legend.append(item);
  }
  replaceIfChanged(element(id), JSON.stringify(rows), [bar, legend]);
}
// Column chart of movement units. Every group shares one scale so heights compare across groups.
function renderFlow(id, groups) {
  const max = Math.max(1, ...groups.flatMap(group => group.rows.map(row => row.value)));
  const children = groups.map(({title, rows}) => {
    const group = document.createElement("div");
    group.className = "flow-group";
    const columns = document.createElement("ul");
    columns.className = "flow-columns";
    for (const {label, detail, value, state} of rows) {
      const column = document.createElement("li");
      column.dataset.state = state;
      const bar = document.createElement("div");
      bar.className = "flow-bar";
      bar.setAttribute("aria-hidden", "true");
      const fill = document.createElement("span");
      fill.style.height = `${value / max * 100}%`;
      bar.append(fill);
      // Label first for reading order; CSS places the value above the bar.
      column.append(textNode("span", label, "flow-label"), textNode("strong", String(value), "flow-value"),
        bar, textNode("span", detail, "flow-route"));
      columns.append(column);
    }
    group.append(textNode("h3", title), columns);
    return group;
  });
  replaceIfChanged(element(id), JSON.stringify(groups), children);
}
// Positions the hero strip: window range, last observed mark and the test limit on the chart's scale.
function renderRange(values, last) {
  const present = last === null ? values : [...values, last];
  const {low, high} = thermalScale(present.length ? present : [TEST_LIMIT]);
  const percent = value => `${(value - low) / (high - low) * 100}%`;
  element("range-fail").style.left = percent(TEST_LIMIT);
  element("range-limit").style.left = percent(TEST_LIMIT);
  const windowBar = element("range-window"), lastMark = element("range-last");
  windowBar.hidden = !values.length;
  lastMark.hidden = last === null;
  if (values.length) {
    const min = Math.min(...values), max = Math.max(...values);
    windowBar.style.left = percent(min);
    windowBar.style.width = `${(max - min) / (high - low) * 100}%`;
    element("window-range").textContent = `Window ${min.toFixed(1)} – ${max.toFixed(1)} °C · scale ${low} – ${high} °C · dashed mark at the ${TEST_LIMIT} °C limit`;
  } else element("window-range").textContent = "No readings in the displayed window";
  if (last !== null) lastMark.style.left = percent(last);
}
function renderAttention(data, streamState) {
  const held = Number(data.order_status_counts?.held || 0);
  const temperature = data.current ? Number(data.current.event.value) : null;
  // Called from the 250 ms heartbeat: skip DOM work unless an input changed.
  const key = JSON.stringify([streamState, held, temperature, Boolean(data.last_received)]);
  const list = element("attention-list");
  if (list.dataset.renderKey === key) return;
  const critical = element("critical-strip");
  critical.hidden = held === 0;
  critical.textContent = `Quality hold · ${held} order${held===1 ? "" : "s"} blocked from completion and dispatch. Review orders →`;
  const items = [];
  if (streamState !== "Live") items.push(notice("Delivery", streamState === "Stale" ? "No recent delivery" : streamState,
    data.last_received ? "Values are last observed. Current conditions are unconfirmed." : "Waiting for source readings.", "warning"));
  if (temperature !== null && temperature >= TEST_LIMIT) items.push(notice("Limit", "Thermal limit exceeded",
    `Last observed ${temperature.toFixed(1)} °C · test limit ${TEST_LIMIT} °C`, "critical"));
  if (held) items.push(notice("Hold", `${held} quality hold${held===1 ? "" : "s"}`,
    "Awaiting a passing retest for each affected order and lot.", "critical", "#orders"));
  if (!items.length) items.push(notice("Clear", "No active limit or hold flags", "Based on the latest stored run; not an independent safety assessment."));
  replaceIfChanged(list, key, items);
}
function renderOverview(data) {
  const counts = data.order_status_counts || {};
  const total = Object.values(counts).reduce((sum,n)=>sum+Number(n),0);
  const holdCount = Number(counts.held || 0);
  const values = data.recent.map(row=>Number(row.event.value));
  const peak = values.length ? Math.max(...values) : null;
  if (peak === null) element("peak").textContent = "—";
  else setReading(element("peak"), peak);
  element("peak").dataset.state = peak !== null && peak >= TEST_LIMIT ? "critical" : "normal";
  const overLimit = values.filter(value => value >= TEST_LIMIT).length;
  element("over-limit-count").textContent = values.length ? overLimit : "—";
  element("over-limit-count").dataset.state = overLimit ? "critical" : "normal";
  element("over-limit-detail").textContent = `of ${values.length} readings in the displayed window`;
  renderRange(values, data.current ? Number(data.current.event.value) : null);
  element("sample-count").textContent = data.scope?.sample_count ?? data.recent.length;
  for (const id of ["temperature-held","held-count","material-held"]) {
    element(id).textContent = holdCount;
    element(id).dataset.state = holdCount ? "critical" : "normal";
  }
  element("running-count").textContent = counts.running || 0;
  element("completed-count").textContent = counts.completed || 0;
  element("terminal-count").textContent = `${counts.cancelled || 0} / ${counts.returned || 0}`;
  element("source-run").textContent = data.scope?.source_run_id || "—";
  element("window-label").textContent = timeWindow(data);
  element("banner-received").textContent = data.last_received ? `Last received ${new Date(data.last_received).toLocaleString()}` : "No stored readings";
  element("order-total").textContent = total;
  element("order-population").textContent = total ? "Current stored state of every order in the run" : "No orders in this run";
  renderComposition("order-distribution", Object.keys(orderLabels).map(state=>({label:orderLabels[state],value:Number(counts[state]||0),state})));
  const holdItems = (data.held_orders || []).map(({event})=>notice("Hold", `Order ${event.order_id.slice(0,8)}`,
    `On hold since ${formatter.format(new Date(event.occurred_at))} · awaiting passing retest`, "critical"));
  const unlistedHolds = holdCount - holdItems.length;
  if (!holdItems.length) holdItems.push(notice("Clear", "No stored quality holds", "Across the latest simulation run."));
  else if (unlistedHolds > 0) holdItems.push(notice("More", "More holds",
    `${unlistedHolds} more held order${unlistedHolds===1 ? " is" : "s are"} not listed.`, "critical"));
  // The total is part of the key: new holds beyond the listed five must update "More holds".
  replaceIfChanged(element("hold-list"),JSON.stringify([holdCount, data.held_orders || []]),holdItems);
  const tracks = lifecycleTracks(data.order_events || []);
  replaceIfChanged(element("order-timeline"),JSON.stringify(data.order_events),tracks.length ? tracks : [textNode("li","No order activity in this run.","empty")]);
  const issueTags = {held:"Hold", returned:"Return", cancelled:"Cancel"};
  const incidents = (data.issue_events || []).map(({event})=>({time:event.occurred_at,
    tag:issueTags[event.status] || "Retest",
    title:event.status === "held" ? "Order held · awaiting retest" : event.previous_status === "held" && event.status !== "cancelled" ? "Passing retest · order resumed" : `Order ${event.status}`,
    detail:`Order ${event.order_id.slice(0,8)}`,severity:event.status === "held" ? "critical" : event.status === "returned" ? "warning" : "info"}));
  const chronological = data.recent.toReversed();
  chronological.forEach(({event},i)=>{
    const hot = event.value>=TEST_LIMIT, previous = i ? chronological[i-1].event.value>=TEST_LIMIT : null;
    if (hot !== previous && (hot || previous !== null)) incidents.push({time:event.occurred_at,
      tag:hot ? "Limit" : "Normal",
      title:hot ? "Thermal limit exceeded" : "Temperature below test limit",
      detail:`${Number(event.value).toFixed(1)} °C · source reading ${event.sequence}`,
      severity:hot ? "critical" : "info"});
  });
  incidents.sort((a,b)=>Date.parse(b.time)-Date.parse(a.time));
  replaceIfChanged(element("issue-timeline"),JSON.stringify(incidents),incidents.length ? incidents.slice(0,6).map(item=>logItem(item.tag,item.title,item.detail,item.time,item.severity)) : [textNode("li","No issue transitions in the displayed window.","empty")]);
  const routes = data.movement_totals || [];
  const routeLabels = {replenishment:"Replenishment",issue:"Issued to production",release:"Cancellation release",completion:"Finished production",dispatch:"Dispatched",return:"Customer return"};
  const ordered = ["replenishment","issue","completion","dispatch","release","return"];
  const movementTotal = name=>routes.filter(row=>row.movement===name).reduce((sum,row)=>sum+Number(row.quantity),0);
  element("dispatched-units").textContent = movementTotal("dispatch");
  element("returned-units").textContent = movementTotal("return");
  element("finished-units").textContent = movementTotal("completion");
  element("movement-count").textContent = routes.reduce((sum,row)=>sum+Number(row.event_count),0);
  const flowRow = movement=>{
    // One movement type can use several routes; list each so the total is not attributed to one route.
    const movementRoutes = routes.filter(row=>row.movement===movement);
    return {label:routeLabels[movement],
      detail:movementRoutes.length ? movementRoutes.map(row=>`${row.origin} → ${row.destination}`).join(" · ") : "No movement in this window",
      value:movementTotal(movement),state:movement};
  };
  renderFlow("material-flow", [{title:"Supply to dispatch",rows:ordered.slice(0,4).map(flowRow)},
    {title:"Releases and returns",rows:ordered.slice(4).map(flowRow)}]);
  const watch = [];
  if (holdCount) watch.push(notice("Hold", `${holdCount} quality hold${holdCount===1 ? "" : "s"}`, "Completion and dispatch remain blocked for held orders.","critical","#orders"));
  const returnedUnits = movementTotal("return");
  if (returnedUnits) watch.push(notice("Return", "Customer returns in window",`${returnedUnits} returned units moved in the displayed window. Route volume, not stock on hand.`,"warning"));
  if (!watch.length) watch.push(notice("Clear", "No hold or return flags in scope","Movements reflect stored history, not available stock."));
  replaceIfChanged(element("material-watch"),JSON.stringify([holdCount,routes]),watch);
  element("material-window").textContent = `Scenario window ${timeWindow(data)}`;
}

async function load() {
  clearTimeout(timer);
  if (pending || document.hidden) return;
  pending = true;
  refresh.setAttribute("aria-disabled", "true");
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 5000);
  try {
    const response = await fetch("/api/snapshot", {cache:"no-store", signal:controller.signal});
    if (!response.ok) throw new Error("Data unavailable");
    const data = await response.json();
    render(data);
    snapshot = data;
    fetchedAt = performance.now();
    unavailable = false;
    error.hidden = true;
  } catch {
    unavailable = true;
    const message = snapshot
      ? "Factory data unavailable. Last known readings are retained. Check the dashboard server and PostgreSQL."
      : "Factory data unavailable. No readings have loaded yet. Check the dashboard server and PostgreSQL.";
    if (error.textContent !== message) error.textContent = message;
    error.hidden = false;
  } finally {
    clearTimeout(timeout);
    pending = false;
    refresh.setAttribute("aria-disabled", "false");
    updateStatus();
    if (!document.hidden) timer = setTimeout(load, 1000);
  }
}
refresh.addEventListener("click", load);
document.addEventListener("visibilitychange", () => {
  clearTimeout(timer);
  clearInterval(heartbeat);
  if (!document.hidden) {
    updateStatus();
    load();
    heartbeat = setInterval(updateStatus, 250);
  }
});
heartbeat = setInterval(updateStatus, 250);
let chartWidth = 0;
new ResizeObserver(([entry]) => {
  const width = Math.round(entry.contentRect.width);
  if (width !== chartWidth && snapshot) {
    chartWidth = width;
    renderChart(snapshot.recent);
  }
}).observe(element("trend-chart"));

load();
