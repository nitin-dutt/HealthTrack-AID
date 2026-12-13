// Shows "please check this is right" next to the button, without reloading the page.
// Without JavaScript, or if the request fails, the form posts as usual and the server shows it.
(() => {
  const form = document.getElementById("symptom-form");
  const slot = document.getElementById("notice-slot");
  const button = form.querySelector("button[type=submit]");
  const description = document.getElementById("description");
  const boxes = [...form.querySelectorAll("#all-symptoms input")];

  const paragraph = (text, strongPrefix) => {
    const element = document.createElement("p");
    if (strongPrefix) {
      const strong = document.createElement("strong");
      strong.textContent = strongPrefix + " ";
      element.append(strong);
    }
    element.append(text);
    return element;
  };

  const banner = (kind, title, lines = []) => {
    const element = document.createElement("div");
    element.className = "banner " + kind;
    element.setAttribute("role", kind === "info" ? "status" : "alert");
    const strong = document.createElement("strong");
    strong.textContent = title;
    element.append(strong, ...lines);
    return element;
  };

  const call = (number) => {
    const link = document.createElement("a");
    link.className = "button danger";
    link.href = "tel:" + number;
    link.textContent = "Call " + number;
    return link;
  };

  // Crisis and urgent warnings, shown above whatever else there is to say.
  const alarms = ({ urgent = [], crisis = false }) => {
    const banners = [];
    if (crisis) banners.push(banner("urgent", form.dataset.crisisMessage, [call("14416")]));
    if (urgent.length) {
      const because = paragraph(`Because you reported: ${urgent.join(", ")}.`);
      banners.push(banner("urgent", form.dataset.urgentMessage, [because, call("112")]));
    }
    return banners;
  };

  const show = (...banners) => {
    slot.replaceChildren(...banners);
    banners[0]?.scrollIntoView({ block: "nearest" });
  };

  const setConfirmed = (confirmed) => {
    form.action = confirmed ? "/predict" : "/extract";
    button.textContent = confirmed ? "Yes, show results" : "Show results";
  };

  const names = (tags) => tags.map((tag) => tag.label).join(", ");

  const confirmSymptoms = (found) => {
    found.detected.forEach((tag) => {
      const box = boxes.find((candidate) => candidate.value === tag.tag);
      if (box && !box.checked) {
        box.checked = true;
        box.dispatchEvent(new Event("change"));
      }
    });
    const lines = [paragraph(found.detected.length
      ? `From your words we picked: ${names(found.detected)}. Tap the cross on any wrong one to remove it.`
      : "We did not find any more symptoms in your words.")];
    if (found.guessed.length) lines.push(paragraph(names(found.guessed) + ".", "We are not sure about these, please check:"));
    if (found.negated.length) lines.push(paragraph(`Not added because you said you do not have it: ${names(found.negated)}.`));
    show(...alarms(found), banner("info", "Please check this is right", lines));
    setConfirmed(true);
  };

  // Changing the words means they need checking again.
  description.addEventListener("input", () => {
    if (form.getAttribute("action") !== "/predict") return;
    slot.replaceChildren();
    setConfirmed(false);
  });

  form.addEventListener("submit", async (event) => {
    if (form.getAttribute("action") === "/predict") return;  // already checked
    const text = description.value.trim();
    const chosen = boxes.some((box) => box.checked);
    if (!text) {
      if (chosen || !form.dataset.emptyMessage) return;  // nothing to check, or let the server answer
      event.preventDefault();
      show(banner("error", form.dataset.emptyMessage));
      return;
    }
    event.preventDefault();
    button.disabled = true;
    try {
      const response = await fetch("/api/v1/extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      const body = await response.json();
      if (response.ok) confirmSymptoms(body);
      else if (body.code === "unrecognised" && chosen) confirmSymptoms({ ...body, detected: [], guessed: [], negated: [] });
      else if (body.code === "unrecognised" && body.crisis) show(...alarms(body));  // no generic error under it
      else if (body.message) {
        show(...alarms(body), banner("error", body.message, body.hint ? [paragraph(body.hint)] : []));
      }
      else form.submit();
    } catch {
      form.submit();
    } finally {
      button.disabled = false;
    }
  });
})();
