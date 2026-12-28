// The map. Every restaurant is a price tag that shows what a typical dish costs there.

import { formatDollars } from "./page_elements.js";

const CITY_CENTRE = [47.5675, -52.7265];
const START_ZOOM = 13;
const CLOSE_ZOOM = 16;
const MOST_DETAILED_ZOOM = 19;
const EDGE_SPACE_PIXELS = [50, 50];

let map;
const markersById = new Map();

export function setUpMap(restaurants, openRestaurant) {
  map = L.map("map", { zoomControl: false }).setView(CITY_CENTRE, START_ZOOM);
  L.control.zoom({ position: "topright" }).addTo(map);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: MOST_DETAILED_ZOOM,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);

  for (const restaurant of restaurants) {
    const marker = L.marker([restaurant.latitude, restaurant.longitude], {
      icon: createPriceTag("..."),
      title: restaurant.name,
      alt: restaurant.name,
      riseOnHover: true,
    });
    marker.bindTooltip(restaurant.name, { direction: "top", offset: [0, -34] });
    marker.on("click", () => openRestaurant(restaurant.id));
    marker.addTo(map);
    markersById.set(restaurant.id, marker);
  }
  showAllRestaurants();
}

export function showPriceOnMap(restaurantId, typicalPrice) {
  const label = typicalPrice ? formatDollars(Math.round(typicalPrice)) : "Menu";
  markersById.get(restaurantId).setIcon(createPriceTag(label));
}

export function showErrorOnMap(restaurantId) {
  markersById.get(restaurantId).setIcon(createPriceTag("?"));
}

// Pass null to select nothing
export function selectOnMap(restaurantId) {
  for (const [id, marker] of markersById) {
    const isSelected = id === restaurantId;
    marker.getElement()?.classList.toggle("is-selected", isSelected);
    marker.setZIndexOffset(isSelected ? 1000 : 0);
    if (isSelected) map.setView(marker.getLatLng(), Math.max(map.getZoom(), CLOSE_ZOOM));
  }
}

// Restaurants that do not match the search become pale but stay in place
export function markMatchesOnMap(matchingIds) {
  for (const [id, marker] of markersById) {
    marker.getElement()?.classList.toggle("is-pale", !matchingIds.has(id));
  }
}

export function showAllRestaurants() {
  const positions = [...markersById.values()].map((marker) => marker.getLatLng());
  map.fitBounds(L.latLngBounds(positions), { padding: EDGE_SPACE_PIXELS });
}

function createPriceTag(label) {
  const tag = document.createElement("span");
  tag.textContent = label;
  // The size is 0 because the CSS places the tag above its point, whatever its width
  return L.divIcon({ className: "price-tag", html: tag, iconSize: [0, 0] });
}
