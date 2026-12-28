// Decides which places and dishes match the search box and the filters.
// No page elements here, so the rules can be read on their own.

import { describeKind } from "./place_facts.js";

// Returns [{ place, dishes }]. `dishes` are the dishes that match the search; it is empty when
// the place itself matches, or when nobody searches for a dish.
export function findMatches(places, menusById, filters) {
  const searchWords = splitIntoWords(filters.searchText);
  const isAboutDishes = searchWords.length > 0 || filters.onlyToday;
  const menusWithDishesShown = new Set();
  const matches = [];
  for (const place of places) {
    if (filters.group && place.group !== filters.group) continue;
    if (filters.onlyWithMenu && !place.menuId) continue;

    const isPlaceMatch = hasAllWords(`${place.name} ${describeKind(place)} ${place.address}`, searchWords);
    if (!isAboutDishes || (isPlaceMatch && !filters.onlyToday)) {
      matches.push({ place, dishes: [] });
      continue;
    }
    const dishes = findDishes(menusById.get(place.menuId), isPlaceMatch ? [] : searchWords, filters.onlyToday);
    if (dishes.length === 0) continue;
    // All branches of a chain match, but the same dishes are listed only once
    matches.push({ place, dishes: menusWithDishesShown.has(place.menuId) ? [] : dishes });
    menusWithDishesShown.add(place.menuId);
  }
  return matches;
}

function findDishes(menu, searchWords, onlyToday) {
  return (menu?.sections ?? []).flatMap((section) =>
    section.dishes.filter(
      (dish) => (!onlyToday || dish.isToday) && hasAllWords(`${dish.name} ${section.name}`, searchWords),
    ),
  );
}

function hasAllWords(text, searchWords) {
  const simpleText = simplify(text);
  return searchWords.every((word) => simpleText.includes(word));
}

function splitIntoWords(text) {
  return simplify(text).split(/\s+/).filter(Boolean);
}

// Removes accents, so people can search without special letters
function simplify(text) {
  return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

// The best-looking picture for the list and the map: a dish of today if there is one
export function findFirstPhoto(menu) {
  for (const section of menu?.sections ?? []) {
    if (section.photoUrls.length > 0) return section.photoUrls[0];
    const dishWithPhoto = section.dishes.find((dish) => dish.imageUrl);
    if (dishWithPhoto) return dishWithPhoto.imageUrl;
  }
  return "";
}
