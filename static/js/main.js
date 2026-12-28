// Starts the page, remembers what is loaded, and decides what to show.
// The open restaurant is in the page address ("#haveli"), so the browser's Back button works
// and a menu can be shared as a link.

import { findMatches, hasAnyFilter } from "./dish_search.js";
import { showList } from "./list_view.js";
import {
  markMatchesOnMap, selectOnMap, setUpMap, showAllRestaurants, showErrorOnMap, showPriceOnMap,
} from "./map_view.js";
import { loadMenu, loadRestaurants } from "./menu_service.js";
import { scrollToDish, showMenu } from "./menu_view.js";
import { setUpPictureViewer } from "./page_elements.js";

let restaurants = [];
const menusById = new Map();
const errorsById = new Map();
const idsBeingRead = new Set();
let dishToFind = "";

const listView = document.getElementById("list-view");
const menuView = document.getElementById("menu-view");
const searchBox = document.getElementById("search-box");
const priceFilter = document.getElementById("price-filter");
const todayFilter = document.getElementById("today-filter");
const siteSummary = document.getElementById("site-summary");

async function start() {
  setUpPictureViewer();
  try {
    restaurants = await loadRestaurants();
  } catch (error) {
    siteSummary.textContent = error.message;
    return;
  }
  setUpMap(restaurants, openRestaurant);
  for (const filter of [searchBox, priceFilter, todayFilter]) filter.addEventListener("input", refreshList);
  window.addEventListener("hashchange", showCurrentView);
  showCurrentView();
  await Promise.all(restaurants.map((restaurant) => readMenu(restaurant.id)));
  // The tags on the map were drawn again while loading, so the selection must be drawn again too
  selectOnMap(findOpenRestaurant()?.id ?? null);
}

async function readMenu(restaurantId, options) {
  idsBeingRead.add(restaurantId);
  refreshCurrentView(restaurantId);
  try {
    const menu = await loadMenu(restaurantId, options);
    menusById.set(restaurantId, menu);
    errorsById.delete(restaurantId);
    showPriceOnMap(restaurantId, menu.typicalPrice);
  } catch (error) {
    // Keep a menu that is already on the screen
    if (!menusById.has(restaurantId)) {
      errorsById.set(restaurantId, error.message);
      showErrorOnMap(restaurantId);
    }
  }
  idsBeingRead.delete(restaurantId);
  refreshCurrentView(restaurantId);
}

function openRestaurant(restaurantId, dishName = "") {
  dishToFind = dishName;
  window.location.hash = restaurantId;
}

function findOpenRestaurant() {
  const openId = window.location.hash.slice(1);
  return restaurants.find((restaurant) => restaurant.id === openId);
}

// Called when the visitor opens or closes a restaurant
function showCurrentView() {
  const openRestaurantNow = findOpenRestaurant();
  menuView.hidden = !openRestaurantNow;
  listView.hidden = Boolean(openRestaurantNow);
  if (openRestaurantNow) {
    refreshMenu(openRestaurantNow);
    // The search belongs to the list, so an open menu shows all tags in full colour
    markMatchesOnMap(new Set(restaurants.map((restaurant) => restaurant.id)));
    document.getElementById("panel").scrollTop = 0;
    if (dishToFind) scrollToDish(dishToFind);
    selectOnMap(openRestaurantNow.id);
  } else {
    refreshList();
    selectOnMap(null);
    showAllRestaurants();
  }
}

// Called when one menu arrives. It must not move the map or the scroll position.
function refreshCurrentView(restaurantId) {
  const openRestaurantNow = findOpenRestaurant();
  if (openRestaurantNow?.id === restaurantId) refreshMenu(openRestaurantNow);
  if (!openRestaurantNow) refreshList();
}

function refreshMenu(restaurant) {
  showMenu({
    restaurant,
    menu: menusById.get(restaurant.id),
    errorText: errorsById.get(restaurant.id),
    isReading: idsBeingRead.has(restaurant.id),
    closeMenu: () => { window.location.hash = ""; },
    readAgain: () => readMenu(restaurant.id, { again: true }),
  });
}

function refreshList() {
  const filters = {
    searchText: searchBox.value.trim(),
    highestPrice: Number(priceFilter.value) || null,
    onlyToday: todayFilter.checked,
  };
  const matches = findMatches(restaurants, menusById, filters);
  showList({ matches, menusById, errorsById, filters, openRestaurant });
  markMatchesOnMap(new Set(matches.map((match) => match.restaurant.id)));
  siteSummary.textContent = describeProgress(filters, matches.length);
}

function describeProgress(filters, matchCount) {
  if (idsBeingRead.size > 0) {
    return `Reading menus from the restaurants' websites: ${restaurants.length - idsBeingRead.size} of ${restaurants.length} done.`;
  }
  if (hasAnyFilter(filters)) return `${matchCount} of ${restaurants.length} restaurants match.`;
  return `${restaurants.length} well-known, fairly priced places. Menus and prices come live from their websites.`;
}

start();
