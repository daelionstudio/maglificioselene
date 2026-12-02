"use strict";
const menuButton = document.querySelector(".menu-toggle");
const navigation = document.querySelector("#navigation");
function closeMenu() {
  menuButton?.setAttribute("aria-expanded", "false");
  navigation?.classList.remove("is-open");
}
menuButton?.addEventListener("click", () => {
  const open = menuButton.getAttribute("aria-expanded") !== "true";
  menuButton.setAttribute("aria-expanded", String(open));
  navigation.classList.toggle("is-open", open);
});
navigation
  ?.querySelectorAll("a")
  .forEach((link) => link.addEventListener("click", closeMenu));
document.addEventListener("keydown", (event) => {
  if (
    event.key === "Escape" &&
    menuButton?.getAttribute("aria-expanded") === "true"
  ) {
    closeMenu();
    menuButton.focus();
  }
});
document.addEventListener("click", (event) => {
  if (
    navigation?.classList.contains("is-open") &&
    !event.target.closest(".header")
  )
    closeMenu();
});
window.matchMedia("(min-width: 801px)").addEventListener("change", (event) => {
  if (event.matches) closeMenu();
});

// Native details keep every stage available without JavaScript.
const stages = document.querySelectorAll(".process details");
stages.forEach((stage) =>
  stage.addEventListener("toggle", () => {
    if (stage.open)
      stages.forEach((other) => {
        if (other !== stage) other.open = false;
      });
  }),
);

const dialog = document.querySelector(".lightbox");
let lastImageButton;
document.querySelectorAll(".gallery-item").forEach((button) => {
  button.addEventListener("click", () => {
    if (!dialog || typeof dialog.showModal !== "function") {
      window.open(button.dataset.image, "_blank", "noopener");
      return;
    }
    lastImageButton = button;
    dialog.querySelector("img").src = button.dataset.image;
    dialog.querySelector("img").alt = button.querySelector("img").alt;
    dialog.querySelector("#lightbox-caption").textContent =
      button.dataset.caption;
    dialog.showModal();
    document.body.classList.add("modal-open");
  });
});
dialog
  ?.querySelector(".lightbox-close")
  .addEventListener("click", () => dialog.close());
dialog?.addEventListener("click", (event) => {
  const bounds = dialog.getBoundingClientRect();
  if (
    event.clientX < bounds.left ||
    event.clientX > bounds.right ||
    event.clientY < bounds.top ||
    event.clientY > bounds.bottom
  )
    dialog.close();
});
dialog?.addEventListener("close", () => {
  document.body.classList.remove("modal-open");
  lastImageButton?.focus({ preventScroll: true });
});

const year = document.querySelector("#current-year");
if (year) year.textContent = new Date().getFullYear();
