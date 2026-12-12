// Search box, pills and chips on top of the checkbox list, which stays the form data.
// Searching happens in the browser, so nothing typed here is sent anywhere.
(() => {
  const list = document.getElementById("all-symptoms");
  const search = document.getElementById("search");
  const suggestions = document.getElementById("suggestions");
  const chips = document.getElementById("chips");
  const pills = [...document.querySelectorAll(".pill")];
  const boxes = [...list.querySelectorAll("input")];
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
      item.textContent = "No matching symptom. You can describe it in the box below.";
      suggestions.append(item);
    }
  };

  const pick = (box) => {
    search.value = "";
    set(box, true);
    search.focus();
  };

  const render = () => {
    const selected = boxes.filter((box) => box.checked);
    chips.replaceChildren(...selected.map((box) => {
      const chip = button(box.dataset.label + " \u00d7", "chip", () => set(box, false));
      chip.setAttribute("aria-label", "Remove " + box.dataset.label);
      return chip;
    }));
    if (!selected.length) chips.textContent = "Nothing selected yet.";
    pills.forEach((pill) => pill.setAttribute("aria-pressed", byTag.get(pill.dataset.tag).checked));
    suggest();
  };

  pills.forEach((pill) => pill.addEventListener("click", () => {
    const box = byTag.get(pill.dataset.tag);
    set(box, !box.checked);
  }));
  search.addEventListener("input", suggest);
  search.addEventListener("keydown", (event) => {
    if (event.key !== "Enter") return;
    event.preventDefault();  // Enter adds the first suggestion instead of submitting.
    const [first] = matches();
    if (first) pick(first);
  });

  list.hidden = true;
  document.getElementById("search-box").hidden = false;
  render();
})();
