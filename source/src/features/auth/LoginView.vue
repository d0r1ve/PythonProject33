<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../../core/auth/auth_store";
import { apiRequest } from "../../core/http/api_client";
import { validateLoginForm } from "../../core/validation/validators";
import AppLogo from "../../ui/components/AppLogo.vue";

const router = useRouter();
const { setToken, loadMe } = useAuthStore();
const form = reactive({ email: "", password: "" });
const errors = ref({});
const serverError = ref("");
const isSubmitting = ref(false);

const submit = async () => {
  errors.value = validateLoginForm(form);
  serverError.value = "";
  if (Object.keys(errors.value).length) return;
  isSubmitting.value = true;
  try {
    const res = await apiRequest("/api/auth", { method: "POST", body: form });
    setToken(res.token);
    await loadMe();
    router.push("/");
  } catch (err) {
    errors.value = err.errors || {};
    serverError.value = err.message || "Не удалось войти";
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<template>
  <section class="auth-card">
    <div class="sidebar-brand">
      <AppLogo />
      <span>Кухни мира</span>
    </div>
    <h1 class="page-title">Вход</h1>
    <form class="field-group" @submit.prevent="submit" novalidate>
      <div class="field-group">
        <label class="field-label">Email</label>
        <input v-model="form.email" type="email" class="input" :class="{ 'is-invalid': errors.email || serverError }">
        <span v-for="msg in errors.email" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <div class="field-group">
        <label class="field-label">Пароль</label>
        <input v-model="form.password" type="password" class="input" :class="{ 'is-invalid': errors.password || serverError }">
        <span v-for="msg in errors.password" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <span v-if="serverError" class="field-error">{{ serverError }}</span>
      <button type="submit" class="btn btn-primary" :disabled="isSubmitting">Войти</button>
    </form>
    <router-link to="/register" class="btn btn-secondary-soft">Создать аккаунт</router-link>
  </section>
</template>
