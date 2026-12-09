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
const fatalError = ref("");
let routeLoadSeq = 0;

const {
  form, categories, allIngredients, existingImages, newImages,
  deleteIds, defaultChoice, errors, isSubmitting,
  loadDictionaries, loadRecipe, submitForm, resetForm, revokeNewPreviews,
} = useRecipeForm();

const handleAddFiles = (files) => {
  files.forEach((file) => {
    newImages.value.push({ file, previewUrl: URL.createObjectURL(file) });
  });
};

const handleRemoveNew = (idx) => {
  const removed = newImages.value[idx];
  if (removed?.previewUrl) URL.revokeObjectURL(removed.previewUrl);
  newImages.value.splice(idx, 1);
};

const handleToggleDelete = (imgId) => {
  if (deleteIds.value.includes(imgId)) {
    deleteIds.value = deleteIds.value.filter((id) => id !== imgId);
  } else {
    deleteIds.value = [...deleteIds.value, imgId];
  }
};

const handleSubmit = async () => {
  fatalError.value = "";
  try {
    const saved = await submitForm(recipeId.value);
    if (saved?.id) router.push(`/recipes/${saved.id}`);
  } catch (err) {
    fatalError.value = err.message || "Ошибка сохранения рецепта";
  }
};

const initForRoute = async (id) => {
  const seq = ++routeLoadSeq;
  fatalError.value = "";
  resetForm();
  try {
    const me = user.value || (await loadMe());
    await loadDictionaries();
    if (seq !== routeLoadSeq) return;
    if (id) {
      await loadRecipe(id, me?.id, () => seq !== routeLoadSeq);
    }
  } catch (err) {
    if (seq === routeLoadSeq) {
      fatalError.value = err.message || "Доступ запрещён";
    }
  }
};

watch(() => route.params.id, (newId) => {
  initForRoute(newId || null);
}, { immediate: true });

onUnmounted(() => {
  routeLoadSeq += 1;
  revokeNewPreviews();
});
</script>

<template>
  <header class="page-header">
    <h1 class="page-title">{{ recipeId ? "Редактировать рецепт" : "Создать рецепт" }}</h1>
  </header>
  <form class="panel-surface" @submit.prevent="handleSubmit" novalidate>
    <RecipeFormFields :form="form" :categories="categories" :errors="errors" />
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
    <RecipeDynamicLists :form="form" :all-ingredients="allIngredients" :errors="errors" />
    <span v-if="fatalError" class="field-error">{{ fatalError }}</span>
    <div class="modal-actions">
      <button type="submit" class="btn btn-primary" :disabled="isSubmitting">Сохранить</button>
    </div>
  </form>
</template>
