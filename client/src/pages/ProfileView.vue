<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()

const profile = ref({})
const saved = ref(false)
const addresses = ref([])
const addressToAdd = ref({})
const addressToEdit = ref({})
const orders = ref([])
const items = ref([])
const products = ref([])

const statuses = {
  CREATED: 'Создан',
  PAID: 'Оплачен',
  DELIVERED: 'Доставлен',
  CANCELLED: 'Отменён',
}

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

async function onProfileSave() {
  await axios.patch('/api/profile/me/', { ...profile.value })
  await profileStore.fetchMe()
  saved.value = true
}

async function fetchAddresses() {
  const r = await axios.get('/api/addresses/')
  addresses.value = r.data
}

async function fetchOrders() {
  const r = await axios.get('/api/orders/')
  orders.value = r.data
}

async function fetchItems() {
  const r = await axios.get('/api/order-items/')
  items.value = r.data
}

async function fetchProducts() {
  const r = await axios.get('/api/products/')
  products.value = r.data
}

async function onAddressAdd() {
  await axios.post('/api/addresses/', { ...addressToAdd.value })
  addressToAdd.value = {}
  await fetchAddresses()
}

async function onAddressRemoveClick(address) {
  await axios.delete(`/api/addresses/${address.id}/`)
  await fetchAddresses()
}

async function onAddressEditClick(address) {
  addressToEdit.value = { ...address }
}

async function onUpdateAddress() {
  await axios.put(`/api/addresses/${addressToEdit.value.id}/`, {
    ...addressToEdit.value,
  })
  await fetchAddresses()
}

onBeforeMount(async () => {
  const r = await axios.get('/api/profile/me/')
  profile.value = {
    full_name: r.data.full_name,
    email: r.data.email,
    phone: r.data.phone,
  }
  await fetchAddresses()
  await fetchOrders()
  await fetchItems()
  await fetchProducts()
})
</script>

<template>
  <h2>Профиль</h2>

  <h4>Мои данные</h4>
  <form @submit.prevent.stop="onProfileSave">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="profile.full_name" required />
          <label for="floatingInput">ФИ</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="email" class="form-control" v-model="profile.email" required />
          <label for="floatingInput">Email</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="profile.phone" required />
          <label for="floatingInput">Телефон</label>
        </div>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Сохранить</button>
      </div>
    </div>
    <div v-if="saved" class="mt-2">Данные сохранены</div>
  </form>

  <h4 class="mt-4">Мои адреса</h4>
  <form @submit.prevent.stop="onAddressAdd">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="addressToAdd.street" required />
          <label for="floatingInput">Улица</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="addressToAdd.city" required />
          <label for="floatingInput">Город</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="addressToAdd.postal_code" required />
          <label for="floatingInput">Почтовый индекс</label>
        </div>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>



  <table class="table align-middle">
    <thead>
      <tr>
        <th>Улица</th>
        <th>Город</th>
        <th>Индекс</th>
        <th class="text-end">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in addresses">
        <td>{{ item.street }}</td>
        <td>{{ item.city }}</td>
        <td>{{ item.postal_code }}</td>
        <td class="text-end">
          <button
            class="btn btn-sm btn-success me-1"
            @click="onAddressEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editAddressModal"
          >
            Изменить
          </button>
          <button class="btn btn-sm btn-danger" @click="onAddressRemoveClick(item)">Удалить</button>
        </td>
      </tr>
    </tbody>
  </table>

  <h4 class="mt-4">Мои заказы</h4>

  <div v-if="orders.length === 0">Заказов пока нет</div>

  <table class="table align-middle">
    <thead>
      <tr>
        <th>Заказ</th>
        <th>Адрес</th>
        <th>Позиции</th>
        <th>Статус</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in orders">
        <td>
          <strong>#{{ item.id }}</strong>
          <div class="small text-muted">{{ new Date(item.created_at).toLocaleString('ru-RU') }}</div>
        </td>
        <td>{{ addressesById[item.address]?.city }}, {{ addressesById[item.address]?.street }}</td>
        <td>
          <div v-for="i in itemsByOrder[item.id]" class="small">
            {{ productsById[i.product]?.name }}, {{ i.quantity }} шт. по {{ i.price }} руб.
          </div>
          <strong>Итого: {{ orderTotal(item) }} руб.</strong>
        </td>
        <td>{{ statuses[item.status] }}</td>
      </tr>
    </tbody>
  </table>

  <div class="modal fade" id="editAddressModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="addressToEdit.street" />
            <label for="floatingInput">Улица</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="addressToEdit.city" />
            <label for="floatingInput">Город</label>
          </div>
          <div class="form-floating">
            <input type="text" class="form-control" v-model="addressToEdit.postal_code" />
            <label for="floatingInput">Почтовый индекс</label>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
          <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateAddress">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style></style>