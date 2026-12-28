// The basic facts of one place. The list and the map show the same card.
// Other people wrote the facts, so they are only added as plain text, never as HTML.

import { findIcon } from "./place_icons.js";

const DAY_NAMES = { Mo: "Mon", Tu: "Tue", We: "Wed", Th: "Thu", Fr: "Fri", Sa: "Sat", Su: "Sun", PH: "Holidays" };

// showOnMap is left out for the card on the map itself: its name is then not a button.
// Below its chain, a branch shows its address as the name: the chain already says the rest.
export function createCard(place, showOnMap, isBranch = false) {
  const facts = [
    createName(isBranch ? place.address : place.name, showOnMap),
    ...describeOpeningHours(place.openingHours).map((line) => createElement("p", "quiet", line)),
    createLinks(place),
  ];
  if (!isBranch) {
    facts.splice(1, 0, createElement("p", "", place.description), createElement("p", "quiet", place.address));
  }
  return putTogether(place, facts);
}

export function createChainCard(places, showBranches) {
  const name = createName(places[0].chain, showBranches);
  name.setAttribute("aria-expanded", "false");
  return putTogether(places[0], [
    name,
    createElement("p", "", places[0].description),
    createElement("p", "quiet", `${places.length} places`),
  ]);
}

function createName(text, onClick) {
  const name = createElement(onClick ? "button" : "strong", "card-name", text);
  if (onClick) name.addEventListener("click", onClick);
  return name;
}

function putTogether(place, facts) {
  const card = createElement("article", "card");
  const icon = createElement("span", `card-icon is-${place.category}`, findIcon(place));
  icon.setAttribute("aria-hidden", "true");
  const factsPart = createElement("div", "card-facts");
  factsPart.append(...facts);
  card.append(icon, factsPart);
  return card;
}

function createLinks(place) {
  const links = createElement("p", "card-links");
  if (place.phone) links.append(createLink(place.phone, `tel:${place.phone.replace(/[^+\d]/g, "")}`));
  if (place.website) links.append(createLink(nameWebsite(place.website), place.website));
  const position = `${place.latitude},${place.longitude}`;
  links.append(createLink("Directions", `https://www.google.com/maps/dir/?api=1&destination=${position}`));
  return links;
}

// Some places have only a page on Facebook or Instagram
function nameWebsite(address) {
  const site = address.match(/\/\/(?:[\w-]+\.)?(facebook|instagram)\.com\//i)?.[1].toLowerCase();
  return { facebook: "Facebook", instagram: "Instagram" }[site] ?? "Website";
}

function createLink(text, address) {
  const link = createElement("a", "", text);
  link.href = address;
  link.target = "_blank";
  link.rel = "noopener";
  return link;
}

function createElement(tagName, className, text = "") {
  const element = document.createElement(tagName);
  element.className = className;
  element.textContent = text;
  return element;
}

// "Mo-Sa 08:30-18:00; Su off" becomes ["Mon-Sat 08:30-18:00", "Sun closed"]
function describeOpeningHours(openingHours) {
  return openingHours
    .split(";")
    .map((part) => part.trim())
    .filter(Boolean)
    .map((part) => part.replace(/\b(Mo|Tu|We|Th|Fr|Sa|Su|PH)\b/g, (day) => DAY_NAMES[day]).replace(/\boff\b/, "closed"));
}
