// Display size: small, medium (default) or large. Only this preference is remembered, on this device.
(() => {
  const SIZES = ["small", "medium", "large"];
  const read = () => {
    try { return localStorage.getItem("size"); } catch { return null; }
  };
  const apply = (size) => {
    document.documentElement.dataset.size = size;
    document.querySelectorAll("[data-set-size]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.setSize === size));
    });
  };
  const saved = read();
  apply(SIZES.includes(saved) ? saved : "medium");  // before first paint, so nothing jumps

  document.addEventListener("DOMContentLoaded", () => {
    const control = document.getElementById("size-control");
    control.hidden = false;
    control.addEventListener("click", (event) => {
      const size = event.target.closest("[data-set-size]")?.dataset.setSize;
      if (!size) return;
      apply(size);
      try { localStorage.setItem("size", size); } catch { /* private window: keep it for this page only */ }
    });
    apply(document.documentElement.dataset.size);
  });
})();
