// The map, with a round pin for every place. Far away the pins shrink to dots, so that all of
// them fit. Very near, they show their names. css/site.css does that with the classes from
// showPinSize. The map stops at the edges that data/map/map.json gives.

import { createCard } from "./place_card.js";
import { findIcon } from "./place_icons.js";

const FAR_ZOOM = 13;
const NEAR_ZOOM = 16;
const CLOSE_ZOOM = 17;
const NAMES_ZOOM = 18;
const EDGE_PIXELS = 40;
const PINS_AT_A_TIME = 100;
// About one picture of the screen, so the browser can draw between two groups of pins
const PINS_PAUSE_MS = 16;

let map;
const markersById = new Map();

export function setUpMap(settings, places) {
  const { south, west, north, east } = settings.mapEdges;
  const edges = [[south, west], [north, east]];
  map = L.map("map", {
    zoomControl: false,
    maxBounds: edges,
    // 1 means that the edge does not give way when the visitor pulls the map over it
    maxBoundsViscosity: 1,
    // Hides the pins for the moment of zooming. Moving hundreds of them is slow on a phone.
    markerZoomAnimation: false,
  });
  map.setView([settings.centre.latitude, settings.centre.longitude], settings.startZoom);
  limitZoomOut(edges);
  map.on("resize", () => limitZoomOut(edges));
  L.control.zoom({ position: "topright" }).addTo(map);
  L.tileLayer(settings.pictures.address, {
    bounds: edges,
    maxZoom: settings.mostDetailedZoom,
    attribution: `&copy; <a href="${settings.pictures.creditAddress}">${settings.pictures.creditName}</a> contributors`,
  }).addTo(map);
  for (const place of places) addPin(place);
  showWaitingPins([...document.querySelectorAll(".pin.is-waiting")]);
  showPinSize();
  map.on("zoomend", showPinSize);
}

// Zoomed out too far, the screen would be larger than the area and show other towns
function limitZoomOut(edges) {
  const mustFillScreen = true;
  map.setMinZoom(map.getBoundsZoom(edges, mustFillScreen));
}

function addPin(place) {
  const content = document.createElement("div");
  const face = document.createElement("span");
  face.className = `pin-face is-${place.category}`;
  face.textContent = findIcon(place);
  const name = document.createElement("span");
  name.className = "pin-name";
  name.textContent = place.name;
  content.append(face, name);
  const marker = L.marker([place.latitude, place.longitude], {
    // The size is 0 because the CSS sets it, and it changes with the zoom
    icon: L.divIcon({ className: "pin is-waiting", html: content, iconSize: [0, 0] }),
    title: place.name,
    riseOnHover: true,
  });
  marker.bindPopup(() => createCard(place));
  marker.addTo(map);
  // Without this, screen readers would read the letter of the icon font
  marker.getElement().setAttribute("aria-label", place.name);
  markersById.set(place.id, marker);
}

// Drawing hundreds of pins at once would freeze a phone for a moment. So they appear in groups,
// after the list.
function showWaitingPins(pins) {
  if (pins.length === 0) return;
  setTimeout(() => {
    for (const pin of pins.slice(0, PINS_AT_A_TIME)) pin.classList.remove("is-waiting");
    showWaitingPins(pins.slice(PINS_AT_A_TIME));
  }, PINS_PAUSE_MS);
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

// An empty list makes all pins equal again
export function highlightOnMap(places) {
  const highlightedIds = new Set(places.map((place) => place.id));
  map.getContainer().classList.toggle("has-highlight", places.length > 0);
  for (const [id, marker] of markersById) {
    marker.getElement().classList.toggle("is-highlighted", highlightedIds.has(id));
  }
}

export function showPlacesOnMap(places) {
  if (places.length === 0) return;
  const bounds = L.latLngBounds(places.map((place) => [place.latitude, place.longitude]));
  map.fitBounds(bounds, { padding: [EDGE_PIXELS, EDGE_PIXELS], maxZoom: CLOSE_ZOOM });
}
