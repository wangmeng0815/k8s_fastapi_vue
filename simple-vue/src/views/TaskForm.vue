<script setup>
import { onMounted, ref } from 'vue'

const title = ref('')
const description = ref('')
const priority = ref(3)
const message = ref('')
const submitting = ref(false)

async function onSubmit() {
  submitting.value = true
  message.value = ''
  try {
    const res = await fetch('/api/tasks', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: title.value,
        description: description.value,
        priority: priority.value,
      }),
    })
    const data = await res.json().catch(() => null)
    if (!res.ok) {
      message.value = `提交失败 ${res.status}`
      return
    }
    message.value = `已创建任务 #${data.id}：${data.title}（priority ${data.priority}，${data.status}）`
    title.value = ''
    description.value = ''
    priority.value = 3
    handleTaskList();
  } catch (err) {
    message.value = err instanceof Error ? err.message : '请求失败'
  } finally {
    submitting.value = false
  }
}

const handleTaskList = async () => {
  try {
    const res = await fetch('/api/tasks')
    if (!res.ok) {
      taskList.value = `error ${res.status}`
      return
    }
    const data = await res.json()
    taskList.value = data ?? JSON.stringify(data)
  } catch (err) {
    taskList.value = err instanceof Error ? err.message : 'request failed'
  }
}

onMounted(() => {
  handleTaskList();
})
</script>

<template>
  <section id="center">
    <h1>新建任务</h1>
    <form class="task-form" @submit.prevent="onSubmit">
      <label>
        title
        <input v-model="title" name="title" required autocomplete="off" />
      </label>
      <label>
        description
        <textarea v-model="description" name="description" rows="4" />
      </label>
      <label>
        priority
        <input
          v-model.number="priority"
          name="priority"
          type="number"
          min="1"
          max="5"
          step="1"
          required
        />
      </label>
      <button class="counter" type="submit" :disabled="submitting">
        {{ submitting ? '提交中…' : '提交' }}
      </button>
      <p v-if="message">{{ message }}</p>
    </form>
  </section>
</template>

<style scoped>
.task-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
  width: min(360px, 100%);
  text-align: left;
}

label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  color: var(--text-h);
}

input,
textarea {
  font: inherit;
  padding: 8px 10px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text-h);
}

textarea {
  resize: vertical;
}

button {
  align-self: flex-start;
  cursor: pointer;
}

button:disabled {
  cursor: wait;
  opacity: 0.7;
}
</style>
