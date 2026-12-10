<template>
  <nav class="nav">
    <router-link to="/">首页</router-link>
    <router-link to="/tasks">新建任务</router-link>
  </nav>
  <router-view />
</template>

<style scoped>
.nav {
  display: flex;
  justify-content: center;
  gap: 16px;
  padding: 16px;
  border-bottom: 1px solid var(--border);
}

.nav a {
  color: var(--text-h);
  text-decoration: none;
}

.nav a.router-link-exact-active {
  color: var(--accent);
}
</style>
