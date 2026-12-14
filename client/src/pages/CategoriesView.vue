<script setup>
import { ref, onBeforeMount } from 'vue'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'
import axios from 'axios'

const categories = ref([])
const stats = ref(null)
const categoryToAdd = ref({})
const categoryToEdit = ref({})
const { role } = storeToRefs(useProfileStore())

async function fetchCategories() {
  const r = await axios.get('/api/categories/')
  categories.value = r.data
}

async function fetchStats() {
  const r = await axios.get('/api/categories/stats/')
  stats.value = r.data
}

async function onCategoryAdd() {
  await axios.post('/api/categories/', {
    ...categoryToAdd.value,
  })
  await fetchCategories()
}

async function onRemoveClick(category) {
  await axios.delete(`/api/categories/${category.id}/`)
  await fetchCategories()
}

async function onCategoryEditClick(category) {
  categoryToEdit.value = { ...category }
}

async function onUpdateCategory() {
  await axios.put(`/api/categories/${categoryToEdit.value.id}/`, {
    ...categoryToEdit.value,
  })
  await fetchCategories()
}

onBeforeMount(async () => {
  await fetchCategories()
  await fetchStats()
})
</script>

<template>
  <h2>Категории</h2>

  <div v-if="stats" class="row g-2 mb-3">
    <div class="col-auto">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Всего категорий</div>
        <div class="fs-4">{{ stats.count }}</div>
      </div>
    </div>
  </div>

  <form v-if="role === 2" @submit.prevent.stop="onCategoryAdd">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="categoryToAdd.name" required />
          <label for="floatingInput">Название</label>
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
        <th>Название</th>
        <th v-if="role === 2" class="text-end">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in categories">
        <td>{{ item.name }}</td>
        <td v-if="role === 2" class="text-end">
          <button class="btn btn-sm btn-success me-1" @click="onCategoryEditClick(item)" data-bs-toggle="modal" data-bs-target="#editCategoryModal">Изменить</button>
          <button class="btn btn-sm btn-danger" @click="onRemoveClick(item)">Удалить</button>
        </td>
      </tr>
    </tbody>
  </table>

  <div class="modal fade" id="editCategoryModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating">
            <input type="text" class="form-control" v-model="categoryToEdit.name" />
            <label for="floatingInput">Название</label>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
          <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateCategory">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style></style>