// Big buttons and a search box on top of the checkbox list, which stays the form data.
// Searching happens in the browser, so nothing typed here is sent anywhere.
(() => {
  const list = document.getElementById("all-symptoms");
  const search = document.getElementById("search");
  const suggestions = document.getElementById("suggestions");
  const chips = document.getElementById("chips");
  const pills = [...document.querySelectorAll(".pill")];
  const boxes = [...list.querySelectorAll("input")];
  const showAll = document.getElementById("show-all");
  const field = document.getElementById("field");
  const quickTitle = document.getElementById("quick-title");
  const byTag = new Map(boxes.map((box) => [box.value, box]));

  const button = (text, className, onClick) => {
    const element = document.createElement("button");
    element.type = "button";
    element.className = className;
    element.textContent = text;
    element.addEventListener("click", onClick);
    return element;
  };

  const set = (box, checked) => {
    box.checked = checked;
    render();
  };

  // 0: a name starts with the query, 1: a word in a name does, 2: anywhere, -1: no match.
  const rank = (box, query) => {
    const names = box.dataset.search.split("|");
    if (names.some((name) => name.startsWith(query))) return 0;
    if (names.some((name) => name.includes(" " + query))) return 1;
    return names.some((name) => name.includes(query)) ? 2 : -1;
  };

  const matches = () => {
    const query = search.value.trim().toLowerCase();
    if (!query) return [];
    return boxes
      .filter((box) => !box.checked)
      .map((box) => [rank(box, query), box])
      .filter(([score]) => score >= 0)
      .sort((a, b) => a[0] - b[0])
      .slice(0, 6)
      .map(([, box]) => box);
  };

  const suggest = () => {
    const found = matches();
    suggestions.replaceChildren(...found.map((box) => {
      const item = document.createElement("li");
      item.append(button(box.dataset.label, "suggestion", () => pick(box)));
      return item;
    }));
    if (search.value.trim() && !found.length) {
      const item = document.createElement("li");
      item.className = "empty";
      item.textContent = "Not found. Write it in your own words below.";
      suggestions.append(item);
    }
  };

  const pick = (box) => {
    search.value = "";
    set(box, true);
    search.focus();
  };

  // Chosen symptoms sit inside the search box, each with a cross to remove it.
  const render = () => {
    const selected = boxes.filter((box) => box.checked);
    chips.replaceChildren(...selected.map((box) => {
      const chip = button(box.dataset.label, "chip", () => {
        set(box, false);
        search.focus();
      });
      chip.setAttribute("aria-label", "Remove " + box.dataset.label);
      return chip;
    }));
    search.placeholder = selected.length ? "Add more symptoms" : "Type a symptom, like fever";
    pills.forEach((pill) => { pill.hidden = byTag.get(pill.dataset.tag).checked; });
    quickTitle.hidden = pills.every((pill) => pill.hidden);
    suggest();
  };

  pills.forEach((pill) => pill.addEventListener("click", () => set(byTag.get(pill.dataset.tag), true)));
  field.addEventListener("click", (event) => { if (event.target === field) search.focus(); });
  search.addEventListener("input", suggest);
  search.addEventListener("focus", suggest);
  // Close the overlay on Escape, or when attention moves away from the search box.
  const close = () => suggestions.replaceChildren();
  const combo = document.getElementById("combo");
  combo.addEventListener("keydown", (event) => { if (event.key === "Escape") close(); });
  combo.addEventListener("focusout", (event) => { if (!combo.contains(event.relatedTarget)) close(); });
  suggestions.addEventListener("mousedown", (event) => event.preventDefault());  // keep focus while choosing
  document.addEventListener("pointerdown", (event) => { if (!combo.contains(event.target)) close(); });
  search.addEventListener("keydown", (event) => {
    if (event.key === "Backspace" && !search.value) {  // removes the last pill, as in an address field
      const last = boxes.filter((box) => box.checked).at(-1);
      if (last) set(last, false);
    }
    if (event.key !== "Enter") return;
    event.preventDefault();  // Enter adds the first suggestion instead of submitting.
    const [first] = matches();
    if (first) pick(first);
  });

  boxes.forEach((box) => box.addEventListener("change", render));
  showAll.addEventListener("click", () => {
    list.hidden = !list.hidden;
    showAll.setAttribute("aria-expanded", String(!list.hidden));
    showAll.textContent = list.hidden ? "Show all symptoms" : "Hide all symptoms";
  });

  // Alphabetical, so a symptom is easy to find by eye.
  list.append(...boxes.map((box) => box.parentElement).sort((a, b) => a.textContent.trim().localeCompare(b.textContent.trim())));

  list.hidden = true;
  document.getElementById("search-box").hidden = false;
  render();
})();
