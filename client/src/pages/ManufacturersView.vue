<script setup>
import { ref, onBeforeMount } from 'vue'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'
import axios from 'axios'

const manufacturers = ref([])
const stats = ref(null)
const manufacturerToAdd = ref({})
const manufacturerToEdit = ref({})
const { role } = storeToRefs(useProfileStore())

async function fetchManufacturers() {
  const r = await axios.get('/api/manufacturers/')
  manufacturers.value = r.data
}

async function fetchStats() {
  const r = await axios.get('/api/manufacturers/stats/')
  stats.value = r.data
}

async function onManufacturerAdd() {
  await axios.post('/api/manufacturers/', {
    ...manufacturerToAdd.value,
  })
  await fetchManufacturers()
}

async function onRemoveClick(manufacturer) {
  await axios.delete(`/api/manufacturers/${manufacturer.id}/`)
  await fetchManufacturers()
}

async function onManufacturerEditClick(manufacturer) {
  manufacturerToEdit.value = { ...manufacturer }
}

async function onUpdateManufacturer() {
  await axios.put(`/api/manufacturers/${manufacturerToEdit.value.id}/`, {
    ...manufacturerToEdit.value,
  })
  await fetchManufacturers()
}

onBeforeMount(async () => {
  await fetchManufacturers()
  await fetchStats()
})
</script>

<template>
  <h2>Производители</h2>

  <div v-if="stats" class="row g-2 mb-3">
    <div class="col-auto">
      <div class="border rounded-3 p-2">
        <div class="small text-muted">Всего производителей</div>
        <div class="fs-4">{{ stats.count }}</div>
      </div>
    </div>
  </div>

  <form v-if="role === 2" @submit.prevent.stop="onManufacturerAdd">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="manufacturerToAdd.name" required />
          <label for="floatingInput">Название</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" v-model="manufacturerToAdd.country" required />
          <label for="floatingInput">Страна</label>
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
        <th>Страна</th>
        <th v-if="role === 2" class="text-end">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in manufacturers">
        <td>{{ item.name }}</td>
        <td>{{ item.country }}</td>
        <td v-if="role === 2" class="text-end">
          <button
            class="btn btn-sm btn-success me-1"
            @click="onManufacturerEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editManufacturerModal"
          >
            Изменить
          </button>
          <button class="btn btn-sm btn-danger" @click="onRemoveClick(item)">Удалить</button>
        </td>
      </tr>
    </tbody>
  </table>

  <div class="modal fade" id="editManufacturerModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="manufacturerToEdit.name" />
            <label for="floatingInput">Название</label>
          </div>
          <div class="form-floating">
            <input type="text" class="form-control" v-model="manufacturerToEdit.country" />
            <label for="floatingInput">Страна</label>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
          <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateManufacturer">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style></style>