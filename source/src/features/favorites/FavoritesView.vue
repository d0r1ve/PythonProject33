<script setup>
import { onMounted, ref } from "vue";
import { apiRequest } from "../../core/http/api_client";
import RecipeCard from "../../ui/components/RecipeCard.vue";

const recipes = ref([]);

const loadFavorites = async () => {
  const res = await apiRequest("/api/favorites");
  recipes.value = res.data || [];
};

const removeFavorite = async (recipeId) => {
  await apiRequest(`/api/favorites/${recipeId}`, { method: "DELETE" });
  recipes.value = recipes.value.filter((item) => item.id !== recipeId);
};

onMounted(loadFavorites);
</script>

<template>
  <header class="page-header">
    <h1 class="page-title">Избранное</h1>
  </header>
  <div v-if="recipes.length" class="recipes-grid">
    <RecipeCard v-for="recipe in recipes" :key="recipe.id" :recipe="recipe">
      <template #actions>
        <router-link :to="`/recipes/${recipe.id}`" class="btn btn-secondary-soft">Открыть</router-link>
        <button type="button" class="btn btn-secondary-soft" @click="removeFavorite(recipe.id)">Удалить</button>
      </template>
    </RecipeCard>
  </div>
  <div v-else class="panel-surface">Список избранного пока пуст.</div>
</template>
