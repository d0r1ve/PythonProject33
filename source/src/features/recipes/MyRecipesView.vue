<script setup>
import { onMounted, ref } from "vue";
import { apiRequest } from "../../core/http/api_client";
import ConfirmModal from "../../ui/components/ConfirmModal.vue";
import PaginationBar from "../../ui/components/PaginationBar.vue";
import RecipeCard from "../../ui/components/RecipeCard.vue";

const recipes = ref([]);
const currentPage = ref(1);
const lastPage = ref(1);
const deleteTarget = ref(null);

const fetchMine = async (page = 1) => {
  const res = await apiRequest(`/api/recipes?my=1&page=${page}&per_page=5`);
  recipes.value = res.data || [];
  currentPage.value = res.current_page || 1;
  lastPage.value = res.last_page || 1;
};

const confirmDelete = async () => {
  if (!deleteTarget.value) return;
  const targetId = deleteTarget.value.id;
  await apiRequest(`/api/recipes/${targetId}`, { method: "DELETE" });
  recipes.value = recipes.value.filter((item) => item.id !== targetId);
  deleteTarget.value = null;
  if (recipes.value.length === 0 && currentPage.value > 1) {
    await fetchMine(currentPage.value - 1);
  } else if (lastPage.value > currentPage.value) {
    await fetchMine(currentPage.value);
  }
};

onMounted(() => fetchMine(1));
</script>

<template>
  <header class="page-header">
    <h1 class="page-title">Мои рецепты</h1>
    <router-link to="/recipes/create" class="btn btn-primary">Создать рецепт</router-link>
  </header>
  <div v-if="recipes.length" class="recipes-grid">
    <RecipeCard v-for="recipe in recipes" :key="recipe.id" :recipe="recipe">
      <template #actions>
        <router-link :to="`/recipes/${recipe.id}/edit`" class="btn btn-secondary-soft">
          Редактировать
        </router-link>
        <button type="button" class="btn btn-danger" @click="deleteTarget = recipe">Удалить</button>
      </template>
    </RecipeCard>
  </div>
  <div v-else class="panel-surface">Вы пока не создали ни одного рецепта.</div>
  <PaginationBar :current-page="currentPage" :last-page="lastPage" @change="fetchMine" />
  <ConfirmModal
    :open="Boolean(deleteTarget)"
    title="Удалить рецепт?"
    :message="`Вы действительно хотите удалить рецепт «${deleteTarget?.title || ''}»?`"
    @cancel="deleteTarget = null"
    @confirm="confirmDelete"
  />
</template>
