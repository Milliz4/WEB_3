<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const cart = ref({ items: [] })
const products = ref([])
const addresses = ref([])
const addressId = ref()

const productsById = computed(() => {
  const result = {}
  for (const p of products.value) {
    result[p.id] = p
  }
  return result
})

const total = computed(() => {
  let sum = 0
  for (const item of cart.value.items) {
    sum += productsById.value[item.product]?.price * item.quantity
  }
  return sum
})

async function fetchCart() {
  const r = await axios.get('/api/orders/cart/')
  cart.value = r.data
}

async function fetchProducts() {
  const r = await axios.get('/api/products/')
  products.value = r.data
}

async function fetchAddresses() {
  const r = await axios.get('/api/addresses/')
  addresses.value = r.data
}

async function onQuantityChange(item, event) {
  const quantity = Math.max(1, Number(event.target.value) || 1)
  event.target.value = quantity

  if (quantity === item.quantity) {
    return
  }

  const r = await axios.post('/api/orders/cart-set/', { item: item.id, quantity })
  cart.value = r.data
}

async function onRemove(item) {
  const r = await axios.post('/api/orders/cart-remove/', { item: item.id })
  cart.value = r.data
}

async function onCheckout() {
  await axios.post('/api/orders/cart-checkout/', { address: addressId.value })
  router.push('/profile')
}

onBeforeMount(async () => {
  await fetchCart()
  await fetchProducts()
  await fetchAddresses()
})
</script>

<template>
  <h2>Корзина</h2>

  <div v-if="cart.items.length === 0">
    Корзина пуста, выберите товары в <RouterLink to="/">каталоге</RouterLink>
  </div>

  <div v-for="item in cart.items" class="d-flex gap-2 align-items-center p-2 mt-2 border rounded-3">
    <div class="flex-fill">
      <RouterLink :to="`/product/${item.product}`">{{ productsById[item.product]?.name }}</RouterLink>
    </div>
    <div class="flex-fill">{{ productsById[item.product]?.price }} руб.</div>
    <div class="flex-fill d-flex align-items-center gap-1">
      <input
        type="number"
        min="1"
        class="form-control form-control-sm"
        style="width: 70px"
        :value="item.quantity"
        @change="onQuantityChange(item, $event)"
      />
      <span>шт.</span>
    </div>
    <div class="flex-fill">{{ (productsById[item.product]?.price * item.quantity).toFixed(2) }} руб.</div>
    <button class="btn btn-danger" @click="onRemove(item)">Удалить</button>
  </div>

  <div v-if="cart.items.length > 0" class="mt-3">
    <h4>Итого: {{ total.toFixed(2) }} руб.</h4>

    <div v-if="addresses.length === 0">
      Чтобы оформить заказ, добавьте адрес в <RouterLink to="/profile">профиле</RouterLink>
    </div>

    <form v-else @submit.prevent.stop="onCheckout">
      <div class="row">
        <div class="col">
          <div class="form-floating">
            <select class="form-select" v-model="addressId" required>
              <option :value="a.id" v-for="a in addresses">{{ a.city }}, {{ a.street }}</option>
            </select>
            <label for="floatingInput">Адрес доставки</label>
          </div>
        </div>
        <div class="col-auto">
          <button class="btn btn-primary">Оформить заказ</button>
        </div>
      </div>
    </form>

  </div>
</template>

<style></style>