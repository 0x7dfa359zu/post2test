// One Streamlit trigger crosses the network. Everything else stays local.
const paths = {
  compare: "M2 4h8v16H2z M14 4h8v16h-8z M5 9h2 M17 9h2 M5 13h2 M17 13h2",
  help: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M9 9a3 3 0 1 1 5 2.2c-1 .8-2 1-2 2.3 M12 17h.01",
  info: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M12 11v5 M12 7h.01",
  moon: "M21 13A9 9 0 0 1 11 3 9 9 0 1 0 21 13Z",
  sun: "M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0 M12 2v2 M12 20v2 M2 12h2 M20 12h2 M5 5l1 1 M18 18l1 1 M5 19l1-1 M18 6l1-1",
  message: "M3 5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H9l-6 4Z M7.5 8H16 M7.5 12.5H13",
  issue: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M14 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0 M11 12h2",
  flask: "M8 3h8M10 3v7l-6 9q-1 2 1 2h14q2 0 1-2l-6-9V3 M8 14h8",
  x: "M3 3h5l13 18h-5z M3 21l7.6-8.1 M13.3 10.4 20.5 3",
  paste: "M9 5H6q-2 0-2 2v13q0 1 2 1h12q2 0 2-2V7q0-2-2-2h-3 M9 3h6v4H9z M8 12h8M8 16h6",
  calendar: "M4 5h16q1 0 1 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 1-2 M3 10h18M8 3v4m8-4v4M10 14l4 4m0-4-4 4",
  sheet: "M5 2h10l5 5v15H5z M14 2v6h6M9 12h7M9 16h7M12 12v7",
  question: "M3 5q0-2 2-2h14q2 0 2 2v11q0 2-2 2H9l-6 4Z M10 8a2 2 0 1 1 4 0q0 1-2 2.5 M12 14h.01",
  globe: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M2 12h20 M12 2c-5 5-5 15 0 20 5-5 5-15 0-20Z",
  down: "M6 9l6 6 6-6",
  copy: "M9 9h12v12H9z M5 15H3V3h12v2",
  download: "M12 3v12 M7 10l5 5 5-5 M3 15v5h18v-5",
  eye: "M2 12Q12-4 22 12 12 28 2 12Z M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0",
  code: "M7 6l-6 6 6 6M17 6l6 6-6 6M14 3l-4 18",
  spark: "M10 4q1 8 8 8-7 1-8 9-1-8-8-9 7-1 8-8Z M19 2v6 M16 5h6",
  bug: "M7 8h10v8a5 5 0 1 1-10 0Z M9 8V6a3 3 0 1 1 6 0v2 M9 4 7 2 M15 4l2-2 M7 10 3 7M7 14H2M7 17l-4 3 M17 10l4-3M17 14h5M17 17l4 3 M12 14v7",
  close: "M6 6l12 12M6 18 18 6",
};
function icon(name) {
  return `<i aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name]}"/></svg></i>`;
}

function esc(text) {
  return text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;").replaceAll("'", "&#39;");
}

