<script setup>
import AppIcon from "../../ui/components/AppIcon.vue";
import AppSelect from "../../ui/components/AppSelect.vue";

const props = defineProps({
  form: { type: Object, required: true },
  allIngredients: { type: Array, required: true },
  errors: { type: Object, required: true },
  onClearError: { type: Function, default: () => {} },
  onClearListErrors: { type: Function, default: () => {} },
});

const units = [
  { value: "шт", label: "шт" },
  { value: "л", label: "л" },
  { value: "кг", label: "кг" },
  { value: "мг", label: "мг" },
  { value: "ст.л.", label: "ст.л." },
];

const addRow = () => {
  props.form.ingredients.push({ id: "", quantity: 1, unit: "шт" });
  props.onClearError("ingredients");
};

const removeRow = (idx) => {
  props.form.ingredients.splice(idx, 1);
  props.onClearListErrors("ingredients");
};

const onIngredientPick = (item, ingredientId, idx) => {
  item.id = ingredientId;
  const matched = props.allIngredients.find((ing) => String(ing.id) === String(ingredientId));
  if (matched) item.unit = matched.unit;
  props.onClearError(`ingredients.${idx}.id`);
  props.onClearError(`ingredients.${idx}.unit`);
};
</script>

<template>
  <div class="field-group">
    <div class="page-header">
      <h2 class="modal-title">Ингредиенты</h2>
      <button type="button" class="btn btn-secondary-soft" @click="addRow">+ Ингредиент</button>
    </div>
    <span v-for="msg in errors.ingredients" :key="msg" class="field-error">{{ msg }}</span>
    <div v-for="(item, idx) in form.ingredients" :key="idx" class="dynamic-row">
      <div class="field-group">
        <AppSelect
          :model-value="item.id"
          soft
          :invalid="Boolean(errors[`ingredients.${idx}.id`])"
          :options="allIngredients.map((i) => ({ value: i.id, label: i.title }))"
          placeholder="Ингредиент"
          @update:model-value="(val) => onIngredientPick(item, val, idx)"
        />
        <span
          v-for="msg in errors[`ingredients.${idx}.id`]"
          :key="msg"
          class="field-error"
        >{{ msg }}</span>
      </div>
      <div class="field-group">
        <input
          v-model="item.quantity"
          type="number"
          step="0.01"
          min="0.01"
          class="input"
          :class="{ 'is-invalid': errors[`ingredients.${idx}.quantity`] }"
          @input="onClearError(`ingredients.${idx}.quantity`)"
        >
        <span
          v-for="msg in errors[`ingredients.${idx}.quantity`]"
          :key="msg"
          class="field-error"
        >{{ msg }}</span>
      </div>
      <div class="field-group">
        <AppSelect
          v-model="item.unit"
          soft
          :invalid="Boolean(errors[`ingredients.${idx}.unit`])"
          :options="units"
          @update:model-value="onClearError(`ingredients.${idx}.unit`)"
        />
        <span
          v-for="msg in errors[`ingredients.${idx}.unit`]"
          :key="msg"
          class="field-error"
        >{{ msg }}</span>
      </div>
      <button type="button" class="icon-btn" aria-label="Удалить" @click="removeRow(idx)">
        <AppIcon name="delete" />
      </button>
    </div>
  </div>
</template>
