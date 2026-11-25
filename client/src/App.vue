<script setup>
import { onMounted } from "vue";
import { storeToRefs } from "pinia";
import useUserStore from "@/stores/user";

const userStore = useUserStore();
const { isAuthenticated, username, role } = storeToRefs(userStore);

onMounted(() => {
    userStore.fetchMe()
})

async function onLogoutButtonClick() {
    userStore.logout();
}
</script>

<template>
  <div class="container">
    <nav class="navbar navbar-expand-lg bg-body-tertiary">
      <div class="container-fluid">
        <router-link class="navbar-brand" to="/">Магазин</router-link>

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
            <li class="nav-item" v-if="!isAuthenticated">
              <router-link class="nav-link" to="/login">Логин</router-link>
            </li>
            <li class="nav-item" v-if="!isAuthenticated">
              <router-link class="nav-link" to="/register">Регистрация</router-link>
            </li>

            <template v-if="isAuthenticated && role !== 2">
              <li class="nav-item">
                <router-link class="nav-link" to="/">Каталог</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/cart">Корзина</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/profile">Профиль</router-link>
              </li>
            </template>

            <template v-if="role === 2">
              <li class="nav-item">
                <router-link class="nav-link" to="/staff/categories">Категории</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/staff/manufacturers">Производители</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/staff/products">Товары</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/staff/orders">Заказы</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/staff/reviews">Отзывы</router-link>
              </li>
            </template>
          </ul>

          <div class="ms-auto d-flex align-items-center gap-2">
            <a v-if="role === 2" class="btn btn-outline-secondary" href="/admin">Админка</a>
            <span v-if="isAuthenticated">Авторизован: {{ username }}</span>
            <button v-if="isAuthenticated" class="btn btn-outline-success" @click="onLogoutButtonClick">
              Выйти
            </button>
          </div>
        </div>
      </div>
    </nav>
  </div>

  <div class="container">
    <router-view />
  </div>
</template>

<style scoped></style>