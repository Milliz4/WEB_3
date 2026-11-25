<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import axios from "axios";
import useUserStore from "@/stores/user";

const router = useRouter();
const userStore = useUserStore();

const form = ref({});

async function onRegister() {
  try {
    await axios.post("/api/profile/register/", { ...form.value });
  } catch (e) {
    return;
  }
  await userStore.fetchMe();
  router.push("/");
}
</script>

<template>
  <div class="d-flex justify-content-center p-4">
    <form style="width: 400px" @submit.prevent.stop="onRegister">
      <div class="form-floating mb-2">
        <input type="text" class="form-control" v-model="form.username" required />
        <label>Логин</label>
      </div>
      <div class="form-floating mb-2">
        <input type="password" class="form-control" v-model="form.password" required />
        <label>Пароль</label>
      </div>
      <div class="form-floating mb-2">
        <input type="text" class="form-control" v-model="form.full_name" required />
        <label>ФИ</label>
      </div>
      <div class="form-floating mb-2">
        <input type="email" class="form-control" v-model="form.email" required />
        <label>Email</label>
      </div>
      <div class="form-floating mb-2">
        <input type="text" class="form-control" v-model="form.phone" required />
        <label>Телефон</label>
      </div>

      <button class="btn btn-primary w-100">Зарегистрироваться</button>
    </form>
  </div>
</template>

<style></style>