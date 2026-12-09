(() => {
  const sidebar = document.querySelector("#app-sidebar");
  const toggle = document.querySelector("[data-sidebar-toggle]");
  const closeButton = document.querySelector("[data-sidebar-close]");

  if (!sidebar || !toggle || !closeButton) {
    return;
  }

  const setOpen = (isOpen) => {
    sidebar.classList.toggle("is-open", isOpen);
    closeButton.classList.toggle("is-visible", isOpen);
    toggle.setAttribute("aria-expanded", String(isOpen));
  };

  toggle.addEventListener("click", () => {
    setOpen(!sidebar.classList.contains("is-open"));
  });
  closeButton.addEventListener("click", () => setOpen(false));
})();
