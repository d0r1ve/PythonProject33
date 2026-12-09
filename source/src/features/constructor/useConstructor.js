import { computed, ref } from "vue";
import { apiRequest } from "../../core/http/api_client";

/**
 * Управляет списком доступных ингредиентов и подбором рецептов по совпадению всех.
 */
export function useConstructor() {
  const availableIngredients = ref([]);
  const selectedIngredients = ref([]);
  const matchedRecipes = ref([]);
  let searchSeq = 0;

  const remainingIngredients = computed(() => {
    const chosenIds = new Set(selectedIngredients.value.map((i) => i.id));
    return availableIngredients.value.filter((i) => !chosenIds.has(i.id));
  });

  const refreshSearch = async () => {
    const seq = ++searchSeq;
    if (!selectedIngredients.value.length) {
      matchedRecipes.value = [];
      return;
    }
    const qs = new URLSearchParams({ per_page: "20" });
    selectedIngredients.value.forEach((ing) => qs.append("ingredients[]", String(ing.id)));
    const res = await apiRequest(`/api/recipes?${qs.toString()}`);
    if (seq === searchSeq) {
      matchedRecipes.value = res.data || [];
    }
  };

  const addIngredient = async (ing) => {
    if (!ing || selectedIngredients.value.some((i) => i.id === ing.id)) return;
    selectedIngredients.value = [...selectedIngredients.value, ing];
    await refreshSearch();
  };

  const removeIngredient = async (ingId) => {
    selectedIngredients.value = selectedIngredients.value.filter((i) => i.id !== ingId);
    await refreshSearch();
  };

  const loadIngredients = async () => {
    const res = await apiRequest("/api/ingredients");
    availableIngredients.value = res.data || [];
  };

  return {
    availableIngredients,
    selectedIngredients,
    matchedRecipes,
    remainingIngredients,
    addIngredient,
    removeIngredient,
    loadIngredients,
  };
}
