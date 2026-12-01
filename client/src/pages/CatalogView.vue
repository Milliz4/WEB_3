<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import axios from 'axios'

const products = ref([])
const categories = ref([])
const manufacturers = ref([])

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
  const r = await axios.get('/api/products/')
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

onBeforeMount(async () => {
  await fetchProducts()
  await fetchCategories()
  await fetchManufacturers()
})
</script>

<template>
  <h2>Каталог</h2>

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