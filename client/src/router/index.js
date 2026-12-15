import { createRouter, createWebHistory } from 'vue-router'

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
import TOTPPage from '@/pages/TOTPPage.vue'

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

    { path: '/staff/categories', name: 'staff-categories', component: CategoriesView },
    { path: '/staff/manufacturers', name: 'staff-manufacturers', component: ManufacturersView },
    { path: '/staff/products', name: 'staff-products', component: ProductsView },
    { path: '/staff/orders', name: 'staff-orders', component: OrdersView },
    { path: '/staff/reviews', name: 'staff-reviews', component: ReviewsView },

    { path: '/totp', name: 'totp', component: TOTPPage },
  ],
})

export default router