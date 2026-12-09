<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "../../core/auth/auth_store";
import { apiRequest, resolveMediaUrl } from "../../core/http/api_client";

const route = useRoute();
const router = useRouter();
const { user } = useAuthStore();
const recipe = ref(null);
const activeImage = ref("");
const errorText = ref("");

const isOwner = computed(() => recipe.value && user.value && recipe.value.user_id === user.value.id);
const canBuy = computed(() => recipe.value && Number(recipe.value.price) > 0 && !recipe.value.is_purchased);

const loadDetail = async () => {
  try {
    const data = await apiRequest(`/api/recipes/${route.params.id}`);
    recipe.value = data;
    const def = data.images?.find((i) => i.is_default) || data.images?.[0];
    activeImage.value = def ? def.url : "";
  } catch (err) {
    errorText.value = err.message || "Рецепт не найден";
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
  const res = await apiRequest("/api/purchase", { method: "POST", body: { recipe_id: recipe.value.id } });
  const parsed = new URL(res.payment_link, window.location.origin);
  if (parsed.pathname === "/pay") {
    router.push(`${parsed.pathname}${parsed.search}`);
  } else {
    window.location.href = res.payment_link;
  }
};

onMounted(loadDetail);
</script>

<template>
  <section v-if="recipe" class="panel-surface">
    <div class="page-header">
      <h1 class="page-title">{{ recipe.title }}</h1>
      <div class="chip-list">
        <button type="button" class="btn btn-secondary-soft" @click="toggleFavorite">
          {{ recipe.is_favorite ? "Убрать из избранного" : "В избранное" }}
        </button>
        <button v-if="canBuy" type="button" class="btn btn-primary" @click="buyRecipe">
          Купить за {{ recipe.price }} ₽
        </button>
        <router-link v-if="isOwner" :to="`/recipes/${recipe.id}/edit`" class="btn btn-secondary-soft">
          Редактировать
        </router-link>
      </div>
    </div>
    <div class="recipe-meta">
      <span>{{ recipe.category?.name }}</span>
      <span>{{ recipe.formatted_time }}</span>
      <span>{{ recipe.difficulty }}</span>
      <span v-if="Number(recipe.price) > 0">{{ recipe.price }} ₽</span>
    </div>
    <div v-if="recipe.images?.length" class="detail-gallery">
      <img v-if="activeImage" :src="resolveMediaUrl(activeImage)" :alt="recipe.title" class="detail-hero">
      <div class="thumb-strip">
        <button
          v-for="img in recipe.images"
          :key="img.id"
          type="button"
          class="thumb-btn"
          :class="{ 'is-active': img.url === activeImage }"
          @click="activeImage = img.url"
        >
          <img :src="resolveMediaUrl(img.thumbnail)" :alt="recipe.title">
        </button>
      </div>
    </div>
    <p>{{ recipe.description }}</p>
    <h2 class="modal-title">Ингредиенты</h2>
    <ul>
      <li v-for="ing in recipe.ingredients" :key="ing.id">{{ ing.title }} — {{ ing.quantity }} {{ ing.unit }}</li>
    </ul>
    <h2 class="modal-title">Шаги приготовления</h2>
    <ol>
      <li v-for="step in recipe.steps" :key="step.id">
        <strong>{{ step.title }}:</strong> {{ step.description }}
      </li>
    </ol>
  </section>
  <div v-else-if="errorText" class="panel-surface field-error">{{ errorText }}</div>
</template>
