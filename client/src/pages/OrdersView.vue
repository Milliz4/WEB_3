<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'
import axios from 'axios'

const orders = ref([])
const users = ref([])
const addresses = ref([])
const items = ref([])
const products = ref([])
const orderToEdit = ref({})
const userFilter = ref('')
const orderStats = ref(null)
const itemStats = ref(null)
const { role } = storeToRefs(useProfileStore())

const statuses = [
  { id: 'CREATED', name: 'Создан' },
  { id: 'PAID', name: 'Оплачен' },
  { id: 'DELIVERED', name: 'Доставлен' },
  { id: 'CANCELLED', name: 'Отменён' },
]

const statusesById = computed(() => {
  const result = {}
  for (const s of statuses) {
    result[s.id] = s
  }
  return result
})

const addressesById = computed(() => {
  const result = {}
  for (const a of addresses.value) {
    result[a.id] = a
  }
  return result
})

const productsById = computed(() => {
  const result = {}
  for (const p of products.value) {
    result[p.id] = p
  }
  return result
})

const itemsByOrder = computed(() => {
  const result = {}
  for (const item of items.value) {
    if (!result[item.order]) {
      result[item.order] = []
    }
    result[item.order].push(item)
  }
  return result
})

function orderTotal(order) {
  let sum = 0
  for (const item of itemsByOrder.value[order.id] || []) {
    sum += item.price * item.quantity
  }
  return sum.toFixed(2)
}

async function fetchOrders() {
  const params = userFilter.value ? { user: userFilter.value } : {}
  const r = await axios.get('/api/orders/', { params })
  orders.value = r.data
}

async function fetchUsers() {
  const r = await axios.get('/api/users/')
  users.value = r.data
}

async function fetchAddresses() {
  const r = await axios.get('/api/addresses/')
  addresses.value = r.data
}

async function fetchItems() {
  const r = await axios.get('/api/order-items/')
  items.value = r.data
}

async function fetchStats() {
  const params = userFilter.value ? { user: userFilter.value } : {}
  const [o, i] = await Promise.all([
    axios.get('/api/orders/stats/', { params }),
    axios.get('/api/order-items/stats/', { params }),
  ])
  orderStats.value = o.data
  itemStats.value = i.data
}

async function fetchProducts() {
  const r = await axios.get('/api/products/')
  products.value = r.data
}

async function onRemoveClick(order) {
  await axios.delete(`/api/orders/${order.id}/`)
  await fetchOrders()
}

async function onOrderEditClick(order) {
  orderToEdit.value = { ...order }
}

async function onUpdateOrder() {
  await axios.put(`/api/orders/${orderToEdit.value.id}/`, {
    ...orderToEdit.value,
  })
  await fetchOrders()
}

onBeforeMount(async () => {
  await fetchOrders()
  await fetchUsers()
  await fetchAddresses()
  await fetchItems()
  await fetchProducts()
  await fetchStats()
})
</script>

<template>
  <h2>Заказы</h2>

  <div v-if="orderStats && itemStats" class="row g-2 mb-3">
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Всего заказов</div>
        <div class="fs-4">{{ orderStats.count }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Позиций в заказах</div>
        <div class="fs-4">{{ itemStats.count }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Средняя цена позиции</div>
        <div class="fs-4">{{ Number(itemStats.avg).toFixed(2) }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Максимальная цена позиции</div>
        <div class="fs-4">{{ Number(itemStats.max).toFixed(2) }}</div>
      </div>
    </div>
    <div class="col">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Минимальная цена позиции</div>
        <div class="fs-4">{{ Number(itemStats.min).toFixed(2) }}</div>
      </div>
    </div>
  </div>

  <div v-if="role === 2" class="row mb-3">
    <div class="col-auto">
      <div class="form-floating">
        <select class="form-select" v-model="userFilter" @change="fetchOrders">
          <option value="">Все пользователи</option>
          <option :value="u.id" v-for="u in users">{{ u.username }}</option>
        </select>
        <label for="floatingInput">Пользователь</label>
      </div>
    </div>
  </div>

  <div v-if="orders.length === 0">Заказов нет</div>

  <div v-for="item in orders" class="d-flex gap-2 align-items-center p-2 mt-2 border rounded-3">
    <div class="flex-fill">
      <strong>Заказ #{{ item.id }}</strong>
      <div class="small text-muted">{{ new Date(item.created_at).toLocaleString('ru-RU') }}</div>
    </div>
    <div class="flex-fill">{{ item.user?.username }}</div>
    <div class="flex-fill">
      {{ addressesById[item.address]?.city }}, {{ addressesById[item.address]?.street }}
    </div>
    <div class="flex-fill">
      <div v-for="i in itemsByOrder[item.id]" class="small">
        {{ productsById[i.product]?.name }}, {{ i.quantity }} шт. по {{ i.price }} руб.
      </div>
      <strong>Итого: {{ orderTotal(item) }} руб.</strong>
    </div>
    <div class="flex-fill">{{ statusesById[item.status]?.name }}</div>
    <button
      v-if="role === 2"
      class="btn btn-success"
      @click="onOrderEditClick(item)"
      data-bs-toggle="modal"
      data-bs-target="#editOrderModal"
    >
      Статус
    </button>
    <button v-if="role === 2" class="btn btn-danger" @click="onRemoveClick(item)">Удалить</button>
  </div>

  <div class="modal fade" id="editOrderModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Статус заказа #{{ orderToEdit.id }}</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating">
            <select class="form-select" v-model="orderToEdit.status">
              <option :value="s.id" v-for="s in statuses">{{ s.name }}</option>
            </select>
            <label for="floatingInput">Статус</label>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
          <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateOrder">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style></style>