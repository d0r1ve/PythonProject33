<script setup>
import { onMounted, ref } from "vue";
import { useConstructor } from "./useConstructor";
import AppIcon from "../../ui/components/AppIcon.vue";
import RecipeCard from "../../ui/components/RecipeCard.vue";

const {
  availableIngredients, selectedIngredients, matchedRecipes,
  remainingIngredients, addIngredient, removeIngredient, loadIngredients,
} = useConstructor();

const isDragOver = ref(false);
const draggedId = ref(null);

const onDragStart = (event, ing) => {
  draggedId.value = ing.id;
  event.dataTransfer?.setData("text/plain", String(ing.id));
};

const onDragLeave = (event) => {
  if (!event.currentTarget.contains(event.relatedTarget)) {
    isDragOver.value = false;
  }
};

const onDrop = async (event) => {
  isDragOver.value = false;
  const raw = event.dataTransfer?.getData("text/plain") || draggedId.value;
  const found = availableIngredients.value.find((i) => String(i.id) === String(raw));
  draggedId.value = null;
  if (found) await addIngredient(found);
};

onMounted(loadIngredients);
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
      @dragleave="onDragLeave"
      @drop.prevent="onDrop"
    >
      <h2 class="modal-title">Выбранные ингредиенты</h2>
      <div v-if="selectedIngredients.length" class="chip-list">
        <span v-for="ing in selectedIngredients" :key="ing.id" class="ingredient-chip">
          <span>{{ ing.title }}</span>
          <button type="button" class="icon-btn" aria-label="Убрать" @click="removeIngredient(ing.id)">
            <AppIcon name="close" :size="18" />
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
