import { createRouter, createWebHistory } from 'vue-router'
import useUserStore from '@/stores/user.js'
import LoginView from '../components/LoginView.vue'
import RegisterView from '../components/RegisterView.vue'
import CatalogView from '../components/CatalogView.vue'
import ProductView from '../components/ProductView.vue'
import CartView from '../components/CartView.vue'
import ProfileView from '../components/ProfileView.vue'
import CategoriesView from '../components/CategoriesView.vue'
import ManufacturersView from '../components/Manufacturersview.vue'
import ProductsView from '../components/ProductsView.vue'
import OrdersView from '../components/OrdersView.vue'
import ReviewsView from '../components/ReviewsView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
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
  const userStore = useUserStore()

  if (!userStore.isAuthenticated) {
    try {
      await userStore.fetchMe()
    } catch (e) {
      // бэкенд недоступен — навигацию не роняем
    }
  }

  if (!userStore.isAuthenticated && to.name !== 'login' && to.name !== 'register') {
    return '/login'
  }

  if (to.meta.staffOnly && userStore.role !== 2) {
    return '/'
  }
})

export default router