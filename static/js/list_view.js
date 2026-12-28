// The list on the left: all restaurants, or the ones that match the search, with their dishes.

import { hasAnyFilter } from "./dish_search.js";
import { createElement, formatDollars } from "./page_elements.js";

const MOST_DISHES_SHOWN_PER_RESTAURANT = 6;

// openRestaurant(restaurantId, dishName) opens a menu, and scrolls to the dish if there is one
export function showList({ matches, menusById, errorsById, filters, openRestaurant }) {
  const results = document.getElementById("results");
  if (matches.length === 0) {
    results.replaceChildren(
      createElement("p", { className: "empty-note", text: "Nothing matches. Try another word or a higher price." }),
    );
    return;
  }
  results.replaceChildren(
    ...matches.map(({ restaurant, dishes }) =>
      createCard(restaurant, menusById.get(restaurant.id), errorsById.get(restaurant.id), dishes, filters, openRestaurant),
    ),
  );
}

function createCard(restaurant, menu, errorText, matchingDishes, filters, openRestaurant) {
  const photoAddress = menu && findFirstPhoto(menu);
  const photo = photoAddress
    ? createElement("img", { src: photoAddress, alt: "", loading: "lazy", referrerpolicy: "no-referrer" })
    : createElement("span", { className: "no-photo", text: restaurant.name[0] });
  photo.addEventListener("error", () => photo.remove());

  const heading = createElement(
    "button",
    { type: "button", className: "card-main", onclick: () => openRestaurant(restaurant.id) },
    [
      createElement("span", { className: "card-photo" }, [photo]),
      createElement("span", { className: "card-text" }, [
        createElement("strong", { text: restaurant.name }),
        createElement("span", { className: "quiet", text: `${restaurant.kindOfFood}, ${restaurant.address}` }),
        createElement("span", { className: errorText ? "card-status is-error" : "card-status", text: describeStatus(menu, errorText) }),
      ]),
      menu?.typicalPrice &&
        createElement("span", { className: "card-price", title: "Middle price of a meal-sized dish" }, [
          createElement("strong", { text: formatDollars(Math.round(menu.typicalPrice)) }),
          createElement("span", { className: "quiet", text: "typical" }),
        ]),
    ],
  );
  return createElement("article", { className: "card" }, [
    heading,
    hasAnyFilter(filters) && matchingDishes.length > 0 && createDishLines(restaurant, matchingDishes, openRestaurant),
  ]);
}

function describeStatus(menu, errorText) {
  if (errorText) return errorText;
  if (!menu) return "Reading the menu...";
  const dishes = menu.sections.flatMap((section) => section.dishes);
  if (dishes.length === 0) return "Menu as pictures";
  const todayCount = dishes.filter((dish) => dish.isToday).length;
  const total = `${dishes.length} dishes`;
  return todayCount ? `${total}, ${todayCount} on special or lunch today` : total;
}

function createDishLines(restaurant, dishes, openRestaurant) {
  const lines = dishes.slice(0, MOST_DISHES_SHOWN_PER_RESTAURANT).map((dish) =>
    createElement("li", {}, [
      createElement(
        "button",
        { type: "button", className: "dish-line", onclick: () => openRestaurant(restaurant.id, dish.name) },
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

function findFirstPhoto(menu) {
  for (const section of menu.sections) {
    if (section.photoUrls.length > 0) return section.photoUrls[0];
    const dishWithPhoto = section.dishes.find((dish) => dish.imageUrl);
    if (dishWithPhoto) return dishWithPhoto.imageUrl;
  }
  return menu.sections[0]?.menuPictureUrls[0];
}
