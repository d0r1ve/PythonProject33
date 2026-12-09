import { createRouter, createWebHistory } from "vue-router";
import { getToken } from "../core/auth/auth_store";
import LoginView from "../features/auth/LoginView.vue";
import RegisterView from "../features/auth/RegisterView.vue";
import CatalogView from "../features/catalog/CatalogView.vue";
import RecipeDetailView from "../features/recipes/RecipeDetailView.vue";
import MyRecipesView from "../features/recipes/MyRecipesView.vue";
import RecipeFormView from "../features/recipes/RecipeFormView.vue";
import FavoritesView from "../features/favorites/FavoritesView.vue";
import PurchasesView from "../features/purchases/PurchasesView.vue";
import ConstructorView from "../features/constructor/ConstructorView.vue";
import PaymentEmulationView from "../features/purchases/PaymentEmulationView.vue";

const routes = [
  { path: "/login", name: "login", component: LoginView, meta: { public: true } },
  { path: "/register", name: "register", component: RegisterView, meta: { public: true } },
  { path: "/", name: "catalog", component: CatalogView },
  { path: "/recipes/create", name: "recipe-create", component: RecipeFormView },
  { path: "/recipes/:id", name: "recipe-detail", component: RecipeDetailView },
  { path: "/recipes/:id/edit", name: "recipe-edit", component: RecipeFormView },
  { path: "/my-recipes", name: "my-recipes", component: MyRecipesView },
  { path: "/favorites", name: "favorites", component: FavoritesView },
  { path: "/purchases", name: "purchases", component: PurchasesView },
  { path: "/constructor", name: "constructor", component: ConstructorView },
  { path: "/pay", name: "pay", component: PaymentEmulationView },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

/**
 * Навигационный guard: защищённые страницы недоступны без токена в localStorage.
 */
router.beforeEach((to) => {
  const token = getToken();
  if (!to.meta.public && !token) {
    return { name: "login" };
  }
  if ((to.name === "login" || to.name === "register") && token) {
    return { name: "catalog" };
  }
  return true;
});

export default router;
