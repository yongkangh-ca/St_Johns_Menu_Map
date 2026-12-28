// Starts the page, remembers what is loaded, and decides what to show.
// The open place is in the page address ("#green-mango"), so the browser's Back button works
// and a place can be shared as a link.

import { findFirstPhoto, findMatches } from "./dish_search.js";
import { showList } from "./list_view.js";
import {
  isInView, selectOnMap, setUpMap, showOnlyOnMap, showPhotoOnMap, showPlacesOnMap,
} from "./map_view.js";
import { loadMenu, loadPlaces } from "./menu_service.js";
import { scrollToDish, showPlace } from "./menu_view.js";
import { countWithWord, setUpPictureViewer } from "./page_elements.js";

// Many menus arrive at almost the same time. Drawing the list once for all of them is enough.
const LIST_WAIT_MS = 150;
const SEARCH_WAIT_MS = 400;

let places = [];
const menusById = new Map();
const errorsById = new Map();
const idsBeingRead = new Set();
let dishToFind = "";
let listTimer = 0;
let mapTimer = 0;

const listView = document.getElementById("list-view");
const menuView = document.getElementById("menu-view");
const searchBox = document.getElementById("search-box");
const groupFilter = document.getElementById("group-filter");
const menuFilter = document.getElementById("menu-filter");
const todayFilter = document.getElementById("today-filter");
const siteSummary = document.getElementById("site-summary");
const listTitle = document.getElementById("list-title");

async function start() {
  setUpPictureViewer();
  try {
    places = await loadPlaces();
  } catch (error) {
    siteSummary.textContent = error.message;
    return;
  }
  sortPlaces();
  setUpMap(places, openPlace, refreshListSoon);
  for (const filter of [groupFilter, menuFilter, todayFilter]) filter.addEventListener("input", refreshList);
  searchBox.addEventListener("input", showSearch);
  window.addEventListener("hashchange", showCurrentView);
  showCurrentView();
  const menuIds = new Set(places.map((place) => place.menuId).filter(Boolean));
  await Promise.all([...menuIds].map((menuId) => readMenu(menuId)));
}

// Places with a menu come first, because there is more to see
function sortPlaces() {
  places.sort((one, other) => Boolean(other.menuId) - Boolean(one.menuId) || one.name.localeCompare(other.name));
}

async function readMenu(menuId, options) {
  idsBeingRead.add(menuId);
  refreshAfterMenuChange(menuId);
  try {
    const menu = await loadMenu(menuId, options);
    menusById.set(menuId, menu);
    errorsById.delete(menuId);
    showPhotoOnMap(menuId, findFirstPhoto(menu));
  } catch (error) {
    // Keep a menu that is already on the screen
    if (!menusById.has(menuId)) errorsById.set(menuId, error);
  }
  idsBeingRead.delete(menuId);
  refreshAfterMenuChange(menuId);
}

function openPlace(placeId, dishName = "") {
  dishToFind = dishName;
  window.location.hash = placeId;
}

function findOpenPlace() {
  const openId = window.location.hash.slice(1);
  return places.find((place) => place.id === openId);
}

// Called when the visitor opens or closes a place
function showCurrentView() {
  const place = findOpenPlace();
  menuView.hidden = !place;
  listView.hidden = Boolean(place);
  if (place) {
    refreshPlace(place);
    document.getElementById("panel").scrollTop = 0;
    if (dishToFind) scrollToDish(dishToFind);
    selectOnMap(place.id);
  } else {
    selectOnMap(null);
    refreshList();
  }
}

// Called when one menu arrives. It must not move the map or the scroll position.
function refreshAfterMenuChange(menuId) {
  siteSummary.textContent = describeProgress();
  const place = findOpenPlace();
  if (place?.menuId === menuId) refreshPlace(place);
  if (!place) refreshListSoon();
}

function refreshPlace(place) {
  showPlace({
    place,
    menu: menusById.get(place.menuId),
    menuError: errorsById.get(place.menuId),
    isReading: idsBeingRead.has(place.menuId),
    closePlace: () => { window.location.hash = ""; },
    readAgain: () => readMenu(place.menuId, { again: true }),
  });
}

function refreshListSoon() {
  clearTimeout(listTimer);
  listTimer = setTimeout(() => { if (!findOpenPlace()) refreshList(); }, LIST_WAIT_MS);
}

function showSearch() {
  const matches = refreshList();
  clearTimeout(mapTimer);
  if (!searchBox.value.trim()) return;
  // Wait until the visitor stops typing, so the map does not jump with every letter
  mapTimer = setTimeout(() => showPlacesOnMap(matches.map((match) => match.place)), SEARCH_WAIT_MS);
}

function refreshList() {
  const filters = {
    searchText: searchBox.value.trim(),
    group: groupFilter.value,
    onlyWithMenu: menuFilter.checked,
    onlyToday: todayFilter.checked,
  };
  const matches = findMatches(places, menusById, filters);
  showOnlyOnMap(new Set(matches.map((match) => match.place.id)));
  // A search looks everywhere. Without one, the list follows the map.
  const listedMatches = filters.searchText ? matches : matches.filter((match) => isInView(match.place));
  listTitle.textContent = filters.searchText
    ? `${countWithWord(matches.length, "place")} found`
    : `${countWithWord(listedMatches.length, "place")} in this part of the map, ${matches.length} in total`;
  showList({
    matches: listedMatches,
    menusById,
    errorsById,
    emptyText: filters.searchText ? "Nothing matches. Try another word." : "No places here. Move the map or zoom out.",
    openPlace,
  });
  return matches;
}

function describeProgress() {
  const menuCount = menusById.size + errorsById.size;
  if (idsBeingRead.size > 0) return `Reading menus from the restaurants' websites: ${menuCount} done, ${idsBeingRead.size} to go.`;
  return `Places to eat and drink in and around the city. Yellow pins have a menu, read live from ${menusById.size} websites.`;
}

start();
