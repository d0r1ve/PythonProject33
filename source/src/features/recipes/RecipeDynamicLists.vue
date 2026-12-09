<script setup>
import AppSelect from "../../ui/components/AppSelect.vue";

defineProps({
  form: { type: Object, required: true },
  allIngredients: { type: Array, required: true },
  errors: { type: Object, required: true },
});

const units = [
  { value: "шт", label: "шт" },
  { value: "л", label: "л" },
  { value: "кг", label: "кг" },
  { value: "мг", label: "мг" },
  { value: "ст.л.", label: "ст.л." },
];
</script>

<template>
  <div class="field-group">
    <div class="page-header">
      <h2 class="modal-title">Ингредиенты</h2>
      <button type="button" class="btn btn-secondary-soft" @click="form.ingredients.push({ id: '', quantity: 1, unit: 'шт' })">
        + Ингредиент
      </button>
    </div>
    <div v-for="(item, idx) in form.ingredients" :key="idx" class="filters-bar">
      <AppSelect
        v-model="item.id"
        soft
        :invalid="Boolean(errors[`ingredients.${idx}.id`])"
        :options="allIngredients.map((i) => ({ value: i.id, label: i.title }))"
        placeholder="Ингредиент"
      />
      <input v-model="item.quantity" type="number" step="0.01" min="0.01" class="input" :class="{ 'is-invalid': errors[`ingredients.${idx}.quantity`] }">
      <AppSelect v-model="item.unit" soft :options="units" />
      <button type="button" class="icon-btn" aria-label="Удалить" @click="form.ingredients.splice(idx, 1)">
        <span class="material-symbols-rounded">delete</span>
      </button>
    </div>
  </div>
  <div class="field-group">
    <div class="page-header">
      <h2 class="modal-title">Шаги приготовления</h2>
      <button type="button" class="btn btn-secondary-soft" @click="form.steps.push({ title: '', description: '' })">
        + Шаг
      </button>
    </div>
    <div v-for="(step, idx) in form.steps" :key="idx" class="filters-bar">
      <div class="field-group">
        <input v-model="step.title" type="text" placeholder="Заголовок (до 40)" class="input" :class="{ 'is-invalid': errors[`steps.${idx}.title`] }">
        <span v-for="msg in errors[`steps.${idx}.title`]" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <div class="field-group">
        <input v-model="step.description" type="text" placeholder="Описание (до 255)" class="input" :class="{ 'is-invalid': errors[`steps.${idx}.description`] }">
        <span v-for="msg in errors[`steps.${idx}.description`]" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <button type="button" class="icon-btn" aria-label="Удалить шаг" @click="form.steps.splice(idx, 1)">
        <span class="material-symbols-rounded">delete</span>
      </button>
    </div>
  </div>
</template>
