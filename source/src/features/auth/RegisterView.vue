<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { apiRequest } from "../../core/http/api_client";
import { validateRegisterForm } from "../../core/validation/validators";
import AppLogo from "../../ui/components/AppLogo.vue";

const router = useRouter();
const form = reactive({ email: "", name: "", password: "", passwordConfirm: "", agree: false });
const errors = ref({});
const serverError = ref("");
const isSubmitting = ref(false);

const submit = async () => {
  errors.value = validateRegisterForm(form);
  serverError.value = "";
  if (Object.keys(errors.value).length) return;
  isSubmitting.value = true;
  try {
    await apiRequest("/api/register", {
      method: "POST",
      body: { email: form.email, name: form.name, password: form.password },
    });
    router.push("/login");
  } catch (err) {
    errors.value = err.errors || {};
    serverError.value = err.message || "Ошибка регистрации";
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
    <h1 class="page-title">Регистрация</h1>
    <form class="field-group" @submit.prevent="submit" novalidate>
      <div class="field-group">
        <label class="field-label">Имя</label>
        <input v-model="form.name" type="text" class="input" :class="{ 'is-invalid': errors.name }">
        <span v-for="msg in errors.name" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <div class="field-group">
        <label class="field-label">Email</label>
        <input v-model="form.email" type="email" class="input" :class="{ 'is-invalid': errors.email }">
        <span v-for="msg in errors.email" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <div class="field-group">
        <label class="field-label">Пароль</label>
        <input
          v-model="form.password"
          type="password"
          class="input"
          :class="{ 'is-invalid': errors.password }"
        >
        <span v-for="msg in errors.password" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <div class="field-group">
        <label class="field-label">Повтор пароля</label>
        <input
          v-model="form.passwordConfirm"
          type="password"
          class="input"
          :class="{ 'is-invalid': errors.passwordConfirm }"
        >
        <span v-for="msg in errors.passwordConfirm" :key="msg" class="field-error">{{ msg }}</span>
      </div>
      <label class="recipe-meta">
        <input v-model="form.agree" type="checkbox" :class="{ 'is-invalid': errors.agree }">
        <span>Согласен с правилами платформы</span>
      </label>
      <span v-for="msg in errors.agree" :key="msg" class="field-error">{{ msg }}</span>
      <span v-if="serverError" class="field-error">{{ serverError }}</span>
      <button type="submit" class="btn btn-primary" :disabled="isSubmitting">Зарегистрироваться</button>
    </form>
    <router-link to="/login" class="btn btn-secondary-soft">Уже есть аккаунт</router-link>
  </section>
</template>
