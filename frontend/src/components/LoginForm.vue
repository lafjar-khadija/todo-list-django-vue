<script setup>
import { reactive, ref } from "vue";
import api, { setTokens } from "../services/api";

const emit = defineEmits(["login", "notify"]);

const credentials = reactive({
  username: "",
  password: "",
});

const loading = ref(false);

const handleLogin = async () => {
  try {
    loading.value = true;
    const response = await api.post("token/", credentials);
    setTokens(response.data);
    emit("notify", "Connexion reussie.", "success");
    emit("login");
  } catch (err) {
    emit("notify", "Identifiants invalides.", "danger");
  } finally {
    loading.value = false;
  }
};
</script>

<template>
  <div class="auth-card card task-card shadow-sm mx-auto">
    <div class="card-body p-4">
      <h2 class="h4 mb-1">Connexion</h2>
      <p class="text-muted mb-4">Connectez-vous pour gerer les taches.</p>

      <form @submit.prevent="handleLogin">
        <div class="mb-3">
          <label for="username" class="form-label">Nom utilisateur</label>
          <input
            id="username"
            v-model="credentials.username"
            class="form-control"
            type="text"
            autocomplete="username"
            required
          />
        </div>

        <div class="mb-4">
          <label for="password" class="form-label">Mot de passe</label>
          <input
            id="password"
            v-model="credentials.password"
            class="form-control"
            type="password"
            autocomplete="current-password"
            required
          />
        </div>

        <button class="btn btn-primary w-100" type="submit" :disabled="loading">
          {{ loading ? "Connexion..." : "Se connecter" }}
        </button>
      </form>
    </div>
  </div>
</template>
