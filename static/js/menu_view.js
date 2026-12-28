// One place: its address and hours, and its full menu if we can read it.

import { countWithWord, createElement, createExternalLink, createPictureButton } from "./page_elements.js";
import { describeKind, describeOpeningHours } from "./place_facts.js";

const MILLISECONDS_PER_MINUTE = 60 * 1000;

export function showPlace({ place, menu, menuError, isReading, closePlace, readAgain }) {
  const view = document.getElementById("menu-view");
  view.replaceChildren(
    createHeader(place, menu, closePlace),
    ...(place.menuId ? createMenu(menu, menuError, isReading, readAgain) : [createNoMenuNote(place)]),
  );
}

export function scrollToDish(dishName) {
  const rows = [...document.querySelectorAll("#menu-view .dish")];
  const row = rows.find((candidate) => candidate.dataset.dishName === dishName);
  if (!row) return;
  row.scrollIntoView({ block: "center" });
  row.classList.add("is-found");
}

function createHeader(place, menu, closePlace) {
  const position = `${place.latitude},${place.longitude}`;
  return createElement("header", { className: "menu-header" }, [
    createElement("button", { type: "button", className: "back-button", text: "\u2190 All places", onclick: closePlace }),
    createElement("h2", { text: place.name }),
    createElement("p", { className: "quiet", text: [describeKind(place), place.address].filter(Boolean).join(", ") }),
    ...describeOpeningHours(place.openingHours).map((line) => createElement("p", { className: "quiet", text: line })),
    createElement("p", { className: "menu-links" }, [
      place.website && createExternalLink("Website", place.website),
      menu && createExternalLink("Menu source", menu.menuUrl),
      createExternalLink("Directions", `https://www.google.com/maps/dir/?api=1&destination=${position}`),
      place.phone && createElement("a", { text: place.phone, href: `tel:${place.phone.replace(/[^+\d]/g, "")}` }),
    ]),
  ]);
}

function createNoMenuNote(place) {
  const search = `${place.name} ${place.address} St. John's NL menu`;
  return createElement("p", { className: "empty-note" }, [
    "We cannot read a menu for this place. ",
    createExternalLink("Search the web for its menu", `https://www.google.com/search?q=${encodeURIComponent(search)}`),
    ".",
  ]);
}

function createMenu(menu, menuError, isReading, readAgain) {
  const freshness = createElement("div", { className: "freshness" }, [
    createElement("span", { className: menu?.isOld ? "is-error" : "quiet", text: describeFreshness(menu, isReading) }),
    createElement("button", { type: "button", id: "read-again", text: "Read again", onclick: readAgain, ...(isReading && { disabled: "" }) }),
  ]);
  if (menuError) return [freshness, createErrorNote(menuError)];
  if (!menu) return [freshness];
  const sectionBoxes = menu.sections.map(createSection);
  return [
    freshness,
    menu.note && createElement("p", { className: "quiet menu-note", text: menu.note }),
    createSectionLinks(menu.sections, sectionBoxes),
    ...sectionBoxes,
  ].filter(Boolean);
}

// The menu page may still open for the visitor, even when our server cannot read it
function createErrorNote(menuError) {
  return createElement("p", { className: "empty-note" }, [
    `${menuError.message} `,
    menuError.menuUrl && createExternalLink("Open the menu page", menuError.menuUrl),
  ]);
}

function describeFreshness(menu, isReading) {
  if (isReading) return "Reading the menu now...";
  if (!menu) return "";
  const ageInMinutes = Math.floor((Date.now() - new Date(menu.readAt)) / MILLISECONDS_PER_MINUTE);
  const age = ageInMinutes < 1 ? "just now" : `${countWithWord(ageInMinutes, "minute")} ago`;
  if (menu.isOld) return `The website does not answer. This menu was read ${age}.`;
  return `Read from the restaurant's website ${age}`;
}

function createSectionLinks(sections, sectionBoxes) {
  if (sections.length < 2) return null;
  return createElement(
    "nav",
    { className: "section-links", "aria-label": "Parts of the menu" },
    sections.map((section, index) =>
      createElement("button", {
        type: "button",
        text: section.name,
        onclick: () => sectionBoxes[index].scrollIntoView({ block: "start" }),
      }),
    ),
  );
}

function createSection(section) {
  const badges = [
    section.isSpecial && createElement("span", { className: "badge is-special", text: "Special" }),
    section.servedWhen && createElement("span", { className: "badge", text: section.servedWhen }),
    !section.isServedNow && createElement("span", { className: "badge is-closed", text: "Not served now" }),
  ];
  return createElement("section", { className: section.isServedNow ? "menu-section" : "menu-section is-not-now" }, [
    createElement("h3", {}, [createElement("span", { text: section.name }), ...badges]),
    section.photoUrls.length > 0 &&
      createElement(
        "div",
        { className: "photo-strip" },
        section.photoUrls.map((address) => createPictureButton(address, "Food photo from the restaurant's website", "strip-photo")),
      ),
    ...section.menuPictureUrls.map((address) => createPictureButton(address, "The restaurant's printed menu", "menu-picture")),
    section.documents.length > 0 &&
      createElement("ul", { className: "documents" }, section.documents.map((menuFile) =>
        createElement("li", {}, [createExternalLink(`${menuFile.title} (PDF)`, menuFile.url)]),
      )),
    section.dishes.length > 0 && createElement("ul", { className: "dishes" }, section.dishes.map(createDish)),
  ]);
}

function createDish(dish) {
  return createElement("li", { className: dish.isSoldOut ? "dish is-sold-out" : "dish", "data-dish-name": dish.name }, [
    createElement("div", { className: "dish-text" }, [
      createElement("strong", { text: dish.name }),
      dish.description && createElement("p", { className: "quiet", text: dish.description }),
      (dish.priceText || dish.isSoldOut) && createElement("p", { className: "price" }, [
        dish.priceText,
        dish.isSoldOut && createElement("span", { className: "badge is-closed", text: "Sold out" }),
      ]),
    ]),
    dish.imageUrl && createPictureButton(dish.imageUrl, dish.name, "dish-photo"),
  ]);
}
