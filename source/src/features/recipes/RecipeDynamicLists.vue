<script setup>
import RecipeIngredientsList from "./RecipeIngredientsList.vue";
import RecipeStepsList from "./RecipeStepsList.vue";

defineProps({
  form: { type: Object, required: true },
  allIngredients: { type: Array, required: true },
  errors: { type: Object, required: true },
  onClearError: { type: Function, default: () => {} },
  onClearListErrors: { type: Function, default: () => {} },
});
</script>

<template>
  <RecipeIngredientsList
    :form="form"
    :all-ingredients="allIngredients"
    :errors="errors"
    :on-clear-error="onClearError"
    :on-clear-list-errors="onClearListErrors"
  />
  <RecipeStepsList
    :form="form"
    :errors="errors"
    :on-clear-error="onClearError"
    :on-clear-list-errors="onClearListErrors"
  />
</template>
