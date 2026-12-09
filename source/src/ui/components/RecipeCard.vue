<script setup>
import { resolveMediaUrl } from "../../core/http/api_client";

defineProps({
  recipe: { type: Object, required: true },
});
</script>

<template>
  <article class="recipe-card">
    <img
      v-if="recipe.default_image"
      :src="resolveMediaUrl(recipe.default_image)"
      :alt="recipe.title"
      class="recipe-thumb"
    >
    <div class="recipe-card-body">
      <router-link :to="`/recipes/${recipe.id}`" class="recipe-card-title">
        {{ recipe.title }}
      </router-link>
      <p class="recipe-card-desc">{{ recipe.description }}</p>
      <div class="recipe-meta">
        <span>{{ recipe.formatted_time }}</span>
        <span>{{ recipe.difficulty }}</span>
        <span v-if="Number(recipe.price) > 0">{{ recipe.price }} ₽</span>
        <span v-else>Бесплатно</span>
      </div>
      <div class="recipe-card-actions">
        <slot name="actions">
          <router-link :to="`/recipes/${recipe.id}`" class="btn btn-secondary-soft">
            Подробнее
          </router-link>
        </slot>
      </div>
    </div>
  </article>
</template>
