import { reactive, ref } from "vue";
import { apiRequest } from "../../core/http/api_client";
import { validateRecipeClient } from "../../core/validation/validators";

/**
 * Логика загрузки справочников, изображений и отправки формы создания/правки рецепта.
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

  const form = reactive({
    title: "",
    description: "",
    cooking_time: "",
    difficulty: "",
    price: "",
    category_id: "",
    ingredients: [],
    steps: [{ title: "", description: "" }],
  });

  const loadDictionaries = async () => {
    const [catRes, ingRes] = await Promise.all([
      apiRequest("/api/categories"),
      apiRequest("/api/ingredients"),
    ]);
    categories.value = catRes.data || [];
    allIngredients.value = ingRes.data || [];
  };

  const loadRecipe = async (id, currentUserId) => {
    const data = await apiRequest(`/api/recipes/${id}`);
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
      ingredients: (data.ingredients || []).map((i) => ({ id: i.id, quantity: i.quantity, unit: i.unit })),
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
    const fd = new FormData();
    ["title", "description", "cooking_time", "difficulty", "price", "category_id"].forEach((k) => {
      fd.append(k, String(form[k] ?? ""));
    });
    fd.append("ingredients", JSON.stringify(form.ingredients.filter((i) => i.id)));
    fd.append("steps", JSON.stringify(form.steps));
    fd.append("default_image_choice", defaultChoice.value);
    if (defaultChoice.value.startsWith("new:")) {
      fd.append("default_image_index", defaultChoice.value.split(":")[1]);
    }
    if (deleteIds.value.length) fd.append("delete_image_ids", JSON.stringify(deleteIds.value));
    newImages.value.forEach((item) => fd.append("images[]", item.file));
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
    deleteIds, defaultChoice, errors, isSubmitting, loadDictionaries, loadRecipe, submitForm,
  };
}
