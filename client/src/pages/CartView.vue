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

function itemTotal(item) {
  return (productsById.value[item.product]?.price * item.quantity).toFixed(2)
}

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
  let quantity = Number(event.target.value)

  if (!quantity || quantity < 1) {
    quantity = 1
  }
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

  <table class="table align-middle">
    <thead>
      <tr>
        <th>Товар</th>
        <th>Цена</th>
        <th>Кол-во</th>
        <th>Сумма</th>
        <th></th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in cart.items">
        <td><RouterLink :to="`/product/${item.product}`">{{ productsById[item.product]?.name }}</RouterLink></td>
        <td>{{ productsById[item.product]?.price }} руб.</td>
        <td>
          <input
            type="number"
            min="1"
            class="form-control form-control-sm"
            style="width: 70px"
            :value="item.quantity"
            @change="onQuantityChange(item, $event)"
          />
        </td>
        <td>{{ itemTotal(item) }} руб.</td>
        <td class="text-end"><button class="btn btn-sm btn-danger" @click="onRemove(item)">Удалить</button></td>
      </tr>
    </tbody>
  </table>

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