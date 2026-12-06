const KEY = process.env.SPOONACULAR_API_KEY;
const BASE = "https://api.spoonacular.com";

export async function searchRecipes(q) {
  if (!q) return [];
  const r = await fetch(`${BASE}/recipes/complexSearch?query=${encodeURIComponent(q)}&number=12&apiKey=${KEY}`);
  return (await r.json()).results ?? [];
}

export async function getRecipe(id) {
  const r = await fetch(`${BASE}/recipes/${id}/information?apiKey=${KEY}`);
  return r.json();
}
