<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import AppIcon from "./AppIcon.vue";

const props = defineProps({
  modelValue: { type: [String, Number], default: "" },
  options: { type: Array, required: true },
  placeholder: { type: String, default: "Выбрать" },
  soft: { type: Boolean, default: false },
  invalid: { type: Boolean, default: false },
});

const emit = defineEmits(["update:modelValue"]);
const isOpen = ref(false);
const rootRef = ref(null);

const selectedLabel = computed(() => {
  const found = props.options.find((opt) => String(opt.value) === String(props.modelValue));
  return found ? found.label : props.placeholder;
});

const choose = (val) => {
  emit("update:modelValue", val);
  isOpen.value = false;
};

const onDocClick = (event) => {
  if (rootRef.value && !rootRef.value.contains(event.target)) {
    isOpen.value = false;
  }
};

onMounted(() => document.addEventListener("click", onDocClick));
onUnmounted(() => document.removeEventListener("click", onDocClick));
</script>

<template>
  <div ref="rootRef" class="attached-select" :class="{ 'is-open': isOpen, 'is-invalid': invalid }">
    <button
      type="button"
      class="attached-trigger"
      :class="{ 'is-soft': soft }"
      @click="isOpen = !isOpen"
    >
      <span class="attached-trigger-text">{{ selectedLabel }}</span>
      <AppIcon name="expand_more" />
    </button>
    <div v-if="isOpen" class="attached-menu" :class="{ 'is-soft': soft }">
      <template v-if="options.length">
        <button
          v-for="opt in options"
          :key="String(opt.value)"
          type="button"
          class="attached-option"
          :class="{ 'is-active': String(opt.value) === String(modelValue) }"
          @click="choose(opt.value)"
        >
          {{ opt.label }}
        </button>
      </template>
      <span v-else class="attached-empty">Список пуст — добавьте в /admin</span>
    </div>
  </div>
</template>
