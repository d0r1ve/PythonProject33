<script setup>
import { useRouter } from "vue-router";
import { useAuthStore } from "../../core/auth/auth_store";
import AppIcon from "./AppIcon.vue";
import AppLogo from "./AppLogo.vue";

const router = useRouter();
const { user, clearToken } = useAuthStore();

const navItems = [
  { to: "/", label: "Каталог", icon: "restaurant_menu" },
  { to: "/my-recipes", label: "Мои рецепты", icon: "menu_book" },
  { to: "/favorites", label: "Избранное", icon: "bookmark" },
  { to: "/purchases", label: "Покупки", icon: "receipt_long" },
  { to: "/constructor", label: "Конструктор", icon: "tune" },
];

const handleLogout = () => {
  clearToken();
  router.push({ name: "login" });
};
</script>

<template>
  <aside class="sidebar-island">
    <router-link to="/" class="sidebar-brand">
      <AppLogo />
      <span>Кухни мира</span>
    </router-link>
    <router-link to="/recipes/create" class="btn btn-primary">
      <AppIcon name="add" />
      <span>Создать рецепт</span>
    </router-link>
    <nav class="sidebar-nav" aria-label="Основная навигация">
      <router-link v-for="item in navItems" :key="item.to" :to="item.to" class="sidebar-link">
        <AppIcon :name="item.icon" />
        <span>{{ item.label }}</span>
      </router-link>
    </nav>
    <div class="sidebar-footer">
      <span class="sidebar-user">{{ user?.name || user?.email || "Профиль" }}</span>
      <button type="button" class="icon-btn" aria-label="Выйти" title="Выйти" @click="handleLogout">
        <AppIcon name="logout" />
      </button>
    </div>
  </aside>
</template>
