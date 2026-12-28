// Chooses the small picture of a place: from its food, or else from its kind.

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
  greek: "\u{1F959}", wings: "\u{1F357}", breakfast: "\u{1F373}", pancake: "\u{1F95E}", donut: "\u{1F369}", ice_cream: "\u{1F366}",
  chocolate: "\u{1F36B}", candy: "\u{1F36C}", cookies: "\u{1F36A}", pretzels: "\u{1F968}", dessert: "\u{1F370}",
  poutine: "\u{1F35F}", ramen: "\u{1F35C}", syrian: "\u{1F959}", middle_eastern: "\u{1F959}", persian: "\u{1F959}",
  latin_american: "\u{1F32E}", nachos: "\u{1F32E}", vegetarian: "\u{1F957}", healthy_food: "\u{1F957}",
  wine: "\u{1F377}", cocktails: "\u{1F378}", whisky: "\u{1F943}",
  bubble_tea: "\u{1F9CB}", juice: "\u{1F964}", coffee_shop: "\u2615",
};

const ICON_BY_GROUP = {
  restaurant: "\u{1F37D}\uFE0F",
  "fast-food": "\u{1F354}",
  cafe: "\u2615",
  sweets: "\u{1F370}",
  bar: "\u{1F37A}",
};

export function findIcon(place) {
  const cuisineWithIcon = place.cuisines.find((cuisine) => ICON_BY_CUISINE[cuisine]);
  return ICON_BY_CUISINE[cuisineWithIcon] ?? ICON_BY_GROUP[place.group];
}
