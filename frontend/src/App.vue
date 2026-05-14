<script setup>
import { computed, ref } from "vue";
import TaskList from "./components/TaskList.vue";
import LoginForm from "./components/LoginForm.vue";
import AdminDashboard from "./components/AdminDashboard.vue";
import ToastContainer from "./components/ToastContainer.vue";
import { clearTokens, hasAccessToken } from "./services/api";

const isAuthenticated = ref(hasAccessToken());
const darkMode = ref(localStorage.getItem("darkMode") === "true");
const toasts = ref([]);

const themeLabel = computed(() => (darkMode.value ? "Mode clair" : "Mode sombre"));

const showToast = (message, type = "primary") => {
  const id = Date.now() + Math.random();
  toasts.value.push({ id, message, type });
  setTimeout(() => removeToast(id), 3500);
};

const removeToast = (id) => {
  toasts.value = toasts.value.filter((toast) => toast.id !== id);
};

const toggleTheme = () => {
  darkMode.value = !darkMode.value;
  localStorage.setItem("darkMode", String(darkMode.value));
};

const handleLogin = () => {
  isAuthenticated.value = true;
};

const handleLogout = () => {
  clearTokens();
  isAuthenticated.value = false;
  showToast("Deconnexion reussie.", "info");
};

const handleUnauthorized = () => {
  clearTokens();
  isAuthenticated.value = false;
  showToast("Session expiree. Reconnectez-vous.", "warning");
};
</script>

<template>
  <main class="app-shell py-4 py-md-5" :class="{ 'theme-dark': darkMode }">
    <div class="container">
      <div class="d-flex flex-column flex-md-row justify-content-between gap-3 mb-4">
        <div>
          <h1 class="h2 mb-1">Application CRUD Tasks</h1>
          <p class="text-muted mb-0">Gestion des taches avec Django REST Framework, Vue.js et MySQL.</p>
        </div>

        <div class="d-flex gap-2 align-items-start">
          <button class="btn btn-outline-secondary" type="button" @click="toggleTheme">
            {{ themeLabel }}
          </button>
          <button v-if="isAuthenticated" class="btn btn-outline-danger" type="button" @click="handleLogout">
            Deconnexion
          </button>
        </div>
      </div>

      <TaskList
        v-if="isAuthenticated"
        @notify="showToast"
        @unauthorized="handleUnauthorized"
      />
      <AdminDashboard
        v-if="isAuthenticated"
        @notify="showToast"
        @unauthorized="handleUnauthorized"
      />
      <LoginForm v-else @login="handleLogin" @notify="showToast" />
    </div>

    <ToastContainer :toasts="toasts" @close="removeToast" />
  </main>
</template>
