<script setup>
import { onMounted, onUnmounted } from "vue";
import AppIcon from "./AppIcon.vue";

const props = defineProps({
  open: { type: Boolean, required: true },
  title: { type: String, required: true },
  message: { type: String, required: true },
  confirmText: { type: String, default: "Удалить" },
});

const emit = defineEmits(["confirm", "cancel"]);

const onKeyDown = (event) => {
  if (event.key === "Escape" && props.open) {
    emit("cancel");
  }
};

onMounted(() => document.addEventListener("keydown", onKeyDown));
onUnmounted(() => document.removeEventListener("keydown", onKeyDown));
</script>

<template>
  <div v-if="open" class="modal-scrim" role="dialog" aria-modal="true" @click.self="emit('cancel')">
    <div class="modal-card">
      <div class="modal-head">
        <h2 class="modal-title">{{ title }}</h2>
        <button type="button" class="icon-btn" aria-label="Закрыть" @click="emit('cancel')">
          <AppIcon name="close" />
        </button>
      </div>
      <p>{{ message }}</p>
      <div class="modal-actions">
        <button type="button" class="btn btn-secondary-soft" @click="emit('cancel')">Отмена</button>
        <button type="button" class="btn btn-danger" @click="emit('confirm')">{{ confirmText }}</button>
      </div>
    </div>
  </div>
</template>
