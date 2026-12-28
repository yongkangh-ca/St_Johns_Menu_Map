// Chooses the small picture of a place: from its food, or else from its kind.

// The pictures are letters of the icon font in site/vendor/fonts/food-icons.woff2. The font has only
// the icons below. After you add one, run tools/update_icon_font.py.
const PICTURES = {
  leaf: "\uea35", beer: "\uf1f3", burger: "\uea61", cake: "\ue7e9", chili_fire: "\uef55",
  cocktail: "\ue540", coffee: "\ueb44", cookie: "\ueaac", croissant: "\uea53", drink: "\ue544",
  egg: "\ueac8", fast_food: "\ue57a", fish: "\uf1ea", fork_and_knife: "\ue56c", grill: "\uea47",
  ice_cream: "\uea69", kebab: "\ue842", noodles: "\uea64", pancakes: "\uea73", pasta: "\uea57",
  pizza: "\ue552", rice: "\uf1f5", sushi_box: "\uf1f4", takeout_box: "\uea74", toast: "\uea54",
  whisky: "\uea60", wine: "\uf1e8",
};

// The first tag with a picture wins
const PICTURE_BY_TAG = {
  pizza: "pizza", italian_pizza: "pizza", italian: "pasta",
  burger: "burger", american: "burger", hot_dog: "fast_food", fries: "fast_food", poutine: "fast_food",
  chicken: "fast_food", wings: "fast_food", fish_and_chips: "fish", seafood: "fish",
  sushi: "sushi_box", japanese: "sushi_box", chinese: "takeout_box",
  asian: "noodles", noodle: "noodles", ramen: "noodles", vietnamese: "noodles", korean: "noodles", thai: "noodles",
  filipino: "rice", indian: "rice", pakistani: "rice", caribbean: "rice",
  mexican: "chili_fire", "tex-mex": "chili_fire", latin_american: "chili_fire", nachos: "chili_fire",
  shawarma: "kebab", kebab: "kebab", pita: "kebab", lebanese: "kebab", mediterranean: "kebab", greek: "kebab",
  syrian: "kebab", middle_eastern: "kebab", persian: "kebab",
  steak_house: "grill", barbecue: "grill", sandwich: "toast",
  salad: "leaf", vegetarian: "leaf", healthy_food: "leaf",
  breakfast: "egg", pancake: "pancakes", pretzels: "croissant",
  donut: "cookie", chocolate: "cookie", candy: "cookie", cookies: "cookie", dessert: "cake", ice_cream: "ice_cream",
  wine: "wine", cocktails: "cocktail", whisky: "whisky",
  bubble_tea: "drink", juice: "drink", coffee_shop: "coffee",
};

const PICTURE_BY_CATEGORY = {
  restaurant: "fork_and_knife",
  "fast-food": "burger",
  cafe: "coffee",
  sweets: "cake",
  bar: "beer",
};

export function findIcon(place) {
  const tagWithPicture = place.tags.find((tag) => PICTURE_BY_TAG[tag]);
  return PICTURES[PICTURE_BY_TAG[tagWithPicture] ?? PICTURE_BY_CATEGORY[place.category]];
}