function preview({ issue: item, kind, labels: l, source, url }) {
  const badge = { reported: "message", inferred: "spark", unknown: "help" };
  const heading = (key, tag) => `<div class="section-head"><h3>${l[key]}</h3>
    <span class="badge ${tag}">${icon(badge[tag])}${l[tag]}</span></div>`;
  const row = text => `<li><span>${text}</span></li>`;
  const bug = item.report_type === "Bug Report";
  const parts = [
    `<span class="type ${bug ? "" : "neutral"}">${icon(bug ? "bug" : "message")}${kind}</span>
     <h2>${esc(item.title)}</h2>`,
    `<section>${heading("behavior", "reported")}<p>${esc(item.reported)}</p>
     ${item.quote ? `<blockquote>“${esc(item.quote)}”</blockquote>` : ""}</section>`
  ];
  if (item.steps.length) {
    const steps = item.steps.map(s => row(esc(s.action) + (s.assumption ? `<span class="assume">${l.assumption}</span>` : "")));
    parts.push(`<section>${heading("steps", "inferred")}<ol>${steps.join("")}</ol></section>`);
  }
  if (item.expected) {
    parts.push(`<section>${heading("expected", item.expectation)}${esc(item.expected)}</section>`);
  }
  if (item.missing.length) {
    parts.push(`<section>${heading("missing", "unknown")}<ol>${item.missing.map(q => row(esc(q))).join("")}</ol></section>`);
  }
  if (item.tests.length) {
    const tests = item.tests.map(t => row(["given","when","then"].map(k => `<b>${l[k]}</b> ${esc(t[k])}`).join(" · ")));
    parts.push(`<section>${heading("tests", "inferred")}<ul>${tests.join("")}</ul></section>`);
  }
  const citation = url ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(url)}</a> · ${l.verified}` : l[source];
  parts.push(`<section class="matter"><b>${l.source}</b> · ${citation} ${source === "demo" ? "· " + l.note : ""}<p>${l.review}</p></section>`);
  return parts.join("");
}

export default function ({ parentElement, data, setTriggerValue }) {
  const $ = selector => parentElement.querySelector(selector);
  const all = selector => parentElement.querySelectorAll(selector);
  const root = $("#workspace");
  // Streamlit updates this component in place. Keep unsent edits in the DOM only.
  const state = root.editorState ??= {
    mode: "demo", example: data.demoOnly && location.hash === "#invoices" ? "invoices" : "booking", language: "en", view: "preview",
    pending: null, result: null, error: "",
  };
  const reply = data.reply;
  if (reply && state.pending && reply.id === state.pending) {
    state.result = reply.draft;
    state.error = reply.error;
    state.pending = null;
  }
  all("[data-icon]").forEach(i => i.outerHTML = icon(i.dataset.icon));
  const current = () => state.mode === "demo"
    ? data.examples[`${state.example}-${$("#output").value}-${state.language}`] : state.result;
  function render() {
    const demo = state.mode === "demo", draft = current();
    const busy = Boolean(state.pending);
    for (const k of ["mode", "view", "language", "example"]) {
      all(`[data-${k}]`).forEach(btn => btn.setAttribute("aria-pressed", state[k] === btn.dataset[k]));
    }
    $("#examples").hidden = $("#offline").hidden = !demo;
    $("#case-study").hidden = !demo || state.example !== "invoices";
    if (demo) {
      $("#original").lang = state.language;
      $("#original").textContent = draft.original;
    }
    if (!data.demoOnly) {
      $("#live").hidden = demo;
      $("#nokey").hidden = data.configured;
      $("#text-field").hidden = state.mode !== "paste";
      $("#url-field").hidden = state.mode !== "x";
      $("#fetched").hidden = !(draft && state.mode === "x");
      $("#fetched .quote").textContent = state.mode === "x" && draft ? draft.original : "";
      $("#error").hidden = !state.error;
      $("#error").textContent = state.error;
      all(".input button,input,textarea,select").forEach(el => el.disabled = busy);
      $("#generate").disabled = busy || !data.configured;
      $("#generate").innerHTML = icon("spark") + (busy ? "Generating…" : "Generate issue");
    }
    $("#copy").disabled = $("#download").disabled = !draft;
    $("#source-tag").innerHTML = draft ? icon({demo:"flask",x:"x",paste:"paste"}[state.mode]) + draft.labels[state.mode] : "";
    $("#empty").hidden = Boolean(draft);
    $("#empty").innerHTML = icon(busy ? "spark" : "issue") +
      (busy ? "<strong>Generating with Grok…</strong><span>Please keep this tab open.</span>"
       : "<strong>Your draft will appear here</strong><span>Enter a report, select the output language and choose Generate issue.</span>");
    $("#preview").hidden = !draft || state.view !== "preview";
    $("#preview").lang = draft?.language || "en";
    $("#preview").innerHTML = draft ? preview(draft) : "";
    $("#markdown").hidden = !draft || state.view !== "markdown";
    $("#markdown").textContent = draft?.markdown || "";
  }
  function invalidate() {
    state.result = null;
    state.error = "";
    render();
  }
  for (const k of ["mode", "view", "language", "example"]) {
    all(`[data-${k}]`).forEach(btn => btn.onclick = () => {
      if (state[k] === btn.dataset[k]) return;
      state[k] = btn.dataset[k];
      k === "view" ? render() : invalidate();
    });
  }
  $("#output").onchange = invalidate;
  if (!data.demoOnly) $("#text").oninput = $("#url").oninput = invalidate;
  $("#help").onclick = () => $("dialog").showModal();
  $("#close").onclick = () => $("dialog").close();
  $("#theme").onclick = () => {
    const dark = root.classList.toggle("dark");
    $("#theme").setAttribute("aria-label", `Switch to ${dark?"light":"dark"} theme`);
    $("#theme").innerHTML = icon(dark ? "sun" : "moon");
  };
  if (!data.demoOnly) {
    $("#generate").onclick = () => {
      if (state.pending || !data.configured || state.mode === "demo") return;
      const value = $(state.mode === "paste" ? "#text" : "#url").value.trim();
      if (!value) {
        state.error = "Enter a report or an X post URL first.";
        render();
        return;
      }
      state.pending = crypto.randomUUID();
      state.view = "preview";
      invalidate();
      setTriggerValue("generate", { id: state.pending, mode: state.mode, language: $("#output").value, value });
    };
  }
  function notify(message) {
    const toast = $(".toast");
    toast.hidden = false;
    toast.textContent = message;
    clearTimeout(state.timer);
    state.timer = setTimeout(() => toast.hidden = true, 2500);
  }
  $("#copy").onclick = async () => {
    const text = current()?.markdown;
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      notify("Markdown copied");
    } catch {
      state.view = "markdown";
      render();
      const range = document.createRange();
      range.selectNodeContents($("#markdown"));
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      notify("Clipboard unavailable. Press ⌘C or Ctrl+C.");
    }
  };
  $("#download").onclick = () => {
    const draft = current();
    if (!draft) return;
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([draft.markdown], { type: "text/markdown;charset=utf-8" }));
    link.download = `post2test-${draft.source}-${draft.language}.md`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
  render();
}
