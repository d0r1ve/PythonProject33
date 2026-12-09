<script setup>
import { computed, onMounted, ref } from "vue";
import { apiRequest } from "../../core/http/api_client";
import RecipeCard from "../../ui/components/RecipeCard.vue";

const availableIngredients = ref([]);
const selectedIngredients = ref([]);
const matchedRecipes = ref([]);
const isDragOver = ref(false);
const draggedId = ref(null);

const remainingIngredients = computed(() => {
  const chosenIds = new Set(selectedIngredients.value.map((i) => i.id));
  return availableIngredients.value.filter((i) => !chosenIds.has(i.id));
});

const refreshSearch = async () => {
  if (!selectedIngredients.value.length) {
    matchedRecipes.value = [];
    return;
  }
  const qs = new URLSearchParams({ per_page: "20" });
  selectedIngredients.value.forEach((ing) => qs.append("ingredients[]", String(ing.id)));
  const res = await apiRequest(`/api/recipes?${qs.toString()}`);
  matchedRecipes.value = res.data || [];
};

const addIngredient = async (ing) => {
  if (selectedIngredients.value.some((i) => i.id === ing.id)) return;
  selectedIngredients.value = [...selectedIngredients.value, ing];
  await refreshSearch();
};

const removeIngredient = async (ingId) => {
  selectedIngredients.value = selectedIngredients.value.filter((i) => i.id !== ingId);
  await refreshSearch();
};

const onDragStart = (event, ing) => {
  draggedId.value = ing.id;
  event.dataTransfer?.setData("text/plain", String(ing.id));
};

const onDrop = async (event) => {
  isDragOver.value = false;
  const raw = event.dataTransfer?.getData("text/plain") || draggedId.value;
  const found = availableIngredients.value.find((i) => String(i.id) === String(raw));
  draggedId.value = null;
  if (found) await addIngredient(found);
};

onMounted(async () => {
  const res = await apiRequest("/api/ingredients");
  availableIngredients.value = res.data || [];
});
</script>

<template>
  <header class="page-header">
    <h1 class="page-title">Конструктор рецептов</h1>
  </header>
  <div class="constructor-split">
    <section class="panel-surface">
      <h2 class="modal-title">Ингредиенты</h2>
      <div class="chip-list">
        <button
          v-for="ing in remainingIngredients"
          :key="ing.id"
          type="button"
          draggable="true"
          class="ingredient-chip"
          @dragstart="onDragStart($event, ing)"
          @click="addIngredient(ing)"
        >
          <span>{{ ing.title }}</span>
        </button>
      </div>
    </section>
    <section
      class="panel-surface drop-zone"
      :class="{ 'is-dragover': isDragOver }"
      @dragover.prevent="isDragOver = true"
      @dragleave="isDragOver = false"
      @drop.prevent="onDrop"
    >
      <h2 class="modal-title">Выбранные ингредиенты</h2>
      <div v-if="selectedIngredients.length" class="chip-list">
        <span v-for="ing in selectedIngredients" :key="ing.id" class="ingredient-chip">
          <span>{{ ing.title }}</span>
          <button type="button" class="icon-btn" aria-label="Убрать" @click="removeIngredient(ing.id)">
            <span class="material-symbols-rounded">close</span>
          </button>
        </span>
      </div>
      <span v-else class="field-label">Перетащите ингредиенты сюда или нажмите на нужные.</span>
    </section>
  </div>
  <section v-if="selectedIngredients.length">
    <div v-if="matchedRecipes.length" class="recipes-grid">
      <RecipeCard v-for="recipe in matchedRecipes" :key="recipe.id" :recipe="recipe" />
    </div>
    <div v-else class="panel-surface">Рецепты со всеми выбранными ингредиентами не найдены.</div>
  </section>
</template>
