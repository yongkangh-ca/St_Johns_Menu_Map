// The map. Every place is a round pin with a small picture of its food. When we have photos
// from its menu, the pin shows a photo. Far away, the pins shrink to dots, so that all of
// them fit. Very near, they show their names. site.css does that with the classes from showPinSize.

import { createElement } from "./page_elements.js";
import { findIcon } from "./place_facts.js";

const CITY_CENTRE = [47.5655, -52.7215];
const START_ZOOM = 14;
const CLOSE_ZOOM = 17;
const MOST_DETAILED_ZOOM = 19;
const FAR_ZOOM = 13;
const NEAR_ZOOM = 16;
const NAMES_ZOOM = 18;
const PLACES_WITH_MENU_ON_TOP = 500;
const SELECTED_ON_TOP = 2000;

let map;
const markersById = new Map();
const placesById = new Map();
const placesByMenuId = new Map();

export function setUpMap(places, openPlace, onMapMoved) {
  map = L.map("map", { zoomControl: false }).setView(CITY_CENTRE, START_ZOOM);
  L.control.zoom({ position: "topright" }).addTo(map);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: MOST_DETAILED_ZOOM,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);

  for (const place of places) addMarker(place, openPlace);
  showPinSize();
  map.on("zoomend", showPinSize);
  map.on("moveend", onMapMoved);
}

function addMarker(place, openPlace) {
  const marker = L.marker([place.latitude, place.longitude], {
    icon: createPin(place),
    title: place.name,
    alt: place.name,
    riseOnHover: true,
    zIndexOffset: findHeight(place),
  });
  marker.on("click", () => openPlace(place.id));
  marker.addTo(map);
  // Without this, screen readers would say the name of the emoji
  marker.getElement().setAttribute("aria-label", place.name);
  markersById.set(place.id, marker);
  placesById.set(place.id, place);
  if (place.menuId) {
    placesByMenuId.set(place.menuId, [...(placesByMenuId.get(place.menuId) ?? []), place]);
  }
}

// Places with a menu lie on top of the others where the map is crowded
function findHeight(place) {
  return place.menuId ? PLACES_WITH_MENU_ON_TOP : 0;
}

function showPinSize() {
  const mapClasses = map.getContainer().classList;
  mapClasses.toggle("is-far", map.getZoom() <= FAR_ZOOM);
  mapClasses.toggle("is-near", map.getZoom() >= NEAR_ZOOM);
  mapClasses.toggle("has-names", map.getZoom() >= NAMES_ZOOM);
}

export function showPhotoOnMap(menuId, photoAddress) {
  if (!photoAddress) return;
  for (const place of placesByMenuId.get(menuId) ?? []) {
    // Change only the inside of the pin: a new icon would lose "is-selected" and "is-hidden"
    const face = markersById.get(place.id).getElement()?.querySelector(".pin-face");
    if (face) showPhoto(face, place, photoAddress);
  }
}

// Pass null to select nothing
export function selectOnMap(placeId) {
  for (const [id, marker] of markersById) {
    const isSelected = id === placeId;
    const element = marker.getElement();
    if (!isSelected && !element?.classList.contains("is-selected")) continue;
    element?.classList.toggle("is-selected", isSelected);
    marker.setZIndexOffset(isSelected ? SELECTED_ON_TOP : findHeight(placesById.get(id)));
    if (isSelected) map.setView(marker.getLatLng(), Math.max(map.getZoom(), CLOSE_ZOOM));
  }
}

export function showOnlyOnMap(placeIds) {
  for (const [id, marker] of markersById) {
    marker.getElement()?.classList.toggle("is-hidden", !placeIds.has(id));
  }
}

export function isInView(place) {
  return map.getBounds().contains([place.latitude, place.longitude]);
}

export function showPlacesOnMap(places) {
  if (places.length === 0) return;
  const bounds = L.latLngBounds(places.map((place) => [place.latitude, place.longitude]));
  map.fitBounds(bounds, { padding: [40, 40], maxZoom: CLOSE_ZOOM });
}

function createPin(place) {
  const content = createElement("div", {}, [
    createElement("span", { className: "pin-face", text: findIcon(place) }),
    createElement("span", { className: "pin-name", text: place.name }),
  ]);
  // The size is 0 because the CSS sets it, and it changes with the zoom
  return L.divIcon({ className: place.menuId ? "pin has-menu" : "pin", html: content, iconSize: [0, 0] });
}

function showPhoto(face, place, photoAddress) {
  const photo = createElement("img", { src: photoAddress, alt: "", referrerpolicy: "no-referrer" });
  photo.addEventListener("error", () => { face.textContent = findIcon(place); });
  face.replaceChildren(photo);
}
