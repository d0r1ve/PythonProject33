<script setup>
import { computed, onUnmounted } from "vue";
import AppSelect from "../../ui/components/AppSelect.vue";

const props = defineProps({
  filters: { type: Object, required: true },
  categories: { type: Array, required: true },
});

const emit = defineEmits(["apply"]);
let priceDebounceTimer = null;

const categoryOptions = computed(() => [
  { value: "", label: "Все категории" },
  ...props.categories.map((c) => ({ value: c.id, label: c.name })),
]);

const difficultyOpts = [
  { value: "", label: "Любая сложность" },
  { value: "легко", label: "легко" },
  { value: "средне", label: "средне" },
  { value: "сложно", label: "сложно" },
];

const timeOpts = [
  { value: "", label: "Любое время" },
  { value: "under_15", label: "До 15 мин" },
  { value: "60_120", label: "60–120 мин" },
  { value: "over_120", label: "Свыше 120 мин" },
];

const sortOpts = [
  { value: "newest_desc", label: "Сначала новые" },
  { value: "newest_asc", label: "Сначала старые" },
  { value: "time_asc", label: "Время: по возрастанию" },
  { value: "time_desc", label: "Время: по убыванию" },
];

const clearPriceTimer = () => {
  if (priceDebounceTimer !== null) {
    clearTimeout(priceDebounceTimer);
    priceDebounceTimer = null;
  }
};

const onPriceInput = () => {
  clearPriceTimer();
  priceDebounceTimer = setTimeout(() => {
    priceDebounceTimer = null;
    emit("apply");
  }, 350);
};

const onPriceChange = () => {
  clearPriceTimer();
  emit("apply");
};

onUnmounted(clearPriceTimer);
</script>

<template>
  <div class="filters-bar">
    <div class="field-group">
      <label class="field-label">Категория</label>
      <AppSelect v-model="filters.category_id" :options="categoryOptions" @update:model-value="emit('apply')" />
    </div>
    <div class="field-group">
      <label class="field-label">Сложность</label>
      <AppSelect v-model="filters.difficulty" :options="difficultyOpts" @update:model-value="emit('apply')" />
    </div>
    <div class="field-group">
      <label class="field-label">Время приготовления</label>
      <AppSelect v-model="filters.time_range" :options="timeOpts" @update:model-value="emit('apply')" />
    </div>
    <div class="field-group">
      <label class="field-label">Макс. цена (0 = без огр.)</label>
      <input
        v-model="filters.price_max"
        type="number"
        min="0"
        class="input input-white"
        placeholder="0"
        @input="onPriceInput"
        @change="onPriceChange"
      >
    </div>
    <div class="field-group">
      <label class="field-label">Сортировка</label>
      <AppSelect v-model="filters.sort" :options="sortOpts" @update:model-value="emit('apply')" />
    </div>
  </div>
</template>
