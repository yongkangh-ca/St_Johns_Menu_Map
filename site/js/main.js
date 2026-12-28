// Starts the page: loads the data, and decides which ones the list and the map show.

import { setUpMap, showOnlyOnMap, showPlacesOnMap, openOnMap } from "./map_view.js";
import { createCard } from "./place_card.js";

const SEARCH_WAIT_MS = 400;
// The same width as for phones in css/site.css
const PHONE_SCREEN = "(max-width: 860px)";

// Each entry has the place, its card in the list, and its text for the search. They are made once,
// because making them again for every letter is slow on a phone.
let entries = [];
// One checkbox for each kind of place
let categoryBoxes = [];
// One for each kind of food: its checkbox, and the number beside it
let foodChoices = [];
let searchTimer = 0;

const searchBox = document.getElementById("search-box");
const allCategoriesBox = document.getElementById("all-categories");
const foodPart = document.getElementById("food-choices");
const foodSummary = document.getElementById("food-summary");
const clearFoodButton = document.getElementById("clear-food");
const listTitle = document.getElementById("list-title");
const results = document.getElementById("results");

async function start() {
  let mapSettings, places, choices;
  try {
    [mapSettings, places, choices] = await Promise.all([
      loadData("data/map/map.json"),
      loadData("data/restaurants/places.json"),
      loadData("data/restaurants/categories.json"),
    ]);
  } catch {
    listTitle.textContent = "Cannot load the places. Check your internet and load the page again.";
    return;
  }
  setUpMap(mapSettings, places);
  entries = places.map(createEntry);
  searchBox.addEventListener("input", search);
  allCategoriesBox.addEventListener("change", chooseAllCategories);
  categoryBoxes = choices.categories.map(createCategoryBox);
  foodChoices = choices.foodCategories.map(createFoodChoice);
  clearFoodButton.addEventListener("click", clearFood);
  // A phone has little space, so there the visitor opens this part
  foodPart.open = !window.matchMedia(PHONE_SCREEN).matches;
  // After a reload, some browsers remember that "All" was not ticked
  allCategoriesBox.checked = true;
  chooseAllCategories();
}

async function loadData(address) {
  const response = await fetch(address);
  if (!response.ok) throw new Error(response.statusText);
  return response.json();
}

function createEntry(place) {
  return {
    place,
    card: createCard(place, () => openOnMap(place.id)),
    searchText: simplify(`${place.name} ${place.description} ${place.address}`),
  };
}

function createBox(id, onChange) {
  const box = document.createElement("input");
  box.type = "checkbox";
  box.value = id;
  box.addEventListener("change", onChange);
  return box;
}

function createCategoryBox(category) {
  const box = createBox(category.id, chooseCategories);
  const label = document.createElement("label");
  // css/site.css gives each category its colour
  label.dataset.category = category.id;
  label.append(box, category.label);
  document.getElementById("category-choices").append(label);
  return box;
}

function createFoodChoice(food) {
  const box = createBox(food.id, showMatches);
  const count = document.createElement("span");
  count.className = "food-count";
  const label = document.createElement("label");
  label.append(box, food.label, count);
  document.getElementById("food-boxes").append(label);
  return { id: food.id, label: food.label, box, count };
}

function clearFood() {
  for (const choice of foodChoices) choice.box.checked = false;
  showMatches();
}

function chooseAllCategories() {
  for (const box of categoryBoxes) box.checked = allCategoriesBox.checked;
  chooseCategories();
}

function chooseCategories() {
  const tickedCount = categoryBoxes.filter((box) => box.checked).length;
  allCategoriesBox.checked = tickedCount === categoryBoxes.length;
  // Shows a dash in the box: some kinds are ticked, but not all
  allCategoriesBox.indeterminate = tickedCount > 0 && !allCategoriesBox.checked;
  showMatches();
}

function search() {
  showMatches();
  clearTimeout(searchTimer);
  if (!searchBox.value.trim()) return;
  // Wait until the visitor stops typing, so the map does not jump with every letter
  searchTimer = setTimeout(() => showPlacesOnMap(findMatches().map((entry) => entry.place)), SEARCH_WAIT_MS);
}

// The list shows every match, also the ones outside the part of the map on the screen
function showMatches() {
  const matches = findMatches();
  showFoodChoices();
  showOnlyOnMap(new Set(matches.map((entry) => entry.place.id)));
  results.replaceChildren(...matches.map((entry) => entry.card));
  listTitle.textContent = describeList(matches.length);
}

// The numbers follow the other choices: with only cafes ticked, "Pizza" counts the cafes with pizza
function showFoodChoices() {
  const placesOfAnyFood = findPlacesOfAnyFood();
  for (const choice of foodChoices) {
    choice.count.textContent = placesOfAnyFood.filter((entry) => entry.place.foodCategories.includes(choice.id)).length;
  }
  const chosenLabels = findChosenFood().map((choice) => choice.label);
  foodSummary.textContent = chosenLabels.join(", ") || "everything";
  clearFoodButton.hidden = chosenLabels.length === 0;
}

function findChosenFood() {
  return foodChoices.filter((choice) => choice.box.checked);
}

function describeList(matchCount) {
  if (!categoryBoxes.some((box) => box.checked)) return "Nothing is ticked. Tick a kind of place to see it.";
  if (matchCount === 0) return "No place found. Try another word, or tick more boxes.";
  return matchCount === 1 ? "1 place" : `${matchCount} places`;
}

// No food ticked means every food, so one tick is enough to see only pizza
function findMatches() {
  const chosenFoodIds = findChosenFood().map((choice) => choice.id);
  const placesOfAnyFood = findPlacesOfAnyFood();
  if (chosenFoodIds.length === 0) return placesOfAnyFood;
  return placesOfAnyFood.filter((entry) => entry.place.foodCategories.some((id) => chosenFoodIds.includes(id)));
}

function findPlacesOfAnyFood() {
  const chosenCategories = new Set(categoryBoxes.filter((box) => box.checked).map((box) => box.value));
  const searchWords = simplify(searchBox.value).split(" ").filter(Boolean);
  return entries.filter(
    ({ place, searchText }) => chosenCategories.has(place.category) && hasWords(searchText, searchWords),
  );
}

function hasWords(searchText, searchWords) {
  // "yellowbelly" must also find "Yellow Belly"
  return searchWords.every((word) => searchText.includes(word))
    || searchText.replaceAll(" ", "").includes(searchWords.join(""));
}

// Makes different ways to write a name the same: "Caf\u00e9" and "cafe", "Fish & Chips" and "fish and
// chips", "Erin's" and "erins", "No.4", "#4" and "number 4"
function simplify(text) {
  return text
    .normalize("NFD")
    .toLowerCase()
    .replace(/\s&\s/g, " and ")
    .replace(/[\u0300-\u036f'\u2019&]/g, "")
    .replace(/(\bnumber|\bno\b\.?|#)\s*(?=\d)/g, "no")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
}

start();
