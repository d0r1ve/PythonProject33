<script setup>
import { computed, onUnmounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "../../core/auth/auth_store";
import { useRecipeForm } from "./useRecipeForm";
import RecipeFormFields from "./RecipeFormFields.vue";
import RecipeImagesPicker from "./RecipeImagesPicker.vue";
import RecipeDynamicLists from "./RecipeDynamicLists.vue";

const route = useRoute();
const router = useRouter();
const { user, loadMe } = useAuthStore();
const recipeId = computed(() => route.params.id || null);
const loadError = ref("");
const submitError = ref("");
let routeLoadSeq = 0;

const {
  form, categories, allIngredients, existingImages, newImages,
  deleteIds, defaultChoice, errors, isSubmitting, isRecipeLoaded,
  handleAddFiles, handleRemoveNew, handleToggleDelete,
  loadDictionaries, loadRecipe, submitForm, resetForm, revokeNewPreviews,
  clearFieldError, clearListErrors,
} = useRecipeForm();

const canShowForm = computed(() => !recipeId.value || (isRecipeLoaded.value && !loadError.value));

const handleSubmit = async () => {
  submitError.value = "";
  try {
    const saved = await submitForm(recipeId.value);
    if (saved?.id) router.push(`/recipes/${saved.id}`);
  } catch (err) {
    submitError.value = err.message || "Ошибка сохранения рецепта";
  }
};

const initForRoute = async (id) => {
  const seq = ++routeLoadSeq;
  loadError.value = "";
  submitError.value = "";
  resetForm();
  try {
    const me = user.value || (await loadMe());
    await loadDictionaries();
    if (seq !== routeLoadSeq) return;
    if (id) await loadRecipe(id, me?.id, () => seq !== routeLoadSeq);
  } catch (err) {
    if (seq === routeLoadSeq) loadError.value = err.message || "Доступ запрещён";
  }
};

watch(() => route.params.id, (newId) => initForRoute(newId || null), { immediate: true });
onUnmounted(() => {
  routeLoadSeq += 1;
  revokeNewPreviews();
});
</script>

<template>
  <header class="page-header">
    <h1 class="page-title">{{ recipeId ? "Редактировать рецепт" : "Создать рецепт" }}</h1>
  </header>
  <div v-if="loadError" class="panel-surface field-error">{{ loadError }}</div>
  <div v-else-if="recipeId && !isRecipeLoaded" class="panel-surface">Загрузка рецепта...</div>
  <form v-if="canShowForm" class="panel-surface" @submit.prevent="handleSubmit" novalidate>
    <RecipeFormFields
      :form="form"
      :categories="categories"
      :errors="errors"
      :on-clear-error="clearFieldError"
    />
    <RecipeImagesPicker
      v-model:default-choice="defaultChoice"
      :existing-images="existingImages"
      :new-images="newImages"
      :delete-ids="deleteIds"
      :errors="errors"
      @add-files="handleAddFiles"
      @toggle-delete="handleToggleDelete"
      @remove-new="handleRemoveNew"
    />
    <RecipeDynamicLists
      :form="form"
      :all-ingredients="allIngredients"
      :errors="errors"
      :on-clear-error="clearFieldError"
      :on-clear-list-errors="clearListErrors"
    />
    <div class="modal-actions">
      <span v-if="submitError" class="field-error">{{ submitError }}</span>
      <button type="submit" class="btn btn-primary" :disabled="isSubmitting">Сохранить</button>
    </div>
  </form>
</template>
