// The list on the left: the places in this part of the map, or everything that matches the
// search, with the dishes that match.

import { findFirstPhoto } from "./dish_search.js";
import { createElement } from "./page_elements.js";
import { describeKind, findIcon } from "./place_facts.js";

const MOST_DISHES_SHOWN_PER_PLACE = 6;

// openPlace(placeId, dishName) opens a place, and scrolls to the dish if there is one
export function showList({ matches, menusById, errorsById, emptyText, openPlace }) {
  const results = document.getElementById("results");
  if (matches.length === 0) {
    results.replaceChildren(createElement("p", { className: "empty-note", text: emptyText }));
    return;
  }
  results.replaceChildren(
    ...matches.map(({ place, dishes }) =>
      createCard(place, menusById.get(place.menuId), errorsById.has(place.menuId), dishes, openPlace),
    ),
  );
}

function createCard(place, menu, hasError, matchingDishes, openPlace) {
  const heading = createElement(
    "button",
    { type: "button", className: "card-main", onclick: () => openPlace(place.id) },
    [
      createCardPicture(place, menu),
      createElement("span", { className: "card-text" }, [
        createElement("strong", { text: place.name }),
        createElement("span", { className: "quiet", text: [describeKind(place), place.address].filter(Boolean).join(", ") }),
        place.menuId && createElement("span", { className: "card-status", text: describeMenu(menu, hasError) }),
      ]),
    ],
  );
  return createElement("article", { className: "card" }, [
    heading,
    matchingDishes.length > 0 && createDishLines(place, matchingDishes, openPlace),
  ]);
}

function createCardPicture(place, menu) {
  const frame = createElement("span", { className: "card-photo", text: findIcon(place) });
  const photoAddress = findFirstPhoto(menu) || menu?.sections[0]?.menuPictureUrls[0];
  if (photoAddress) {
    const photo = createElement("img", { src: photoAddress, alt: "", loading: "lazy", referrerpolicy: "no-referrer" });
    photo.addEventListener("error", () => { frame.textContent = findIcon(place); });
    frame.replaceChildren(photo);
  }
  return frame;
}

function describeMenu(menu, hasError) {
  if (hasError) return "Menu not available right now";
  if (!menu) return "Reading the menu...";
  const dishes = menu.sections.flatMap((section) => section.dishes);
  if (dishes.length === 0) return menu.sections[0].documents.length > 0 ? "Menu as PDF" : "Menu as pictures";
  const todayCount = dishes.filter((dish) => dish.isToday).length;
  const total = `Menu with ${dishes.length} dishes`;
  return todayCount ? `${total}, ${todayCount} on special or lunch today` : total;
}

function createDishLines(place, dishes, openPlace) {
  const lines = dishes.slice(0, MOST_DISHES_SHOWN_PER_PLACE).map((dish) =>
    createElement("li", {}, [
      createElement(
        "button",
        { type: "button", className: "dish-line", onclick: () => openPlace(place.id, dish.name) },
        [createElement("span", { text: dish.name }), createElement("span", { className: "price", text: dish.priceText })],
      ),
    ]),
  );
  const hiddenCount = dishes.length - lines.length;
  if (hiddenCount > 0) {
    lines.push(createElement("li", { className: "quiet more-note", text: `and ${hiddenCount} more on this menu` }));
  }
  return createElement("ul", { className: "dish-lines" }, lines);
}
