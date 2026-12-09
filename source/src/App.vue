<script setup>
import { computed, onMounted } from "vue";
import { useRoute } from "vue-router";
import { useAuthStore } from "./core/auth/auth_store";
import AppSidebar from "./ui/components/AppSidebar.vue";
import ToastContainer from "./ui/components/ToastContainer.vue";

const route = useRoute();
const { hasToken, loadMe } = useAuthStore();

const showWorkspace = computed(() => !route.meta.public && hasToken.value);

onMounted(() => {
  if (hasToken.value) {
    loadMe();
  }
});
</script>

<template>
  <div v-if="showWorkspace" class="workspace-shell">
    <AppSidebar />
    <main class="workspace-main">
      <router-view />
    </main>
  </div>
  <main v-else class="auth-shell">
    <router-view />
  </main>
  <ToastContainer />
</template>
