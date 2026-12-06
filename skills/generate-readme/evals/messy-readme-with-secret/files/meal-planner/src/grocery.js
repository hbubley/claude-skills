export function buildGroceryList(recipes, servings) {
  const totals = new Map();
  for (const r of recipes) {
    const scale = servings / (r.servings || 1);
    for (const ing of r.extendedIngredients ?? []) {
      const key = `${ing.name}|${ing.unit}`;
      totals.set(key, (totals.get(key) ?? 0) + ing.amount * scale);
    }
  }
  return [...totals].map(([k, amount]) => { const [name, unit] = k.split("|"); return { name, unit, amount: Math.round(amount * 10) / 10 }; });
}
