"use strict";

// Plain links remain the navigation mechanism. Only the short visual cover is enhanced.
(() => {
  const root = document.documentElement;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let leaving = false;
  let navigationTimer;
  let arrivalTimer;

  function resetTransition() {
    clearTimeout(navigationTimer);
    clearTimeout(arrivalTimer);
    leaving = false;
    root.classList.remove(
      "page-transition-active",
      "page-leaving",
      "page-arriving",
    );
  }

  if (root.classList.contains("page-arriving")) {
    if (reducedMotion.matches) resetTransition();
    else
      arrivalTimer = setTimeout(() => {
        root.classList.remove("page-arriving");
        root.classList.remove("page-transition-active");
      }, 380);
  }

  document.addEventListener("click", (event) => {
    if (
      event.defaultPrevented ||
      event.button !== 0 ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey ||
      reducedMotion.matches
    )
      return;
    const link =
      event.target instanceof Element ? event.target.closest("a[href]") : null;
    if (
      !link ||
      link.hasAttribute("download") ||
      (link.target && link.target !== "_self") ||
      link.hasAttribute("data-no-transition")
    )
      return;
    const destination = new URL(link.href, location.href);
    if (
      !["http:", "https:", "file:"].includes(destination.protocol) ||
      destination.origin !== location.origin
    )
      return;
    if (
      destination.pathname === location.pathname &&
      destination.search === location.search
    )
      return;
    if (
      !destination.pathname.endsWith(".html") &&
      !destination.pathname.endsWith("/") &&
      destination.pathname.split("/").pop().includes(".")
    )
      return;
    if (!document.querySelector(".page-transition")) return;

    event.preventDefault();
    if (leaving) return;
    leaving = true;
    clearTimeout(arrivalTimer);
    root.classList.remove("page-arriving");
    root.classList.add("page-transition-active", "page-leaving");
    navigationTimer = setTimeout(() => location.assign(destination.href), 750);
  });

  // Back/forward cache must never restore a page with the cover still in place.
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) resetTransition();
  });
  reducedMotion.addEventListener("change", (event) => {
    if (event.matches && !leaving) resetTransition();
  });
})();
