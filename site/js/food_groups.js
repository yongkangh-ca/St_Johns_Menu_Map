// The kinds of food a visitor can tick. Each one joins several cuisines (the food words in places.json).
// A place can be in more than one. Coffee and cake are missing on purpose: the boxes for cafes and
// bakeries already do that. tests/test_update_places.py checks that no new cuisine is forgotten.

export const FOOD_GROUPS = [
  { id: "pizza", label: "Pizza and Italian", cuisines: ["pizza", "italian_pizza", "italian"] },
  { id: "burgers", label: "Burgers", cuisines: ["burger", "hot_dog"] },
  { id: "sandwiches", label: "Sandwiches, wraps", cuisines: ["sandwich", "pita", "shawarma", "kebab"] },
  { id: "chicken", label: "Chicken", cuisines: ["chicken", "wings"] },
  { id: "fries", label: "Fries and poutine", cuisines: ["fries", "poutine"] },
  { id: "seafood", label: "Fish and seafood", cuisines: ["seafood", "fish_and_chips"] },
  { id: "grill", label: "Steak and grill", cuisines: ["steak_house", "barbecue", "bar_and_grill", "american"] },
  { id: "canadian", label: "Canadian and local", cuisines: ["canadian", "regional"] },
  { id: "breakfast", label: "Breakfast", cuisines: ["breakfast", "pancake"] },
  { id: "chinese", label: "Chinese", cuisines: ["chinese"] },
  { id: "japanese", label: "Sushi and Japanese", cuisines: ["sushi", "japanese", "ramen"] },
  { id: "other-asian", label: "Thai, Korean, more",
    cuisines: ["thai", "korean", "vietnamese", "filipino", "asian", "noodle"] },
  { id: "indian", label: "Indian and Pakistani", cuisines: ["indian", "pakistani", "bangladeshi"] },
  { id: "middle-eastern", label: "Middle Eastern, Greek",
    cuisines: ["middle_eastern", "lebanese", "syrian", "persian", "egyptian", "greek", "mediterranean",
      "shawarma", "kebab"] },
  { id: "mexican", label: "Mexican and Latin", cuisines: ["mexican", "tex-mex", "latin_american", "nachos"] },
  { id: "african", label: "African, Caribbean", cuisines: ["african", "ethiopian", "caribbean"] },
  { id: "vegetarian", label: "Vegetarian and salads", cuisines: ["vegetarian", "vegan", "healthy_food", "salad"] },
  { id: "ice-cream", label: "Ice cream", cuisines: ["ice_cream"] },
  { id: "sweets", label: "Chocolate and sweets",
    cuisines: ["chocolate", "candy", "cookies", "donut", "dessert", "pretzels"] },
  { id: "drinks", label: "Juice and bubble tea", cuisines: ["juice", "bubble_tea"] },
];
