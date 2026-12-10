<script setup>
import { onMounted, ref } from 'vue'
import heroImg from '../assets/hero.png'
import viteLogo from '../assets/vite.svg'
import vueLogo from '../assets/vue.svg'

const count = ref(0)
const health = ref('checking…')

const handleHealth = async () => {
  try {
    const res = await fetch('/api/health')
    if (!res.ok) {
      health.value = `error ${res.status}`
      return
    }
    const data = await res.json()
    health.value = data.status ?? JSON.stringify(data)
  } catch (err) {
    health.value = err instanceof Error ? err.message : 'request failed'
  }
}



onMounted(() => {
  handleHealth();
  // handleTaskList();

})
</script>

<template>
  <section id="center">
    <div class="hero">
      <img :src="heroImg" class="base" width="170" height="179" alt="" />
      <img :src="vueLogo" class="framework" alt="Vue logo" />
      <img :src="viteLogo" class="vite" alt="Vite logo" />
    </div>
    <div>
      <h1>Get started New Version v9</h1>
      <p>Edit <code>src/App.vue</code> and save to test <code>HMR</code></p>
    </div>
    <button type="button" class="counter" @click="count++">
      Count is {{ count }}
    </button>
    <p>Server health: {{ health }}</p>
  </section>
  <section id="spacer"></section>
</template>
