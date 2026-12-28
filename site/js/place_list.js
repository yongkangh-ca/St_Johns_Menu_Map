// The list beside the map. It starts with a few rows and adds more while the visitor scrolls.
// All branches of a chain share one row. A click on it shows the branches, here and on the map.

import { highlightOnMap, openOnMap, showPlacesOnMap } from "./map_view.js";
import { createCard, createChainCard } from "./place_card.js";

const ROWS_AT_A_TIME = 20;
// Adds the next rows a little before the visitor reaches the end
const LOAD_EARLY_PIXELS = 600;

const panel = document.getElementById("panel");
const results = document.getElementById("results");
const listEnd = document.getElementById("list-end");

// Each row is a list of places: one place, or the branches of one chain
let rows = [];
let shownRowCount = 0;

new IntersectionObserver(addRowsAtTheEnd, { root: panel, rootMargin: `${LOAD_EARLY_PIXELS}px` }).observe(listEnd);

export function showInList(places) {
  highlightOnMap([]);
  rows = makeRows(places);
  shownRowCount = 0;
  results.replaceChildren();
  addRows();
}

function makeRows(places) {
  const rowByChain = new Map();
  const newRows = [];
  for (const place of places) {
    const chainRow = rowByChain.get(place.chain);
    if (chainRow) {
      chainRow.push(place);
      continue;
    }
    const row = [place];
    newRows.push(row);
    if (place.chain) rowByChain.set(place.chain, row);
  }
  return newRows;
}

function addRowsAtTheEnd([end]) {
  if (end.isIntersecting) addRows();
}

function addRows() {
  const nextRows = rows.slice(shownRowCount, shownRowCount + ROWS_AT_A_TIME);
  results.append(...nextRows.map(createRow));
  shownRowCount += nextRows.length;
  // Hiding the end and showing it again makes the browser look again whether it is on the screen
  listEnd.hidden = true;
  if (shownRowCount < rows.length) requestAnimationFrame(() => { listEnd.hidden = false; });
}

function createRow(places) {
  // A search can leave only one branch. Then it is an ordinary place.
  if (places.length === 1) return createCard(places[0], () => openOnMap(places[0].id));
  const row = document.createElement("section");
  row.className = "chain";
  row.append(createChainCard(places, () => toggleChain(row, places)));
  return row;
}

function toggleChain(row, places) {
  const wasOpen = row.classList.contains("is-open");
  // Only one chain is open at a time, so the list stays short
  const openRow = results.querySelector(".chain.is-open");
  if (openRow) closeChain(openRow);
  if (wasOpen) {
    highlightOnMap([]);
    return;
  }
  const branches = document.createElement("div");
  branches.className = "branches";
  const isBranch = true;
  branches.append(...places.map((place) => createCard(place, () => openOnMap(place.id), isBranch)));
  row.append(branches);
  row.classList.add("is-open");
  row.querySelector(".card-name").setAttribute("aria-expanded", "true");
  // The chain that just closed may have moved this row away
  row.querySelector(".card").scrollIntoView({ block: "nearest" });
  highlightOnMap(places);
  showPlacesOnMap(places);
}

function closeChain(row) {
  row.classList.remove("is-open");
  row.querySelector(".card-name").setAttribute("aria-expanded", "false");
  row.querySelector(".branches").remove();
}
