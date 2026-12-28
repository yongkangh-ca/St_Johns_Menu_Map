// Turns the short codes of a place (from OpenStreetMap) into words and a small picture.

// The small pictures are emoji, written as codes. The first cuisine with a picture wins.
const ICON_BY_CUISINE = {
  pizza: "\u{1F355}", italian_pizza: "\u{1F355}", italian: "\u{1F35D}",
  burger: "\u{1F354}", american: "\u{1F354}", hot_dog: "\u{1F32D}", fries: "\u{1F35F}",
  chicken: "\u{1F357}", fish_and_chips: "\u{1F41F}", seafood: "\u{1F99E}",
  sushi: "\u{1F363}", japanese: "\u{1F363}", chinese: "\u{1F961}", asian: "\u{1F35C}", noodle: "\u{1F35C}",
  vietnamese: "\u{1F35C}", korean: "\u{1F35C}", thai: "\u{1F35C}", filipino: "\u{1F35A}",
  indian: "\u{1F35B}", pakistani: "\u{1F35B}", caribbean: "\u{1F35B}",
  mexican: "\u{1F32E}", "tex-mex": "\u{1F32E}",
  shawarma: "\u{1F959}", kebab: "\u{1F959}", pita: "\u{1F959}", lebanese: "\u{1F959}", mediterranean: "\u{1F959}",
  steak_house: "\u{1F969}", barbecue: "\u{1F356}", sandwich: "\u{1F96A}", salad: "\u{1F957}",
  breakfast: "\u{1F373}", pancake: "\u{1F95E}", donut: "\u{1F369}", ice_cream: "\u{1F366}",
  bubble_tea: "\u{1F9CB}", juice: "\u{1F964}", coffee_shop: "\u2615",
};

const ICON_BY_GROUP = {
  restaurant: "\u{1F37D}\uFE0F",
  "fast-food": "\u{1F354}",
  cafe: "\u2615",
  sweets: "\u{1F370}",
  bar: "\u{1F37A}",
};

const NAME_BY_GROUP = {
  restaurant: "Restaurant",
  "fast-food": "Fast food",
  cafe: "Cafe",
  sweets: "Bakery or sweets",
  bar: "Pub or bar",
};

const MOST_CUISINES_SHOWN = 3;

const DAY_NAMES = { Mo: "Mon", Tu: "Tue", We: "Wed", Th: "Thu", Fr: "Fri", Sa: "Sat", Su: "Sun", PH: "Holidays" };

export function findIcon(place) {
  const cuisineWithIcon = place.cuisines.find((cuisine) => ICON_BY_CUISINE[cuisine]);
  return ICON_BY_CUISINE[cuisineWithIcon] ?? ICON_BY_GROUP[place.group];
}

export function describeKind(place) {
  if (place.cuisines.length === 0) return NAME_BY_GROUP[place.group];
  const words = place.cuisines.slice(0, MOST_CUISINES_SHOWN).join(", ").replaceAll("_", " ");
  return words[0].toUpperCase() + words.slice(1);
}

// "Mo-Sa 08:30-18:00; Su off" becomes ["Mon-Sat 08:30-18:00", "Sun closed"]
export function describeOpeningHours(openingHours) {
  return openingHours
    .split(";")
    .map((part) => part.trim())
    .filter(Boolean)
    .map((part) => part.replace(/\b(Mo|Tu|We|Th|Fr|Sa|Su|PH)\b/g, (day) => DAY_NAMES[day]).replace(/\boff\b/, "closed"));
}
