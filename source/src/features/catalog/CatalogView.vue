<script setup>
import { onMounted, onUnmounted, reactive, ref } from "vue";
import { getToken } from "../../core/auth/auth_store";
import { apiRequest } from "../../core/http/api_client";
import { connectRecipeSocket } from "../../core/realtime/recipe_socket";
import { useToastStore } from "../../ui/stores/toast_store";
import CatalogFilters from "./CatalogFilters.vue";
import PaginationBar from "../../ui/components/PaginationBar.vue";
import RecipeCard from "../../ui/components/RecipeCard.vue";

const { pushRecipeToast } = useToastStore();
const recipes = ref([]);
const categories = ref([]);
const loadError = ref("");
const pagination = reactive({ currentPage: 1, lastPage: 1 });
const filters = reactive({
  category_id: "",
  difficulty: "",
  time_range: "",
  price_max: "",
  sort: "newest_desc",
});

let stopSocket = null;
let isDisposed = false;

const buildQuery = (page) => {
  const qs = new URLSearchParams({ page: String(page), per_page: "5", sort: filters.sort });
  if (filters.category_id) qs.set("category_id", String(filters.category_id));
  if (filters.difficulty) qs.set("difficulty", filters.difficulty);
  if (filters.time_range === "under_15") qs.set("time_max", "15");
  if (filters.time_range === "60_120") {
    qs.set("time_min", "60");
    qs.set("time_max", "120");
  }
  if (filters.time_range === "over_120") qs.set("time_min", "121");
  if (filters.price_max !== "" && Number(filters.price_max) > 0) {
    qs.set("price_max", String(filters.price_max));
  }
  return qs.toString();
};

const fetchCatalog = async (page = 1) => {
  if (!getToken()) return false;
  loadError.value = "";
  try {
    const res = await apiRequest(`/api/recipes?${buildQuery(page)}`);
    if (isDisposed) return false;
    recipes.value = res.data || [];
    pagination.currentPage = res.current_page || 1;
    pagination.lastPage = res.last_page || 1;
    return true;
  } catch (err) {
    loadError.value = err.message || "Не удалось загрузить каталог";
    return false;
  }
};

onMounted(async () => {
  if (!getToken()) return;
  try {
    const catRes = await apiRequest("/api/categories");
    if (isDisposed || !getToken()) return;
    categories.value = catRes.data || [];
    const ok = await fetchCatalog(1);
    if (!ok || isDisposed || !getToken()) return;
    stopSocket = connectRecipeSocket(({ id, title }) => {
      pushRecipeToast({ recipeId: id, title });
    });
  } catch {
    // Прерываем дальнейшую загрузку при ошибке авторизации или сети
  }
});

onUnmounted(() => {
  isDisposed = true;
  if (stopSocket) {
    stopSocket();
    stopSocket = null;
  }
});
</script>

<template>
  <header class="page-header">
    <h1 class="page-title">Каталог рецептов</h1>
  </header>
  <CatalogFilters :filters="filters" :categories="categories" @apply="fetchCatalog(1)" />
  <div v-if="loadError" class="panel-surface field-error">{{ loadError }}</div>
  <div v-else-if="recipes.length" class="recipes-grid">
    <RecipeCard v-for="recipe in recipes" :key="recipe.id" :recipe="recipe" />
  </div>
  <div v-else class="panel-surface">По выбранным параметрам рецепты не найдены.</div>
  <PaginationBar
    :current-page="pagination.currentPage"
    :last-page="pagination.lastPage"
    @change="fetchCatalog"
  />
</template>
