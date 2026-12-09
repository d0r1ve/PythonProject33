<script setup>
import AppSelect from "../../ui/components/AppSelect.vue";

const props = defineProps({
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

const onIngredientPick = (item, ingredientId) => {
  item.id = ingredientId;
  const matched = props.allIngredients.find((ing) => String(ing.id) === String(ingredientId));
  if (matched) item.unit = matched.unit;
};
</script>

<template>
  <div class="field-group">
    <div class="page-header">
      <h2 class="modal-title">Ингредиенты</h2>
      <button
        type="button"
        class="btn btn-secondary-soft"
        @click="form.ingredients.push({ id: '', quantity: 1, unit: 'шт' })"
      >
        + Ингредиент
      </button>
    </div>
    <div v-for="(item, idx) in form.ingredients" :key="idx" class="dynamic-row">
      <div class="field-group">
        <AppSelect
          :model-value="item.id"
          soft
          :invalid="Boolean(errors[`ingredients.${idx}.id`])"
          :options="allIngredients.map((i) => ({ value: i.id, label: i.title }))"
          placeholder="Ингредиент"
          @update:model-value="(val) => onIngredientPick(item, val)"
        />
        <span v-for="msg in errors[`ingredients.${idx}.id`]" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <div class="field-group">
        <input
          v-model="item.quantity"
          type="number"
          step="0.01"
          min="0.01"
          class="input"
          :class="{ 'is-invalid': errors[`ingredients.${idx}.quantity`] }"
        >
        <span v-for="msg in errors[`ingredients.${idx}.quantity`]" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <div class="field-group">
        <AppSelect
          v-model="item.unit"
          soft
          :invalid="Boolean(errors[`ingredients.${idx}.unit`])"
          :options="units"
        />
        <span v-for="msg in errors[`ingredients.${idx}.unit`]" :key="msg" class="field-error">{{ msg }}</span>
      </div>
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
    <div v-for="(step, idx) in form.steps" :key="idx" class="dynamic-row">
      <div class="field-group">
        <input
          v-model="step.title"
          type="text"
          placeholder="Заголовок (до 40)"
          class="input"
          :class="{ 'is-invalid': errors[`steps.${idx}.title`] }"
        >
        <span v-for="msg in errors[`steps.${idx}.title`]" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <div class="field-group">
        <input
          v-model="step.description"
          type="text"
          placeholder="Описание (до 255)"
          class="input"
          :class="{ 'is-invalid': errors[`steps.${idx}.description`] }"
        >
        <span v-for="msg in errors[`steps.${idx}.description`]" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <button type="button" class="icon-btn" aria-label="Удалить шаг" @click="form.steps.splice(idx, 1)">
        <span class="material-symbols-rounded">delete</span>
      </button>
    </div>
  </div>
</template>
