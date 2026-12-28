// Decides which dishes and restaurants match the search box and the filters.
// No page elements here, so the rules can be read and tested on their own.

export function hasAnyFilter(filters) {
  return Boolean(filters.searchText || filters.highestPrice || filters.onlyToday);
}

// Returns [{ restaurant, dishes }]. `dishes` are the matching ones; it is empty when only the
// restaurant's own name matches.
export function findMatches(restaurants, menusById, filters) {
  if (!hasAnyFilter(filters)) return restaurants.map((restaurant) => ({ restaurant, dishes: [] }));

  const searchWords = splitIntoWords(filters.searchText);
  const matches = [];
  for (const restaurant of restaurants) {
    const isNameMatch =
      searchWords.length > 0 && hasAllWords(`${restaurant.name} ${restaurant.kindOfFood}`, searchWords);
    const dishes = (menusById.get(restaurant.id)?.sections ?? [])
      .flatMap((section) => section.dishes.map((dish) => ({ ...dish, sectionName: section.name })))
      .filter((dish) => isDishMatch(dish, isNameMatch ? [] : searchWords, filters));
    const hasOnlySearchText = !filters.highestPrice && !filters.onlyToday;
    if (dishes.length > 0 || (isNameMatch && hasOnlySearchText)) {
      // For a match by name, the whole menu matches. Listing all of it would hide the others.
      matches.push({ restaurant, dishes: isNameMatch && hasOnlySearchText ? [] : dishes });
    }
  }
  return matches;
}

function isDishMatch(dish, searchWords, filters) {
  if (filters.onlyToday && !dish.isToday) return false;
  if (filters.highestPrice && !(dish.lowestPrice <= filters.highestPrice && dish.lowestPrice !== null)) return false;
  return hasAllWords(`${dish.name} ${dish.sectionName}`, searchWords);
}

function hasAllWords(text, searchWords) {
  const simpleText = simplify(text);
  return searchWords.every((word) => simpleText.includes(word));
}

function splitIntoWords(text) {
  return simplify(text).split(/\s+/).filter(Boolean);
}

// "Jalape\u00f1o" becomes "jalapeno", so people can search without special letters
function simplify(text) {
  return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}
