// Asks our own server (app.py) for places and menus.

export async function loadPlaces() {
  return askServer("/api/places");
}

export async function loadMenu(menuId, { again = false } = {}) {
  return askServer(`/api/menus/${menuId}${again ? "?again=yes" : ""}`);
}

async function askServer(address) {
  let response;
  try {
    response = await fetch(address);
  } catch {
    throw new Error("Cannot reach the Menu Map server. Check your internet and load the page again.");
  }
  // When the server is starting or broken, the answer is a web page and not JSON
  const answer = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(answer.error || "The Menu Map server has a problem. Try again in a minute.");
    error.menuUrl = answer.menuUrl;
    throw error;
  }
  return answer;
}
