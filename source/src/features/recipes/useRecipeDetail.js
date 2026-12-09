import { computed, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../../core/auth/auth_store";
import { apiRequest } from "../../core/http/api_client";

/**
 * Логика загрузки карточки рецепта, переключения избранного и покупки.
 */
export function useRecipeDetail() {
  const router = useRouter();
  const { user } = useAuthStore();
  const recipe = ref(null);
  const activeImage = ref("");
  const errorText = ref("");
  let requestSeq = 0;

  const isOwner = computed(() => (
    Boolean(recipe.value && user.value && recipe.value.user_id === user.value.id)
  ));
  const canBuy = computed(() => (
    Boolean(recipe.value && Number(recipe.value.price) > 0 && !recipe.value.is_purchased)
  ));

  const loadDetail = async (id) => {
    const seq = ++requestSeq;
    recipe.value = null;
    activeImage.value = "";
    errorText.value = "";
    if (!id) return;
    try {
      const data = await apiRequest(`/api/recipes/${id}`);
      if (seq !== requestSeq) return;
      recipe.value = data;
      const def = data.images?.find((i) => i.is_default) || data.images?.[0];
      activeImage.value = def ? def.url : "";
    } catch (err) {
      if (seq === requestSeq) {
        errorText.value = err.message || "Рецепт не найден";
      }
    }
  };

  const toggleFavorite = async () => {
    if (!recipe.value) return;
    if (recipe.value.is_favorite) {
      await apiRequest(`/api/favorites/${recipe.value.id}`, { method: "DELETE" });
      recipe.value.is_favorite = false;
    } else {
      await apiRequest("/api/favorites", { method: "POST", body: { recipe_id: recipe.value.id } });
      recipe.value.is_favorite = true;
    }
  };

  const buyRecipe = async () => {
    if (!recipe.value) return;
    const res = await apiRequest("/api/purchase", {
      method: "POST",
      body: { recipe_id: recipe.value.id },
    });
    const parsed = new URL(res.payment_link, window.location.origin);
    if (parsed.pathname === "/pay") {
      router.push(`${parsed.pathname}${parsed.search}`);
    } else {
      window.location.href = res.payment_link;
    }
  };

  return { recipe, activeImage, errorText, isOwner, canBuy, loadDetail, toggleFavorite, buyRecipe };
}
