import { createRouter, createWebHistory } from 'vue-router'
import useProfileStore from '@/stores/profileStore.js'

import LoginView from '@/pages/LoginView.vue'
import RegisterView from '@/pages/RegisterView.vue'
import CatalogView from '@/pages/CatalogView.vue'
import ProductView from '@/pages/ProductView.vue'
import CartView from '@/pages/CartView.vue'
import ProfileView from '@/pages/ProfileView.vue'
import CategoriesView from '@/pages/CategoriesView.vue'
import ManufacturersView from '@/pages/ManufacturersView.vue'
import ProductsView from '@/pages/ProductsView.vue'
import OrdersView from '@/pages/OrdersView.vue'
import ReviewsView from '@/pages/ReviewsView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  linkExactActiveClass: 'active-exact',
  routes: [
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },

    { path: '/', name: 'catalog', component: CatalogView },
    { path: '/product/:id', name: 'product', component: ProductView },
    { path: '/cart', name: 'cart', component: CartView },
    { path: '/profile', name: 'profile', component: ProfileView },

    { path: '/staff/categories', name: 'staff-categories', component: CategoriesView, meta: { staffOnly: true } },
    { path: '/staff/manufacturers', name: 'staff-manufacturers', component: ManufacturersView, meta: { staffOnly: true } },
    { path: '/staff/products', name: 'staff-products', component: ProductsView, meta: { staffOnly: true } },
    { path: '/staff/orders', name: 'staff-orders', component: OrdersView, meta: { staffOnly: true } },
    { path: '/staff/reviews', name: 'staff-reviews', component: ReviewsView, meta: { staffOnly: true } },
  ],
})

router.beforeEach(async (to) => {
  const profileStore = useProfileStore()

  if (!profileStore.isAuthenticated) {
    try {
      await profileStore.fetchMe()
    } catch (e) {
      // бэкенд недоступен — навигацию не роняем
    }
  }

  if (!profileStore.isAuthenticated && to.name !== 'login' && to.name !== 'register') {
    return '/login'
  }

  if (to.meta.staffOnly && profileStore.role !== 2) {
    return '/'
  }
})

export default router
