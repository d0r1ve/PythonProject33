<script setup>
import AppSelect from "../../ui/components/AppSelect.vue";

const props = defineProps({
  form: { type: Object, required: true },
  categories: { type: Array, required: true },
  errors: { type: Object, required: true },
  onClearError: { type: Function, default: () => {} },
});

const difficultyOptions = [
  { value: "легко", label: "легко" },
  { value: "средне", label: "средне" },
  { value: "сложно", label: "сложно" },
];
</script>

<template>
  <div class="filters-bar">
    <div class="field-group">
      <label class="field-label">Название (до 20 символов)</label>
      <input
        v-model="form.title"
        type="text"
        class="input"
        :class="{ 'is-invalid': errors.title }"
        @input="onClearError('title')"
      >
      <span v-for="msg in errors.title" :key="msg" class="field-error">{{ msg }}</span>
    </div>
    <div class="field-group">
      <label class="field-label">Категория</label>
      <AppSelect
        :model-value="form.category_id"
        soft
        :invalid="Boolean(errors.category_id)"
        :options="categories.map((c) => ({ value: c.id, label: c.name }))"
        placeholder="Выберите категорию"
        @update:model-value="(val) => { form.category_id = val; onClearError('category_id'); }"
      />
      <span v-for="msg in errors.category_id" :key="msg" class="field-error">{{ msg }}</span>
    </div>
    <div class="field-group">
      <label class="field-label">Время (минут)</label>
      <input
        v-model="form.cooking_time"
        type="number"
        min="1"
        class="input"
        :class="{ 'is-invalid': errors.cooking_time }"
        @input="onClearError('cooking_time')"
      >
      <span v-for="msg in errors.cooking_time" :key="msg" class="field-error">{{ msg }}</span>
    </div>
    <div class="field-group">
      <label class="field-label">Сложность</label>
      <AppSelect
        :model-value="form.difficulty"
        soft
        :invalid="Boolean(errors.difficulty)"
        :options="difficultyOptions"
        placeholder="Сложность"
        @update:model-value="(val) => { form.difficulty = val; onClearError('difficulty'); }"
      />
      <span v-for="msg in errors.difficulty" :key="msg" class="field-error">{{ msg }}</span>
    </div>
    <div class="field-group">
      <label class="field-label">Цена (0/пусто или > 100)</label>
      <input
        v-model="form.price"
        type="number"
        step="0.01"
        class="input"
        :class="{ 'is-invalid': errors.price }"
        @input="onClearError('price')"
      >
      <span v-for="msg in errors.price" :key="msg" class="field-error">{{ msg }}</span>
    </div>
  </div>
  <div class="field-group">
    <label class="field-label">Описание (50–250 символов)</label>
    <textarea
      v-model="form.description"
      rows="3"
      class="textarea"
      :class="{ 'is-invalid': errors.description }"
      @input="onClearError('description')"
    />
    <span v-for="msg in errors.description" :key="msg" class="field-error">{{ msg }}</span>
  </div>
</template>
