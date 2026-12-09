<script setup>
import { watch } from "vue";
import { useRoute } from "vue-router";
import { resolveMediaUrl } from "../../core/http/api_client";
import { useRecipeDetail } from "./useRecipeDetail";

const route = useRoute();
const {
  recipe, activeImage, errorText, isOwner, canBuy, loadDetail, toggleFavorite, buyRecipe,
} = useRecipeDetail();

watch(() => route.params.id, (newId) => {
  loadDetail(newId);
}, { immediate: true });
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
      <span v-else>Бесплатно</span>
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
