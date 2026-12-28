// One restaurant's full menu: sections, dishes, prices and photos.

import { countWithWord, createElement, createExternalLink, createPictureButton } from "./page_elements.js";

const MILLISECONDS_PER_MINUTE = 60 * 1000;

export function showMenu({ restaurant, menu, errorText, isReading, closeMenu, readAgain }) {
  const view = document.getElementById("menu-view");
  view.replaceChildren(
    createHeader(restaurant, menu, isReading, closeMenu, readAgain),
    ...createBody(menu, errorText, restaurant),
  );
}

export function scrollToDish(dishName) {
  const rows = [...document.querySelectorAll("#menu-view .dish")];
  const row = rows.find((candidate) => candidate.dataset.dishName === dishName);
  if (!row) return;
  row.scrollIntoView({ block: "center" });
  row.classList.add("is-found");
}

function createHeader(restaurant, menu, isReading, closeMenu, readAgain) {
  const position = `${restaurant.latitude},${restaurant.longitude}`;
  return createElement("header", { className: "menu-header" }, [
    createElement("button", { type: "button", className: "back-button", text: "\u2190 All restaurants", onclick: closeMenu }),
    createElement("h2", { text: restaurant.name }),
    createElement("p", { className: "quiet", text: `${restaurant.kindOfFood}, ${restaurant.address}` }),
    createElement("p", { className: "menu-links" }, [
      createExternalLink("Website", restaurant.website),
      createExternalLink("Menu source", restaurant.menuUrl),
      createExternalLink("Directions", `https://www.google.com/maps/dir/?api=1&destination=${position}`),
    ]),
    createElement("div", { className: "freshness" }, [
      createElement("span", { className: menu?.isOld ? "is-error" : "quiet", text: describeFreshness(menu, isReading) }),
      createElement("button", { type: "button", id: "read-again", text: "Read again", onclick: readAgain, ...(isReading && { disabled: "" }) }),
    ]),
    restaurant.note && createElement("p", { className: "quiet", text: restaurant.note }),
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

function createBody(menu, errorText, restaurant) {
  if (errorText) {
    return [
      createElement("p", { className: "empty-note" }, [
        `${errorText} You can also open `,
        createExternalLink("the menu on their website", restaurant.menuUrl),
        ".",
      ]),
    ];
  }
  if (!menu) return [];
  const sectionBoxes = menu.sections.map(createSection);
  return [createSectionLinks(menu.sections, sectionBoxes), ...sectionBoxes];
}

function createSectionLinks(sections, sectionBoxes) {
  if (sections.length < 2) return "";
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
    section.dishes.length > 0 && createElement("ul", { className: "dishes" }, section.dishes.map(createDish)),
  ]);
}

function createDish(dish) {
  return createElement("li", { className: dish.isSoldOut ? "dish is-sold-out" : "dish", "data-dish-name": dish.name }, [
    createElement("div", { className: "dish-text" }, [
      createElement("strong", { text: dish.name }),
      dish.description && createElement("p", { className: "quiet", text: dish.description }),
      createElement("p", { className: "price" }, [
        dish.priceText || "Price depends on your choice",
        dish.isSoldOut && createElement("span", { className: "badge is-closed", text: "Sold out" }),
      ]),
    ]),
    dish.imageUrl && createPictureButton(dish.imageUrl, dish.name, "dish-photo"),
  ]);
}
