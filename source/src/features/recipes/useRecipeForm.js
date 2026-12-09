import { reactive, ref } from "vue";
import { apiRequest } from "../../core/http/api_client";
import { validateRecipeClient } from "../../core/validation/validators";
import {
  applyLoadedRecipe,
  buildRecipeFormData,
  createEmptyRecipeForm,
  omitErrorKey,
  omitErrorPrefix,
} from "./recipe_form_payload";
import { useRecipeImages } from "./useRecipeImages";

/**
 * Логика загрузки справочников, сброса состояния, изображений и отправки формы.
 */
export function useRecipeForm() {
  const categories = ref([]);
  const allIngredients = ref([]);
  const errors = ref({});
  const isSubmitting = ref(false);
  const isRecipeLoaded = ref(false);
  const form = reactive(createEmptyRecipeForm());

  const clearFieldError = (field) => {
    errors.value = omitErrorKey(errors.value, field);
  };

  const clearListErrors = (prefix) => {
    errors.value = omitErrorPrefix(errors.value, prefix);
  };

  const imagesState = useRecipeImages(clearFieldError);

  const resetForm = () => {
    imagesState.resetImages();
    Object.assign(form, createEmptyRecipeForm());
    errors.value = {};
    isSubmitting.value = false;
    isRecipeLoaded.value = false;
  };

  const loadDictionaries = async () => {
    const [catRes, ingRes] = await Promise.all([
      apiRequest("/api/categories"),
      apiRequest("/api/ingredients"),
    ]);
    categories.value = catRes.data || [];
    allIngredients.value = ingRes.data || [];
  };

  const loadRecipe = async (id, currentUserId, isStale = () => false) => {
    const data = await apiRequest(`/api/recipes/${id}`);
    if (isStale()) return;
    if (currentUserId && data.user_id !== currentUserId) {
      throw new Error("Редактирование чужих рецептов запрещено.");
    }
    applyLoadedRecipe(form, data);
    imagesState.setExistingImages(data.images);
    isRecipeLoaded.value = true;
  };

  const submitForm = async (recipeId) => {
    errors.value = validateRecipeClient(form, imagesState.countTotalImages());
    if (Object.keys(errors.value).length) return null;
    const fd = buildRecipeFormData(
      form,
      imagesState.newImages.value,
      imagesState.deleteIds.value,
      imagesState.defaultChoice.value,
    );
    isSubmitting.value = true;
    try {
      const path = recipeId ? `/api/recipes/${recipeId}` : "/api/recipes";
      const method = recipeId ? "PUT" : "POST";
      return await apiRequest(path, { method, body: fd, isFormData: true });
    } catch (err) {
      errors.value = err.errors || {};
      throw err;
    } finally {
      isSubmitting.value = false;
    }
  };

  return {
    form, categories, allIngredients, errors, isSubmitting, isRecipeLoaded,
    ...imagesState,
    loadDictionaries, loadRecipe, submitForm, resetForm, clearFieldError, clearListErrors,
  };
}
