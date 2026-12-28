// Starts the page: loads the places, and decides which ones the list and the map show.

import { setUpMap, isInView, showOnlyOnMap, showPlacesOnMap, openOnMap } from "./map_view.js";
import { createCard } from "./place_card.js";

const SEARCH_WAIT_MS = 400;

let places = [];
let chosenGroup = "";
let searchTimer = 0;

const searchBox = document.getElementById("search-box");
const groupButtons = [...document.querySelectorAll("#group-buttons button")];
const listTitle = document.getElementById("list-title");
const results = document.getElementById("results");

async function start() {
  try {
    const response = await fetch("places.json");
    if (!response.ok) throw new Error(response.statusText);
    places = await response.json();
  } catch {
    listTitle.textContent = "Cannot load the places. Check your internet and load the page again.";
    return;
  }
  setUpMap(places, showList);
  searchBox.addEventListener("input", search);
  for (const button of groupButtons) button.addEventListener("click", () => chooseGroup(button));
  showList();
}

function chooseGroup(chosenButton) {
  chosenGroup = chosenButton.dataset.group;
  for (const button of groupButtons) button.setAttribute("aria-pressed", button === chosenButton);
  showList();
}

function search() {
  showList();
  clearTimeout(searchTimer);
  if (!searchBox.value.trim()) return;
  // Wait until the visitor stops typing, so the map does not jump with every letter
  searchTimer = setTimeout(() => showPlacesOnMap(findMatches()), SEARCH_WAIT_MS);
}

function showList() {
  const matches = findMatches();
  showOnlyOnMap(new Set(matches.map((place) => place.id)));
  // A search looks everywhere. Without one, the list follows the map.
  const isSearching = searchBox.value.trim() !== "";
  const listedPlaces = isSearching ? matches : matches.filter(isInView);
  listTitle.textContent = isSearching
    ? `${matches.length} found`
    : `${listedPlaces.length} in this part of the map, ${matches.length} in total`;
  results.replaceChildren(...listedPlaces.map((place) => createCard(place, () => openOnMap(place.id))));
}

function findMatches() {
  const searchWords = simplify(searchBox.value).split(" ").filter(Boolean);
  return places.filter((place) => {
    if (chosenGroup && place.group !== chosenGroup) return false;
    const placeText = simplify(`${place.name} ${place.description} ${place.address}`);
    // "yellowbelly" must also find "Yellow Belly"
    return searchWords.every((word) => placeText.includes(word)) || placeText.replaceAll(" ", "").includes(searchWords.join(""));
  });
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
