import express from "express";
import { searchRecipes, getRecipe } from "./spoonacular.js";
import { buildGroceryList } from "./grocery.js";

const app = express();
const PORT = process.env.PORT || 3000;
const DEFAULT_SERVINGS = Number(process.env.DEFAULT_SERVINGS || 2);
const week = {}; // day -> recipe id (in memory)

app.set("view engine", "ejs");
app.set("views", new URL("./views", import.meta.url).pathname);
app.use(express.urlencoded({ extended: true }));

app.get("/", (req, res) => res.render("week", { week }));
app.get("/search", async (req, res) => res.render("search", { results: await searchRecipes(req.query.q || "") }));
app.post("/week/:day", (req, res) => { week[req.params.day] = req.body.recipeId; res.redirect("/"); });
app.get("/groceries", async (req, res) => {
  const recipes = await Promise.all(Object.values(week).map(getRecipe));
  res.render("groceries", { items: buildGroceryList(recipes, DEFAULT_SERVINGS) });
});

app.listen(PORT, () => console.log(`meal-planner on http://localhost:${PORT}`));
