// Small helpers to build parts of the page.
// Menu text comes from other websites, so it is only ever added as plain text, never as HTML.

export function createElement(tagName, { className, text, ...attributes } = {}, children = []) {
  const element = document.createElement(tagName);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith("on")) {
      element.addEventListener(name.slice(2), value);
    } else {
      element.setAttribute(name, value);
    }
  }
  element.append(...children.filter(Boolean));
  return element;
}

export function createExternalLink(text, address) {
  return createElement("a", { text, href: address, target: "_blank", rel: "noopener" });
}

// A picture that removes its frame when it cannot be loaded, so no broken picture is left
export function createPictureButton(address, description, className) {
  const picture = createElement("img", {
    src: address,
    alt: description,
    loading: "lazy",
    // Some restaurants refuse pictures to other websites when they see their address
    referrerpolicy: "no-referrer",
  });
  const button = createElement(
    "button",
    { type: "button", className, onclick: () => showLargePicture(address, description) },
    [picture],
  );
  picture.addEventListener("error", () => button.remove());
  return button;
}

function showLargePicture(address, description) {
  document.getElementById("large-picture").src = address;
  document.getElementById("large-picture").alt = description;
  document.getElementById("picture-caption").textContent = description;
  document.getElementById("picture-viewer").showModal();
}

export function setUpPictureViewer() {
  const viewer = document.getElementById("picture-viewer");
  document.getElementById("close-picture").addEventListener("click", () => viewer.close());
  // A click on the dark area around the picture counts as a click on the dialog itself
  viewer.addEventListener("click", (event) => {
    if (event.target === viewer) viewer.close();
  });
}

export function formatDollars(price) {
  return Number.isInteger(price) ? `$${price}` : `$${price.toFixed(2)}`;
}

export function countWithWord(count, word) {
  return `${count} ${word}${count === 1 ? "" : "s"}`;
}
