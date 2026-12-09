<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import axios from 'axios'

const products = ref([])
const categories = ref([])
const manufacturers = ref([])
const stats = ref(null)

const filters = ref({
  id: '',
  category: '',
  manufacturer: '',
  name: '',
  price_min: '',
  price_max: '',
  stock_min: '',
  stock_max: '',
})

const categoriesById = computed(() => {
  const result = {}
  for (const c of categories.value) {
    result[c.id] = c
  }
  return result
})

const manufacturersById = computed(() => {
  const result = {}
  for (const m of manufacturers.value) {
    result[m.id] = m
  }
  return result
})

async function fetchProducts() {
  const params = {}
  for (const key in filters.value) {
    if (filters.value[key] !== '') {
      params[key] = filters.value[key]
    }
  }
  const r = await axios.get('/api/products/', { params })
  products.value = r.data
}

async function fetchCategories() {
  const r = await axios.get('/api/categories/')
  categories.value = r.data
}

async function fetchManufacturers() {
  const r = await axios.get('/api/manufacturers/')
  manufacturers.value = r.data
}

async function fetchStats() {
  const r = await axios.get('/api/products/stats/')
  stats.value = r.data
}

function resetFilters() {
  for (const key in filters.value) {
    filters.value[key] = ''
  }
  fetchProducts()
}

onBeforeMount(async () => {
  await fetchProducts()
  await fetchCategories()
  await fetchManufacturers()
  await fetchStats()
})
</script>

<template>
  <h2>Каталог</h2>

  <div v-if="stats" class="row g-2 mb-3">
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Всего товаров</div>
        <div class="fs-4">{{ stats.count }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Средняя цена</div>
        <div class="fs-4">{{ Number(stats.avg).toFixed(2) }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Максимальная цена</div>
        <div class="fs-4">{{ Number(stats.max).toFixed(2) }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Минимальная цена</div>
        <div class="fs-4">{{ Number(stats.min).toFixed(2) }}</div>
      </div>
    </div>
  </div>

  <form class="row g-2 mb-3" @submit.prevent="fetchProducts">
    <div class="col-6 col-md-3">
      <input v-model="filters.id" type="number" class="form-control" placeholder="ID" />
    </div>
    <div class="col-6 col-md-3">
      <select v-model="filters.category" class="form-select">
        <option value="">Все категории</option>
        <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
      </select>
    </div>
    <div class="col-6 col-md-3">
      <select v-model="filters.manufacturer" class="form-select">
        <option value="">Все производители</option>
        <option v-for="m in manufacturers" :key="m.id" :value="m.id">{{ m.name }}</option>
      </select>
    </div>
    <div class="col-6 col-md-3">
      <input v-model="filters.name" class="form-control" placeholder="Название" />
    </div>
    <div class="col-6 col-md-3">
      <input v-model="filters.price_min" type="number" class="form-control" placeholder="Цена от" />
    </div>
    <div class="col-6 col-md-3">
      <input v-model="filters.price_max" type="number" class="form-control" placeholder="Цена до" />
    </div>
    <div class="col-6 col-md-3">
      <input v-model="filters.stock_min" type="number" class="form-control" placeholder="Остаток от" />
    </div>
    <div class="col-6 col-md-3">
      <input v-model="filters.stock_max" type="number" class="form-control" placeholder="Остаток до" />
    </div>
    <div class="col-12 d-flex gap-2">
      <button class="btn btn-primary" type="submit">Применить</button>
      <button class="btn btn-outline-secondary" type="button" @click="resetFilters">Сбросить</button>
    </div>
  </form>

  <div class="row row-cols-1 row-cols-sm-2 row-cols-md-3 row-cols-lg-4 g-3">
    <div class="col" v-for="item in products">
      <div class="card h-100">
        <RouterLink :to="`/product/${item.id}`">
          <img v-if="item.picture" :src="item.picture" class="card-img-top w-100 object-fit-contain p-2" style="height: 200px" alt="" />
          <div v-else class="card-img-top d-flex align-items-center justify-content-center text-secondary bg-light p-2" style="height: 200px">Нет фото</div>
        </RouterLink>
        <div class="card-body">
          <RouterLink class="text-decoration-none" :to="`/product/${item.id}`">{{ item.name }}</RouterLink>
          <div class="text-muted small">
            {{ categoriesById[item.category]?.name }}, {{ manufacturersById[item.manufacturer]?.name }}
          </div>
        </div>
        <div class="card-footer d-flex justify-content-between">
          <strong>{{ item.price }} руб.</strong>
          <span class="small">{{ item.stock > 0 ? 'В наличии' : 'Нет в наличии' }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style></style>