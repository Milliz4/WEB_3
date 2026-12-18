<script setup>
import { storeToRefs } from "pinia";
import useProfileStore from "@/stores/profileStore";

const profileStore = useProfileStore();
const { isAuthenticated, userName, role } = storeToRefs(profileStore);

async function onLogoutButtonClick() {
  await profileStore.logout();
}
</script>

<template>
  <nav class="navbar navbar-expand-lg bg-dark" data-bs-theme="dark">
    <div class="container-fluid">
      <router-link class="navbar-brand" to="/">
        <i class="bi bi-shop me-2"></i>Магазин
      </router-link>

      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#navbarNav"
        aria-controls="navbarNav"
        aria-expanded="false"
        aria-label="Toggle navigation"
      >
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav">
          <li class="nav-item">
            <router-link class="nav-link" to="/">Каталог</router-link>
          </li>
          <li class="nav-item" v-if="isAuthenticated">
            <router-link class="nav-link" to="/cart">Корзина</router-link>
          </li>
          <li class="nav-item" v-if="isAuthenticated">
            <router-link class="nav-link" to="/profile">Профиль</router-link>
          </li>

          <li class="nav-item" v-if="role === 2">
            <router-link class="nav-link" to="/staff/products">Товары</router-link>
          </li>
          <li class="nav-item" v-if="role === 2">
            <router-link class="nav-link" to="/staff/categories">Категории</router-link>
          </li>
          <li class="nav-item" v-if="role === 2">
            <router-link class="nav-link" to="/staff/manufacturers">Производители</router-link>
          </li>
          <li class="nav-item" v-if="role === 2">
            <router-link class="nav-link" to="/staff/orders">Заказы</router-link>
          </li>
          <li class="nav-item" v-if="role === 2">
            <router-link class="nav-link" to="/staff/reviews">Отзывы</router-link>
          </li>
          <li class="nav-item" v-if="role === 2">
            <router-link class="nav-link" to="/totp">TOTP</router-link>
          </li>
        </ul>

        <div class="ms-auto d-flex align-items-center gap-2">
          <a v-if="role === 2" class="btn btn-sm btn-outline-light" href="/admin">Панель администратора</a>
          <span v-if="isAuthenticated" class="navbar-text">Авторизован: {{ userName }}</span>
          <button v-if="isAuthenticated" class="btn btn-sm btn-outline-light" @click="onLogoutButtonClick">
            Выйти
          </button>
          <router-link v-if="!isAuthenticated" class="nav-link" to="/login">Логин</router-link>
          <router-link v-if="!isAuthenticated" class="nav-link" to="/register">Регистрация</router-link>
        </div>
      </div>
    </div>
  </nav>
</template>