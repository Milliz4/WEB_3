<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import { useRoute } from 'vue-router'
import { storeToRefs } from 'pinia'
import axios from 'axios'
import useProfileStore from '@/stores/profileStore'

const route = useRoute()
const profileStore = useProfileStore()
const { isAuthenticated, userName } = storeToRefs(profileStore)

const productId = Number(route.params.id)

const product = ref({})
const categories = ref([])
const manufacturers = ref([])
const photos = ref([])
const reviews = ref([])
const reviewToAdd = ref({ rating: 5 })
const reviewToEdit = ref({})
const reviewPictureRef = ref()
const reviewEditPictureRef = ref()
const bigImageUrl = ref()
const currentImage = ref()
const message = ref('')

const category = computed(() => categories.value.find((c) => c.id === product.value.category))
const manufacturer = computed(() => manufacturers.value.find((m) => m.id === product.value.manufacturer))

const images = computed(() => {
  const result = []
  if (product.value.picture) {
    result.push(product.value.picture)
  }
  for (const photo of photos.value) {
    if (photo.product === productId) {
      result.push(photo.image)
    }
  }
  return result
})

async function fetchProduct() {
  const r = await axios.get(`/api/products/${productId}/`)
  product.value = r.data
}

async function fetchCategories() {
  const r = await axios.get('/api/categories/')
  categories.value = r.data
}

async function fetchManufacturers() {
  const r = await axios.get('/api/manufacturers/')
  manufacturers.value = r.data
}

async function fetchPhotos() {
  const r = await axios.get('/api/product-photos/')
  photos.value = r.data
}

async function fetchReviews() {
  const r = await axios.get(`/api/reviews/?product=${productId}`)
  reviews.value = r.data
}

async function onAddToCart() {
  await axios.post('/api/orders/cart-add/', { product: productId })
  message.value = 'Товар добавлен в корзину'
}

async function onReviewAdd() {
  const formData = new FormData()

  const file = reviewPictureRef.value.files[0]
  if (file) {
    formData.append('picture', file)
  }

  formData.set('product', productId)
  formData.set('rating', reviewToAdd.value.rating)
  formData.set('text', reviewToAdd.value.text)

  await axios.post('/api/reviews/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  reviewToAdd.value = { rating: 5 }
  reviewPictureRef.value.value = ''
  await fetchReviews()
}

async function onReviewEditClick(review) {
  reviewToEdit.value = { ...review }
  reviewEditPictureRef.value.value = ''
}

async function onUpdateReview() {
  const formData = new FormData()

  const file = reviewEditPictureRef.value.files[0]
  if (file) {
    formData.append('picture', file)
  }

  formData.set('product', productId)
  formData.set('rating', reviewToEdit.value.rating)
  formData.set('text', reviewToEdit.value.text)

  await axios.put(`/api/reviews/${reviewToEdit.value.id}/`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  await fetchReviews()
}

async function onReviewRemoveClick(review) {
  await axios.delete(`/api/reviews/${review.id}/`)
  await fetchReviews()
}

onBeforeMount(async () => {
  await fetchProduct()
  await fetchCategories()
  await fetchManufacturers()
  await fetchPhotos()
  await fetchReviews()
  currentImage.value = images.value[0]
})
</script>

<template>
  <RouterLink to="/">Назад в каталог</RouterLink>

  <div class="row mt-3">
    <div class="col-md-6">
      <img v-if="currentImage" :src="currentImage" class="w-100 object-fit-contain" style="height: 360px" alt="" />
      <div v-else class="w-100 d-flex align-items-center justify-content-center text-secondary bg-light" style="height: 360px">Нет фото</div>

      <div class="d-flex flex-wrap gap-2 mt-2">
        <img
          v-for="img in images"
          :key="img"
          :src="img"
          style="height: 70px; cursor: pointer"
          @click="currentImage = img"
          alt=""
        />
      </div>
    </div>

    <div class="col-md-6">
      <h2>{{ product.name }}</h2>
      <div class="text-muted">
        {{ category?.name }}, {{ manufacturer?.name }} ({{ manufacturer?.country }})
      </div>
      <h3 class="mt-3">{{ product.price }} руб.</h3>
      <div>{{ product.stock > 0 ? `В наличии: ${product.stock} шт.` : 'Нет в наличии' }}</div>

      <button
        v-if="isAuthenticated"
        class="btn btn-primary mt-3"
        :disabled="product.stock === 0"
        @click="onAddToCart"
      >
        В корзину
      </button>
      <div v-if="message" class="mt-2">{{ message }}</div>
    </div>
  </div>

  <h4 class="mt-4">Отзывы</h4>

  <form v-if="isAuthenticated" @submit.prevent.stop="onReviewAdd" class="mb-3">
    <div class="row">
      <div class="col-auto">
        <div class="form-floating">
          <select class="form-select" v-model="reviewToAdd.rating" required>
            <option :value="n" v-for="n in [5, 4, 3, 2, 1]" :key="n">{{ n }}</option>
          </select>
          <label for="floatingInput">Оценка</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="reviewToAdd.text" required />
          <label for="floatingInput">Ваш отзыв</label>
        </div>
      </div>
      <div class="col-auto">
        <input class="form-control" type="file" ref="reviewPictureRef" />
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Отправить</button>
      </div>
    </div>
  </form>

  <div v-if="reviews.length === 0">Отзывов пока нет</div>

  <table class="table align-middle">
    <thead>
      <tr>
        <th>Пользователь</th>
        <th>Оценка</th>
        <th>Отзыв</th>
        <th>Фото</th>
        <th class="text-end">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in reviews" :key="item.id">
        <td>{{ item.user?.username }}</td>
        <td>{{ item.rating }} / 5</td>
        <td>{{ item.text }}</td>
        <td>
          <img
            v-if="item.picture"
            :src="item.picture"
            style="max-height: 60px; cursor: pointer"
            data-bs-toggle="modal"
            data-bs-target="#imageModal"
            @click="bigImageUrl = item.picture"
            alt=""
          />
        </td>
        <td class="text-end">
          <template v-if="item.user?.username === userName">
            <button
              class="btn btn-sm btn-success me-1"
              @click="onReviewEditClick(item)"
              data-bs-toggle="modal"
              data-bs-target="#editReviewModal"
            >
              Изменить
            </button>
            <button class="btn btn-sm btn-danger" @click="onReviewRemoveClick(item)">Удалить</button>
          </template>
        </td>
      </tr>
    </tbody>
  </table>

  <div class="modal fade" id="editReviewModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать отзыв</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <select class="form-select" v-model="reviewToEdit.rating">
              <option :value="n" v-for="n in [5, 4, 3, 2, 1]" :key="n">{{ n }}</option>
            </select>
            <label for="floatingInput">Оценка</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="reviewToEdit.text" />
            <label for="floatingInput">Отзыв</label>
          </div>
          <div>
            <label class="form-label">Новая картинка (необязательно)</label>
            <input class="form-control" type="file" ref="reviewEditPictureRef" />
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
          <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateReview">
            Сохранить
          </button>
        </div>
      </div>
    </div>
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