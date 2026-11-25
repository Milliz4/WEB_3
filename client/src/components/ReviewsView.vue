<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import axios from 'axios'

const reviews = ref([])
const users = ref([])
const products = ref([])
const userFilter = ref('')
const bigImageUrl = ref()

const productsById = computed(() => {
  const result = {}
  for (const p of products.value) {
    result[p.id] = p
  }
  return result
})

async function fetchReviews() {
  const params = userFilter.value ? { user: userFilter.value } : {}
  const r = await axios.get('/api/reviews/', { params })
  reviews.value = r.data
}

async function fetchUsers() {
  const r = await axios.get('/api/users/')
  users.value = r.data
}

async function fetchProducts() {
  const r = await axios.get('/api/products/')
  products.value = r.data
}

async function onRemoveClick(review) {
  await axios.delete(`/api/reviews/${review.id}/`)
  await fetchReviews()
}

onBeforeMount(async () => {
  await fetchReviews()
  await fetchUsers()
  await fetchProducts()
})
</script>

<template>
  <h2>Отзывы</h2>

  <div class="row mb-3">
    <div class="col-auto">
      <div class="form-floating">
        <select class="form-select" v-model="userFilter" @change="fetchReviews">
          <option value="">Все пользователи</option>
          <option :value="u.id" v-for="u in users">{{ u.username }}</option>
        </select>
        <label for="floatingInput">Пользователь</label>
      </div>
    </div>
  </div>

  <div v-if="reviews.length === 0">Отзывов нет</div>

  <div v-for="item in reviews" class="item">
    <div>{{ productsById[item.product]?.name }}</div>
    <div>{{ item.user?.username }}</div>
    <div>{{ item.rating }} / 5</div>
    <div>{{ item.text }}</div>
    <div>
      <img
        v-if="item.picture"
        :src="item.picture"
        class="review-img"
        data-bs-toggle="modal"
        data-bs-target="#imageModal"
        @click="bigImageUrl = item.picture"
        alt=""
      />
    </div>
    <button class="btn btn-danger" @click="onRemoveClick(item)">Удалить</button>
  </div>

  <div class="modal fade" id="imageModal" tabindex="-1">
    <div class="modal-dialog modal-lg">
      <div class="modal-content">
        <div class="modal-body">
          <img :src="bigImageUrl" class="img-fluid" alt="" />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.item {
  display: flex;
  gap: 8px;
  align-items: center;
  padding: 8px;
  margin-top: 8px;
  border: 1px solid #ddd;
  border-radius: 8px;
}
.item > div {
  flex: 1;
}
.review-img {
  max-height: 60px;
  cursor: pointer;
}
</style>