import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import TaskForm from '../views/TaskForm.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: Home },
    { path: '/tasks', name: 'tasks', component: TaskForm },
  ],
})

export default router
