<script setup>
import { useToastStore } from "../stores/toast_store";

const { toasts, dismiss } = useToastStore();
</script>

<template>
  <div class="toast-stack" aria-live="polite">
    <div v-for="toast in toasts" :key="toast.id" class="toast-card">
      <div class="toast-head">
        <strong>Новый рецепт: {{ toast.title }}</strong>
        <button type="button" class="icon-btn" aria-label="Закрыть" @click="dismiss(toast.id)">
          <span class="material-symbols-rounded">close</span>
        </button>
      </div>
      <router-link :to="toast.link" class="btn btn-secondary-soft" @click="dismiss(toast.id)">
        Открыть рецепт
      </router-link>
    </div>
  </div>
</template>
