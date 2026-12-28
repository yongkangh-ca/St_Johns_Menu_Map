// The map, with a round pin for every place. Far away the pins shrink to dots, so that all of
// them fit. Very near, they show their names. css/site.css does that with the classes from
// showPinSize. The map stops at the edges of the area around St. John's.

import { createCard } from "./place_card.js";
import { findIcon } from "./place_icons.js";

const CITY_CENTRE = [47.5655, -52.7215];
// South-west and north-east corner. All places are inside (tests/test_update_places.py checks it).
// The east is open sea. It makes the area wide enough for a large screen.
const AREA_CORNERS = [[47.40, -53.00], [47.72, -52.48]];
const START_ZOOM = 14;
const FAR_ZOOM = 13;
const NEAR_ZOOM = 16;
const CLOSE_ZOOM = 17;
const NAMES_ZOOM = 18;
const MOST_DETAILED_ZOOM = 19;
const EDGE_PIXELS = 40;

let map;
const markersById = new Map();

export function setUpMap(places) {
  map = L.map("map", {
    zoomControl: false,
    maxBounds: AREA_CORNERS,
    // 1 means that the edge does not give way when the visitor pulls the map over it
    maxBoundsViscosity: 1,
    // Hides the pins for the moment of zooming. Moving hundreds of them is slow on a phone.
    markerZoomAnimation: false,
  });
  map.setView(CITY_CENTRE, START_ZOOM);
  limitZoomOut();
  map.on("resize", limitZoomOut);
  L.control.zoom({ position: "topright" }).addTo(map);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    bounds: AREA_CORNERS,
    maxZoom: MOST_DETAILED_ZOOM,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);
  for (const place of places) addPin(place);
  showPinSize();
  map.on("zoomend", showPinSize);
}

// Zoomed out too far, the screen would be larger than the area and show other towns
function limitZoomOut() {
  const mustFillScreen = true;
  map.setMinZoom(map.getBoundsZoom(AREA_CORNERS, mustFillScreen));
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

export function showPlacesOnMap(places) {
  if (places.length === 0) return;
  const bounds = L.latLngBounds(places.map((place) => [place.latitude, place.longitude]));
  map.fitBounds(bounds, { padding: [EDGE_PIXELS, EDGE_PIXELS], maxZoom: CLOSE_ZOOM });
}
