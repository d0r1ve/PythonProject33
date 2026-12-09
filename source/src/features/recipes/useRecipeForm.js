import { reactive, ref } from "vue";
import { apiRequest } from "../../core/http/api_client";
import { validateRecipeClient } from "../../core/validation/validators";
import { buildRecipeFormData, createEmptyRecipeForm } from "./recipe_form_payload";

/**
 * Логика загрузки справочников, сброса состояния, изображений и отправки формы.
 */
export function useRecipeForm() {
  const categories = ref([]);
  const allIngredients = ref([]);
  const existingImages = ref([]);
  const newImages = ref([]);
  const deleteIds = ref([]);
  const defaultChoice = ref("new:0");
  const errors = ref({});
  const isSubmitting = ref(false);
  const dictionariesLoaded = ref(false);

  const form = reactive(createEmptyRecipeForm());

  const revokeNewPreviews = () => {
    newImages.value.forEach((item) => {
      if (item.previewUrl) URL.revokeObjectURL(item.previewUrl);
    });
  };

  const resetForm = () => {
    revokeNewPreviews();
    Object.assign(form, createEmptyRecipeForm());
    existingImages.value = [];
    newImages.value = [];
    deleteIds.value = [];
    defaultChoice.value = "new:0";
    errors.value = {};
    isSubmitting.value = false;
  };

  const loadDictionaries = async () => {
    if (dictionariesLoaded.value) return;
    const [catRes, ingRes] = await Promise.all([
      apiRequest("/api/categories"),
      apiRequest("/api/ingredients"),
    ]);
    categories.value = catRes.data || [];
    allIngredients.value = ingRes.data || [];
    dictionariesLoaded.value = true;
  };

  const loadRecipe = async (id, currentUserId, isStale = () => false) => {
    const data = await apiRequest(`/api/recipes/${id}`);
    if (isStale()) return;
    if (currentUserId && data.user_id !== currentUserId) {
      throw new Error("Редактирование чужих рецептов запрещено.");
    }
    Object.assign(form, {
      title: data.title,
      description: data.description,
      cooking_time: data.cooking_time,
      difficulty: data.difficulty,
      price: Number(data.price) > 0 ? data.price : "",
      category_id: data.category?.id || "",
      ingredients: (data.ingredients || []).map((i) => ({
        id: i.id,
        quantity: i.quantity,
        unit: i.unit,
      })),
      steps: (data.steps || []).map((s) => ({ title: s.title, description: s.description })),
    });
    existingImages.value = data.images || [];
    const def = existingImages.value.find((i) => i.is_default);
    defaultChoice.value = def ? `existing:${def.id}` : "new:0";
  };

  const submitForm = async (recipeId) => {
    const kept = existingImages.value.filter((i) => !deleteIds.value.includes(i.id)).length;
    errors.value = validateRecipeClient(form, kept + newImages.value.length);
    if (Object.keys(errors.value).length) return null;
    const fd = buildRecipeFormData(form, newImages.value, deleteIds.value, defaultChoice.value);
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
    form, categories, allIngredients, existingImages, newImages,
    deleteIds, defaultChoice, errors, isSubmitting,
    loadDictionaries, loadRecipe, submitForm, resetForm, revokeNewPreviews,
  };
}
