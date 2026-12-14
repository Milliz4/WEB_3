<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'
import axios from 'axios'

const reviews = ref([])
const users = ref([])
const products = ref([])
const userFilter = ref('')
const stats = ref(null)
const bigImageUrl = ref()
const { role } = storeToRefs(useProfileStore())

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

async function fetchStats() {
  const params = userFilter.value ? { user: userFilter.value } : {}
  const r = await axios.get('/api/reviews/stats/', { params })
  stats.value = r.data
}

async function onRemoveClick(review) {
  await axios.delete(`/api/reviews/${review.id}/`)
  await fetchReviews()
}

onBeforeMount(async () => {
  await fetchReviews()
  await fetchUsers()
  await fetchProducts()
  await fetchStats()
})
</script>

<template>
  <h2>Отзывы</h2>

  <div v-if="stats" class="row g-2 mb-3">
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Всего отзывов</div>
        <div class="fs-4">{{ stats.count }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Средняя оценка</div>
        <div class="fs-4">{{ Number(stats.avg).toFixed(2) }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Максимальная оценка</div>
        <div class="fs-4">{{ stats.max }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Минимальная оценка</div>
        <div class="fs-4">{{ stats.min }}</div>
      </div>
    </div>
  </div>

  <div v-if="role === 2" class="row mb-3">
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

  <div v-for="item in reviews" class="d-flex gap-2 align-items-center p-2 mt-2 border rounded-3">
    <div class="flex-fill">{{ productsById[item.product]?.name }}</div>
    <div class="flex-fill">{{ item.user?.username }}</div>
    <div class="flex-fill">{{ item.rating }} / 5</div>
    <div class="flex-fill">{{ item.text }}</div>
    <div class="flex-fill">
      <img
        v-if="item.picture"
        :src="item.picture"
        style="max-height: 60px; cursor: pointer"
        data-bs-toggle="modal"
        data-bs-target="#imageModal"
        @click="bigImageUrl = item.picture"
        alt=""
      />
    </div>
    <button v-if="role === 2" class="btn btn-danger" @click="onRemoveClick(item)">Удалить</button>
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

<style></style>