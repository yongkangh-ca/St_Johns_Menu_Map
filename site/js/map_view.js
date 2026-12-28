// The map, with a round pin for every place. Far away the pins shrink to dots, so that all of
// them fit. Very near, they show their names. css/site.css does that with the classes from
// showPinSize.

import { createCard } from "./place_card.js";
import { findIcon } from "./place_icons.js";

const CITY_CENTRE = [47.5655, -52.7215];
const START_ZOOM = 14;
const FAR_ZOOM = 13;
const NEAR_ZOOM = 16;
const CLOSE_ZOOM = 17;
const NAMES_ZOOM = 18;
const MOST_DETAILED_ZOOM = 19;
const EDGE_PIXELS = 40;

let map;
const markersById = new Map();

export function setUpMap(places, onMapMoved) {
  map = L.map("map", { zoomControl: false }).setView(CITY_CENTRE, START_ZOOM);
  L.control.zoom({ position: "topright" }).addTo(map);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: MOST_DETAILED_ZOOM,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);
  for (const place of places) addPin(place);
  showPinSize();
  map.on("zoomend", showPinSize);
  map.on("moveend", onMapMoved);
}

function addPin(place) {
  const content = document.createElement("div");
  const face = document.createElement("span");
  face.className = `pin-face is-${place.group}`;
  face.textContent = findIcon(place);
  const name = document.createElement("span");
  name.className = "pin-name";
  name.textContent = place.name;
  content.append(face, name);
  const marker = L.marker([place.latitude, place.longitude], {
    // The size is 0 because the CSS sets it, and it changes with the zoom
    icon: L.divIcon({ className: "pin", html: content, iconSize: [0, 0] }),
    title: place.name,
    riseOnHover: true,
  });
  marker.bindPopup(() => createCard(place));
  marker.addTo(map);
  // Without this, screen readers would say the name of the emoji
  marker.getElement().setAttribute("aria-label", place.name);
  markersById.set(place.id, marker);
}

function showPinSize() {
  const mapClasses = map.getContainer().classList;
  mapClasses.toggle("is-far", map.getZoom() <= FAR_ZOOM);
  mapClasses.toggle("is-near", map.getZoom() >= NEAR_ZOOM);
  mapClasses.toggle("has-names", map.getZoom() >= NAMES_ZOOM);
}

export function openOnMap(placeId) {
  const marker = markersById.get(placeId);
  map.setView(marker.getLatLng(), Math.max(map.getZoom(), CLOSE_ZOOM));
  marker.openPopup();
}

export function showOnlyOnMap(placeIds) {
  for (const [id, marker] of markersById) {
    const isHidden = !placeIds.has(id);
    marker.getElement().classList.toggle("is-hidden", isHidden);
    if (isHidden) marker.closePopup();
  }
}

export function isInView(place) {
  return map.getBounds().contains([place.latitude, place.longitude]);
}

export function showPlacesOnMap(places) {
  if (places.length === 0) return;
  const bounds = L.latLngBounds(places.map((place) => [place.latitude, place.longitude]));
  map.fitBounds(bounds, { padding: [EDGE_PIXELS, EDGE_PIXELS], maxZoom: CLOSE_ZOOM });
}
