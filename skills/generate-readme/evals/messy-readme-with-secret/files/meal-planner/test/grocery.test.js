import { test } from "node:test";
import assert from "node:assert";
import { buildGroceryList } from "../src/grocery.js";
test("scales servings", () => {
  const out = buildGroceryList([{ servings: 2, extendedIngredients: [{ name: "rice", unit: "cup", amount: 1 }] }], 4);
  assert.deepStrictEqual(out, [{ name: "rice", unit: "cup", amount: 2 }]);
});
