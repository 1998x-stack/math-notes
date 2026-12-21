"use strict";
// Public reader: one unchanged Skill card at a time, fitted to the viewport.
document.addEventListener("DOMContentLoaded", () => {
  const deck = document.querySelector(".deck");
  const cards = deck ? [...deck.querySelectorAll(":scope > .card")] : [];
  if (!deck || !cards.length) return;
  const body = document.body;
  const toolbar = document.createElement("header");
  toolbar.className = "reader-toolbar";
  const back = document.createElement("a");
  back.className = "reader-back";
  back.href = body.dataset.readerBack || "../../../examples/index.html";
  back.textContent = "‹ 返回图集";
  const name = document.createElement("span");
  name.className = "reader-name";
  name.textContent = document.title || "Math Notes";
  const zip = document.createElement("a");
  zip.className = "reader-zip";
  zip.href = body.dataset.readerZip || "images.zip";
  zip.download = "math-notes-images.zip";
  zip.textContent = document.querySelector('meta[name="reading-edition"][content="revised"]')
    ? "下载原版 PNG ↧" : "下载全部 PNG ↧";
  toolbar.append(back, name, zip);
  const controls = document.createElement("nav");
  controls.className = "reader-controls";
  controls.setAttribute("aria-label", "Math Notes 翻页导航");
  const prev = document.createElement("button");
  const next = document.createElement("button");
  prev.type = next.type = "button";
  prev.className = "reader-button reader-prev";
  next.className = "reader-button reader-next";
  prev.textContent = "← 上一页";
  next.textContent = "下一页 →";
  prev.setAttribute("aria-label", "上一页");
  next.setAttribute("aria-label", "下一页");
  prev.setAttribute("aria-keyshortcuts", "ArrowLeft");
  next.setAttribute("aria-keyshortcuts", "ArrowRight");
  const counter = document.createElement("span");
  counter.className = "reader-counter";
  counter.setAttribute("aria-live", "polite");
  controls.append(prev, counter, next);
  body.insertBefore(toolbar, deck);
  body.append(controls);
  deck.classList.add("reader-deck");
  body.classList.add("reader-ready");
  let current = Number(new URLSearchParams(location.search).get("page")) - 1;
  if (!Number.isInteger(current) || current < 0 || current >= cards.length) current = 0;
  function show(index, updateUrl = true) {
    current = Math.max(0, Math.min(cards.length - 1, index));
    cards.forEach((card, i) => {
      card.hidden = i !== current;
      card.setAttribute("aria-hidden", String(i !== current));
    });
    prev.disabled = current === 0;
    next.disabled = current === cards.length - 1;
    counter.textContent = String(current + 1) + " / " + String(cards.length);
    if (updateUrl) {
      const url = new URL(location.href);
      if (current === 0) url.searchParams.delete("page");
      else url.searchParams.set("page", String(current + 1));
      history.replaceState(null, "", url);
    }
  }
  function fit() {
    const vh = window.visualViewport?.height || window.innerHeight;
    const vw = window.visualViewport?.width || window.innerWidth;
    const reserved = toolbar.getBoundingClientRect().height +
      controls.getBoundingClientRect().height + 38;
    const margin = vw >= 700 ? 132 : 24;
    const scale = Math.max(0.10, Math.min(0.80, (vw - margin) / 1080,
                                          (vh - reserved) / 1440));
    deck.style.setProperty("--reader-scale", String(scale));
    deck.style.setProperty("--reader-width", String(Math.round(1080 * scale)) + "px");
    deck.style.setProperty("--reader-height", String(Math.round(1440 * scale)) + "px");
  }
  prev.addEventListener("click", () => show(current - 1));
  next.addEventListener("click", () => show(current + 1));
  document.addEventListener("keydown", e => {
    if (e.altKey || e.ctrlKey || e.metaKey || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
    if (e.key === "ArrowLeft") { e.preventDefault(); show(current - 1); }
    if (e.key === "ArrowRight") { e.preventDefault(); show(current + 1); }
    if (e.key === "Home") { e.preventDefault(); show(0); }
    if (e.key === "End") { e.preventDefault(); show(cards.length - 1); }
  });
  let touchX = null;
  deck.addEventListener("touchstart", e => {
    if (e.touches.length === 1) touchX = e.touches[0].clientX;
  }, {passive:true});
  deck.addEventListener("touchend", e => {
    if (touchX === null || !e.changedTouches.length) return;
    const change = e.changedTouches[0].clientX - touchX;
    touchX = null;
    if (Math.abs(change) > 55) show(current + (change < 0 ? 1 : -1));
  }, {passive:true});
  window.addEventListener("resize", fit);
  if (window.visualViewport) window.visualViewport.addEventListener("resize", fit);
  window.addEventListener("popstate", () => {
    const value = Number(new URLSearchParams(location.search).get("page")) - 1;
    show(Number.isInteger(value) ? value : 0, false);
  });
  show(current, false);
  fit();
});
