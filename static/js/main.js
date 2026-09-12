/**
 * main.js
 * Frontend logic for AI Code Explainer.
 *
 * Responsibilities:
 *  - Collect code + language input
 *  - Kick off a structured analysis request (/api/explain) and a
 *    streaming narrative request (/api/explain/stream) in parallel
 *  - Render markdown + syntax-highlighted output
 *  - Handle tabs, dark mode, copy-to-clipboard, and error states
 */

(() => {
  "use strict";

  // ---------------------------------------------------------------------
  // Element references
  // ---------------------------------------------------------------------
  const codeInput = document.getElementById("code-input");
  const languageSelect = document.getElementById("language-select");
  const explainBtn = document.getElementById("explain-btn");
  const explainBtnLabel = document.getElementById("explain-btn-label");
  const clearBtn = document.getElementById("clear-btn");
  const copyBtn = document.getElementById("copy-btn");
  const charCount = document.getElementById("char-count");
  const errorBanner = document.getElementById("error-banner");
  const themeToggle = document.getElementById("theme-toggle");
  const themeIcon = document.getElementById("theme-icon");

  const narrativeOutput = document.getElementById("narrative-output");
  const lineByLineOutput = document.getElementById("line-by-line-output");
  const structureOutput = document.getElementById("structure-output");
  const complexityOutput = document.getElementById("complexity-output");
  const bugsOutput = document.getElementById("bugs-output");

  const tabs = Array.from(document.querySelectorAll(".tab"));
  const tabPanels = Array.from(document.querySelectorAll(".tab-panel"));

  let latestNarrativeMarkdown = "";
  let isRequestInFlight = false;

  // ---------------------------------------------------------------------
  // Theme handling
  // ---------------------------------------------------------------------
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    themeIcon.textContent = theme === "dark" ? "🌙" : "☀️";
    localStorage.setItem("ace-theme", theme);
  }

  function initTheme() {
    const saved = localStorage.getItem("ace-theme");
    if (saved) {
      applyTheme(saved);
      return;
    }
    const prefersLight = window.matchMedia("(prefers-color-scheme: light)").matches;
    applyTheme(prefersLight ? "light" : "dark");
  }

  themeToggle.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme");
    applyTheme(current === "dark" ? "light" : "dark");
  });

  // ---------------------------------------------------------------------
  // Tabs
  // ---------------------------------------------------------------------
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.remove("tab--active"));
      tabPanels.forEach((p) => p.classList.remove("tab-panel--active"));
      tab.classList.add("tab--active");
      document.getElementById(`tab-${tab.dataset.tab}`).classList.add("tab-panel--active");
    });
  });

  // ---------------------------------------------------------------------
  // Input helpers
  // ---------------------------------------------------------------------
  codeInput.addEventListener("input", () => {
    charCount.textContent = `${codeInput.value.length.toLocaleString()} characters`;
  });

  clearBtn.addEventListener("click", () => {
    codeInput.value = "";
    charCount.textContent = "0 characters";
    resetOutputs();
    hideError();
  });

  copyBtn.addEventListener("click", async () => {
    if (!latestNarrativeMarkdown) return;
    try {
      await navigator.clipboard.writeText(latestNarrativeMarkdown);
      const original = copyBtn.textContent;
      copyBtn.textContent = "Copied!";
      setTimeout(() => (copyBtn.textContent = original), 1500);
    } catch (err) {
      showError("Could not copy to clipboard: " + err.message);
    }
  });

  function showError(message) {
    errorBanner.textContent = message;
    errorBanner.hidden = false;
  }

  function hideError() {
    errorBanner.hidden = true;
    errorBanner.textContent = "";
  }

  function resetOutputs() {
    latestNarrativeMarkdown = "";
    narrativeOutput.innerHTML =
      '<div class="empty-state">Paste some code and click <strong>Explain Code</strong> to get started.</div>';
    lineByLineOutput.innerHTML = '<div class="empty-state">No analysis yet.</div>';
    structureOutput.innerHTML = '<div class="empty-state">No analysis yet.</div>';
    complexityOutput.innerHTML = '<div class="empty-state">No analysis yet.</div>';
    bugsOutput.innerHTML = '<div class="empty-state">No analysis yet.</div>';
    copyBtn.disabled = true;
  }

  function setLoadingState(loading) {
    isRequestInFlight = loading;
    explainBtn.disabled = loading;
    explainBtnLabel.textContent = loading ? "Explaining..." : "Explain Code";
  }

  // ---------------------------------------------------------------------
  // Main action
  // ---------------------------------------------------------------------
  explainBtn.addEventListener("click", async () => {
    if (isRequestInFlight) return;

    const code = codeInput.value.trim();
    const language = languageSelect.value;

    hideError();

    if (!code) {
      showError("Please paste some code before requesting an explanation.");
      return;
    }

    resetOutputs();
    setLoadingState(true);

    narrativeOutput.innerHTML = '<div class="markdown-body streaming-cursor"></div>';
    const narrativeTarget = narrativeOutput.querySelector("div");

    // Fire both requests concurrently: one streams the narrative text,
    // the other returns the full structured JSON analysis.
    const streamPromise = streamNarrative(code, language, narrativeTarget)
      .catch((err) => showError(`Streaming explanation failed: ${err.message}`));

    const structuredPromise = fetchStructuredAnalysis(code, language)
      .catch((err) => showError(`Structured analysis failed: ${err.message}`));

    await Promise.allSettled([streamPromise, structuredPromise]);
    setLoadingState(false);
  });

  // ---------------------------------------------------------------------
  // Streaming request (Server-Sent Events over fetch + ReadableStream)
  // ---------------------------------------------------------------------
  async function streamNarrative(code, language, targetEl) {
    const response = await fetch("/api/explain/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code, language }),
    });

    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.error || `Request failed with status ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let accumulated = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const events = buffer.split("\n\n");
      buffer = events.pop(); // last (possibly incomplete) chunk stays in buffer

      for (const rawEvent of events) {
        const { event, data } = parseSseEvent(rawEvent);
        if (!data) continue;

        if (event === "error") {
          const parsed = JSON.parse(data);
          throw new Error(parsed.error || "Unknown streaming error");
        }
        if (event === "done") continue;

        const parsed = JSON.parse(data);
        if (parsed.delta) {
          accumulated += parsed.delta;
          latestNarrativeMarkdown = accumulated;
          targetEl.innerHTML = renderMarkdown(accumulated);
          copyBtn.disabled = false;
        }
      }
    }

    // Final render without the streaming cursor.
    targetEl.classList.remove("streaming-cursor");
    targetEl.innerHTML = renderMarkdown(accumulated || "_No explanation was returned._");
    highlightAll(targetEl);
  }

  function parseSseEvent(rawEvent) {
    let event = "message";
    let data = "";
    for (const line of rawEvent.split("\n")) {
      if (line.startsWith("event:")) event = line.slice(6).trim();
      if (line.startsWith("data:")) data = line.slice(5).trim();
    }
    return { event, data };
  }

  // ---------------------------------------------------------------------
  // Structured analysis request
  // ---------------------------------------------------------------------
  async function fetchStructuredAnalysis(code, language) {
    const response = await fetch("/api/explain", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code, language }),
    });

    const body = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(body.error || `Request failed with status ${response.status}`);
    }

    renderLineByLine(body.line_by_line || []);
    renderStructure(body.functions || [], body.classes || []);
    renderComplexity(body.complexity);
    renderBugsAndImprovements(body.potential_bugs || [], body.improvements || []);
  }

  // ---------------------------------------------------------------------
  // Renderers
  // ---------------------------------------------------------------------
  function renderMarkdown(markdown) {
    if (window.marked) {
      return marked.parse(markdown, { breaks: true });
    }
    return `<pre>${escapeHtml(markdown)}</pre>`;
  }

  function highlightAll(container) {
    if (window.hljs) {
      container.querySelectorAll("pre code").forEach((block) => hljs.highlightElement(block));
    }
  }

  function renderLineByLine(lines) {
    if (!lines.length) {
      lineByLineOutput.innerHTML = '<div class="empty-state">No line-by-line data returned.</div>';
      return;
    }
    const html = lines
      .map(
        (line) => `
        <div class="line-row">
          <div class="line-row__number">${line.line_number}</div>
          <div class="line-row__body">
            <pre><code>${escapeHtml(line.code)}</code></pre>
            <p class="line-row__explanation">${escapeHtml(line.explanation)}</p>
          </div>
        </div>`
      )
      .join("");
    lineByLineOutput.innerHTML = html;
    highlightAll(lineByLineOutput);
  }

  function renderStructure(functions, classes) {
    if (!functions.length && !classes.length) {
      structureOutput.innerHTML =
        '<div class="empty-state">No top-level functions or classes were detected.</div>';
      return;
    }

    let html = "";
    if (functions.length) {
      html += `<div class="card__group-title">Functions (${functions.length})</div>`;
      html += functions
        .map(
          (fn) => `
          <div class="card">
            <p class="card__title">${escapeHtml(fn.signature || fn.name)}</p>
            <p class="card__desc">${escapeHtml(fn.description)}</p>
          </div>`
        )
        .join("");
    }
    if (classes.length) {
      html += `<div class="card__group-title">Classes (${classes.length})</div>`;
      html += classes
        .map(
          (cls) => `
          <div class="card">
            <p class="card__title">${escapeHtml(cls.name)}</p>
            <p class="card__desc">${escapeHtml(cls.description)}</p>
          </div>`
        )
        .join("");
    }
    structureOutput.innerHTML = html;
  }

  function renderComplexity(complexity) {
    if (!complexity) {
      complexityOutput.innerHTML = '<div class="empty-state">No complexity data returned.</div>';
      return;
    }
    const ratingClass = `badge--${(complexity.rating || "low").toLowerCase()}`;
    complexityOutput.innerHTML = `
      <div class="complexity-grid">
        <div class="stat">
          <div class="stat__label">Cyclomatic Complexity</div>
          <div class="stat__value">${complexity.cyclomatic_complexity}</div>
        </div>
        <div class="stat">
          <div class="stat__label">Time Complexity</div>
          <div class="stat__value">${escapeHtml(complexity.time_complexity)}</div>
        </div>
        <div class="stat">
          <div class="stat__label">Space Complexity</div>
          <div class="stat__value">${escapeHtml(complexity.space_complexity)}</div>
        </div>
        <div class="stat">
          <div class="stat__label">Rating</div>
          <div class="stat__value"><span class="badge ${ratingClass}">${escapeHtml(complexity.rating)}</span></div>
        </div>
      </div>
      <p class="card__desc">${escapeHtml(complexity.explanation)}</p>
    `;
  }

  function renderBugsAndImprovements(bugs, improvements) {
    if (!bugs.length && !improvements.length) {
      bugsOutput.innerHTML = '<div class="empty-state">No issues or suggestions returned.</div>';
      return;
    }
    let html = "";
    if (bugs.length) {
      html += `<div class="card__group-title">Potential Bugs (${bugs.length})</div>`;
      html += bugs
        .map(
          (bug) => `<div class="list-item"><span class="list-item__icon">🐞</span><span>${escapeHtml(bug)}</span></div>`
        )
        .join("");
    }
    if (improvements.length) {
      html += `<div class="card__group-title">Suggested Improvements (${improvements.length})</div>`;
      html += improvements
        .map(
          (imp) => `<div class="list-item"><span class="list-item__icon">✨</span><span>${escapeHtml(imp)}</span></div>`
        )
        .join("");
    }
    bugsOutput.innerHTML = html;
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str ?? "";
    return div.innerHTML;
  }

  // ---------------------------------------------------------------------
  // Init
  // ---------------------------------------------------------------------
  initTheme();
})();
