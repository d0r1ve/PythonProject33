<script setup>
import { computed } from "vue";

const props = defineProps({
  currentPage: { type: Number, required: true },
  lastPage: { type: Number, required: true },
});

const emit = defineEmits(["change"]);
const pages = computed(() => Array.from({ length: props.lastPage }, (_, idx) => idx + 1));
</script>

<template>
  <div v-if="lastPage > 1" class="pagination-bar">
    <button
      type="button"
      class="btn btn-secondary"
      :disabled="currentPage <= 1"
      @click="emit('change', currentPage - 1)"
    >
      Назад
    </button>
    <button
      v-for="p in pages"
      :key="p"
      type="button"
      class="btn"
      :class="p === currentPage ? 'btn-primary' : 'btn-secondary'"
      @click="emit('change', p)"
    >
      {{ p }}
    </button>
    <button
      type="button"
      class="btn btn-secondary"
      :disabled="currentPage >= lastPage"
      @click="emit('change', currentPage + 1)"
    >
      Вперёд
    </button>
  </div>
</template>
