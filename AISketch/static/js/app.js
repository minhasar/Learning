(() => {
  const promptInput = document.getElementById("prompt-input");
  const charCount = document.getElementById("char-count");
  const generateBtn = document.getElementById("generate-btn");
  const placeholder = document.getElementById("placeholder");
  const loading = document.getElementById("loading");
  const loadingSub = document.getElementById("loading-sub");
  const svgDisplay = document.getElementById("svg-display");
  const toolbar = document.getElementById("toolbar");
  const copyBtn = document.getElementById("copy-btn");
  const downloadBtn = document.getElementById("download-btn");
  const usageInfo = document.getElementById("usage-info");
  const usageText = document.getElementById("usage-text");
  const gallerySection = document.getElementById("gallery-section");
  const gallery = document.getElementById("gallery");

  let currentSvg = "";
  let currentPrompt = "";
  let isGenerating = false;
  const sketchHistory = [];

  const loadingMessages = [
    "Sharpening pencils…",
    "Sketching outlines…",
    "Adding details…",
    "Hatching shadows…",
    "Refining strokes…",
    "Almost there…",
  ];
  let loadingMsgIndex = 0;
  let loadingInterval = null;

  // ── Prompt input ──────────────────────────────────────────
  promptInput.addEventListener("input", () => {
    const len = promptInput.value.length;
    charCount.textContent = `${len} / 500`;
    generateBtn.disabled = len === 0 || isGenerating;
    charCount.style.color = len > 450 ? "#c84030" : "";
  });

  promptInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
      if (!generateBtn.disabled) generateSketch();
    }
  });

  // ── Example chips ─────────────────────────────────────────
  document.querySelectorAll(".example-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      promptInput.value = chip.dataset.prompt;
      promptInput.dispatchEvent(new Event("input"));
      promptInput.focus();
    });
  });

  // ── Generate button ───────────────────────────────────────
  generateBtn.addEventListener("click", generateSketch);

  // ── Copy ─────────────────────────────────────────────────
  copyBtn.addEventListener("click", async () => {
    if (!currentSvg) return;
    try {
      await navigator.clipboard.writeText(currentSvg);
      copyBtn.classList.add("copied");
      copyBtn.innerHTML = `
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="20 6 9 17 4 12"/>
        </svg>
        Copied!`;
      setTimeout(() => {
        copyBtn.classList.remove("copied");
        copyBtn.innerHTML = `
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
          </svg>
          Copy SVG`;
      }, 2000);
    } catch {
      copyBtn.textContent = "Copy failed";
    }
  });

  // ── Download ──────────────────────────────────────────────
  downloadBtn.addEventListener("click", () => {
    if (!currentSvg) return;
    const blob = new Blob([currentSvg], { type: "image/svg+xml" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `sketch-${currentPrompt.slice(0, 30).replace(/\s+/g, "-")}.svg`;
    a.click();
    URL.revokeObjectURL(url);
  });

  // ── Gallery click ─────────────────────────────────────────
  gallery.addEventListener("click", (e) => {
    const item = e.target.closest(".gallery-item");
    if (!item) return;
    const idx = parseInt(item.dataset.index, 10);
    const entry = sketchHistory[idx];
    if (!entry) return;
    showSvg(entry.svg, entry.prompt);
    promptInput.value = entry.prompt;
    promptInput.dispatchEvent(new Event("input"));
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  // ── Core generate function ────────────────────────────────
  async function generateSketch() {
    if (isGenerating) return;
    const prompt = promptInput.value.trim();
    if (!prompt) return;

    isGenerating = true;
    currentSvg = "";
    currentPrompt = prompt;

    setUIState("loading");

    loadingMsgIndex = 0;
    loadingSub.textContent = loadingMessages[0];
    loadingInterval = setInterval(() => {
      loadingMsgIndex = (loadingMsgIndex + 1) % loadingMessages.length;
      loadingSub.textContent = loadingMessages[loadingMsgIndex];
    }, 2200);

    let svgBuffer = "";

    try {
      const resp = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt }),
      });

      if (!resp.ok) {
        const err = await resp.json();
        throw new Error(err.error || "Server error");
      }

      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let remainder = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        remainder += decoder.decode(value, { stream: true });
        const lines = remainder.split("\n");
        remainder = lines.pop();

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const payload = line.slice(6);

          if (payload.startsWith("[DONE]")) {
            // Parse usage stats
            const parts = payload.split(" ");
            if (parts.length >= 5) {
              const inputTok = parseInt(parts[1], 10);
              const outputTok = parseInt(parts[2], 10);
              const cacheRead = parseInt(parts[3], 10);
              const cacheCreated = parseInt(parts[4], 10);
              showUsage(inputTok, outputTok, cacheRead, cacheCreated);
            }
            break;
          }

          if (payload.startsWith("[ERROR]")) {
            throw new Error(payload.slice(8));
          }

          svgBuffer += payload;

          // Show partial SVG once we have enough to render
          if (svgBuffer.includes("</svg>")) {
            const svgEnd = svgBuffer.lastIndexOf("</svg>") + 6;
            const completeSvg = svgBuffer.slice(0, svgEnd);
            if (isValidSvg(completeSvg)) {
              currentSvg = completeSvg;
              renderSvg(completeSvg);
              if (loading.classList.contains("hidden") === false) {
                setUIState("done");
              }
            }
          }
        }
      }

      // Final extraction — handle any remaining content
      const finalSvg = extractSvg(svgBuffer);
      if (finalSvg && isValidSvg(finalSvg)) {
        currentSvg = finalSvg;
        renderSvg(finalSvg);
        addToGallery(finalSvg, prompt);
        setUIState("done");
      } else if (currentSvg) {
        addToGallery(currentSvg, prompt);
        setUIState("done");
      } else {
        throw new Error("No valid SVG was generated. Try a different prompt.");
      }
    } catch (err) {
      setUIState("error", err.message);
    } finally {
      isGenerating = false;
      clearInterval(loadingInterval);
      generateBtn.disabled = promptInput.value.trim() === "";
      generateBtn.classList.remove("loading");
      generateBtn.querySelector(".btn-text").textContent = "Generate Sketch";
    }
  }

  // ── UI state machine ──────────────────────────────────────
  function setUIState(state, message = "") {
    placeholder.classList.add("hidden");
    loading.classList.add("hidden");
    svgDisplay.classList.add("hidden");
    toolbar.classList.add("hidden");

    switch (state) {
      case "loading":
        loading.classList.remove("hidden");
        generateBtn.disabled = true;
        generateBtn.classList.add("loading");
        generateBtn.querySelector(".btn-text").textContent = "Generating…";
        break;

      case "done":
        svgDisplay.classList.remove("hidden");
        toolbar.classList.remove("hidden");
        clearInterval(loadingInterval);
        break;

      case "error":
        placeholder.classList.remove("hidden");
        placeholder.querySelector(".placeholder-text").textContent =
          "⚠ " + message;
        placeholder.querySelector(".placeholder-sub").textContent =
          "Please try again with a different prompt.";
        clearInterval(loadingInterval);
        break;
    }
  }

  // ── SVG helpers ───────────────────────────────────────────
  function extractSvg(raw) {
    const start = raw.indexOf("<svg");
    const end = raw.lastIndexOf("</svg>");
    if (start === -1 || end === -1) return null;
    return raw.slice(start, end + 6);
  }

  function isValidSvg(svg) {
    return svg.includes("<svg") && svg.includes("</svg>");
  }

  function renderSvg(svg) {
    svgDisplay.innerHTML = svg;
    const svgEl = svgDisplay.querySelector("svg");
    if (svgEl) {
      svgEl.style.maxWidth = "100%";
      svgEl.style.height = "auto";
    }
  }

  function showSvg(svg, prompt) {
    currentSvg = svg;
    currentPrompt = prompt;
    renderSvg(svg);
    setUIState("done");
    usageInfo.classList.add("hidden");
  }

  // ── Usage display ─────────────────────────────────────────
  function showUsage(input, output, cacheRead, cacheCreated) {
    const isCacheHit = cacheRead > 0;
    usageInfo.classList.remove("hidden", "cache-hit");

    if (isCacheHit) {
      const saved = Math.round((cacheRead / (input + cacheRead)) * 100);
      usageText.textContent = `⚡ Cache hit — ~${saved}% tokens saved`;
      usageInfo.classList.add("cache-hit");
    } else {
      usageText.textContent = `${input + cacheCreated} in · ${output} out`;
    }
  }

  // ── Gallery ───────────────────────────────────────────────
  function addToGallery(svg, prompt) {
    sketchHistory.unshift({ svg, prompt });
    if (sketchHistory.length > 12) sketchHistory.pop();
    renderGallery();
  }

  function renderGallery() {
    if (sketchHistory.length === 0) {
      gallerySection.classList.add("hidden");
      return;
    }
    gallerySection.classList.remove("hidden");
    gallery.innerHTML = sketchHistory
      .map(
        (entry, i) => `
        <div class="gallery-item" data-index="${i}" title="${escapeHtml(entry.prompt)}">
          ${scaledSvg(entry.svg)}
          <div class="gallery-item-label">${escapeHtml(entry.prompt)}</div>
        </div>`
      )
      .join("");
  }

  function scaledSvg(svg) {
    return svg.replace(
      /(<svg[^>]*)(width|height)="[^"]*"/gi,
      (_, pre, attr) => pre
    ).replace(/<svg/, '<svg style="width:100%;height:auto"');
  }

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
})();
