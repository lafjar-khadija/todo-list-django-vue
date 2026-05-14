<script setup>
import { computed, reactive, ref, watch } from "vue";
import api from "../services/api";
import TaskForm from "./TaskForm.vue";

const emit = defineEmits(["notify", "unauthorized"]);

const tasks = ref([]);
const selectedTask = ref(null);
const loading = ref(false);
const error = ref("");
const formResetKey = ref(0);
const totalTasks = ref(0);
const currentPage = ref(1);
const nextPage = ref(null);
const previousPage = ref(null);
const pageSize = 5;
let searchTimer = null;

const filters = reactive({
  search: "",
  completed: "",
});

const loadTasks = async () => {
  try {
    loading.value = true;
    error.value = "";
    const params = {};

    if (filters.search.trim()) {
      params.search = filters.search.trim();
    }

    if (filters.completed !== "") {
      params.completed = filters.completed;
    }

    params.page = currentPage.value;

    const response = await api.get("tasks/", { params });
    tasks.value = response.data.results ?? response.data;
    totalTasks.value = response.data.count ?? tasks.value.length;
    nextPage.value = response.data.next;
    previousPage.value = response.data.previous;
  } catch (err) {
    if (err.response?.status === 401) {
      emit("unauthorized");
      return;
    }

    error.value = "Impossible de charger les taches.";
    emit("notify", error.value, "danger");
  } finally {
    loading.value = false;
  }
};

const totalPages = computed(() => Math.max(1, Math.ceil(totalTasks.value / pageSize)));

const buildTaskPayload = (taskData) => {
  const formData = new FormData();
  formData.append("title", taskData.title);
  formData.append("description", taskData.description);
  formData.append("completed", taskData.completed);

  if (taskData.image) {
    formData.append("image", taskData.image);
  }

  return formData;
};

const handleRequestError = (err, fallbackMessage) => {
  if (err.response?.status === 401) {
    emit("unauthorized");
    return;
  }

  error.value = fallbackMessage;
  emit("notify", error.value, "danger");
};

const saveTask = async (taskData) => {
  try {
    loading.value = true;
    error.value = "";
    const payload = buildTaskPayload(taskData);

    if (selectedTask.value) {
      await api.patch(`tasks/${selectedTask.value.id}/`, payload);
      selectedTask.value = null;
      emit("notify", "Tache mise a jour.", "success");
    } else {
      await api.post("tasks/", payload);
      formResetKey.value += 1;
      currentPage.value = 1;
      emit("notify", "Tache ajoutee.", "success");
    }

    await loadTasks();
  } catch (err) {
    handleRequestError(err, "Impossible d'enregistrer la tache.");
  } finally {
    loading.value = false;
  }
};

const editTask = (task) => {
  selectedTask.value = { ...task };
};

const cancelEdit = () => {
  selectedTask.value = null;
};

const deleteTask = async (task) => {
  if (!confirm(`Supprimer la tache "${task.title}" ?`)) {
    return;
  }

  try {
    loading.value = true;
    error.value = "";
    await api.delete(`tasks/${task.id}/`);

    if (selectedTask.value?.id === task.id) {
      selectedTask.value = null;
    }

    if (tasks.value.length === 1 && currentPage.value > 1) {
      currentPage.value -= 1;
    }

    await loadTasks();
    emit("notify", "Tache supprimee.", "success");
  } catch (err) {
    handleRequestError(err, "Impossible de supprimer la tache.");
  } finally {
    loading.value = false;
  }
};

const resetFilters = () => {
  filters.search = "";
  filters.completed = "";
  currentPage.value = 1;
};

const goToPage = (page) => {
  if (page < 1 || page > totalPages.value || page === currentPage.value) {
    return;
  }

  currentPage.value = page;
  loadTasks();
};

watch(
  () => filters.search,
  () => {
    clearTimeout(searchTimer);
    currentPage.value = 1;
    searchTimer = setTimeout(loadTasks, 300);
  },
);

watch(
  () => filters.completed,
  () => {
    currentPage.value = 1;
    loadTasks();
  },
);

loadTasks();
</script>

<template>
  <div class="row g-4">
    <div class="col-12 col-lg-4">
      <TaskForm
        :task="selectedTask"
        :loading="loading"
        :reset-signal="formResetKey"
        @submit="saveTask"
        @cancel="cancelEdit"
      />
    </div>

    <div class="col-12 col-lg-8">
      <div class="card task-card shadow-sm">
        <div class="card-body">
          <div class="d-flex flex-column flex-sm-row justify-content-between gap-2 mb-3">
            <div>
              <h2 class="h5 mb-1">Liste des taches</h2>
              <p class="text-muted small mb-0">{{ totalTasks }} tache(s) trouvee(s)</p>
            </div>
            <button class="btn btn-outline-primary btn-sm" type="button" :disabled="loading" @click="loadTasks">
              Actualiser
            </button>
          </div>

          <div class="row g-2 mb-3">
            <div class="col-12 col-md-7">
              <label for="task-search" class="form-label">Recherche</label>
              <input
                id="task-search"
                v-model="filters.search"
                class="form-control"
                type="search"
                placeholder="Rechercher par titre ou description"
              />
            </div>

            <div class="col-12 col-md-3">
              <label for="task-status" class="form-label">Statut</label>
              <select id="task-status" v-model="filters.completed" class="form-select">
                <option value="">Toutes</option>
                <option value="false">En cours</option>
                <option value="true">Terminees</option>
              </select>
            </div>

            <div class="col-12 col-md-2 d-grid align-items-end">
              <button class="btn btn-outline-secondary" type="button" @click="resetFilters">
                Reset
              </button>
            </div>
          </div>

          <div v-if="error" class="alert alert-danger" role="alert">
            {{ error }}
          </div>

          <div v-if="loading && tasks.length === 0" class="text-center py-5 text-muted">
            Chargement...
          </div>

          <div v-else-if="tasks.length === 0" class="text-center py-5 text-muted">
            Aucune tache pour le moment.
          </div>

          <div v-else class="table-responsive">
            <table class="table table-hover align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th scope="col">Titre</th>
                  <th scope="col">Image</th>
                  <th scope="col">Description</th>
                  <th scope="col">Statut</th>
                  <th scope="col" class="text-end">Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="task in tasks" :key="task.id">
                  <td class="fw-semibold">{{ task.title }}</td>
                  <td>
                    <img v-if="task.image_url" :src="task.image_url" :alt="task.title" class="task-thumb" />
                    <span v-else class="text-muted small">Aucune</span>
                  </td>
                  <td class="text-muted task-description">{{ task.description || "Sans description" }}</td>
                  <td>
                    <span class="badge" :class="task.completed ? 'text-bg-success' : 'text-bg-warning'">
                      {{ task.completed ? "Terminee" : "En cours" }}
                    </span>
                  </td>
                  <td>
                    <div class="d-flex justify-content-end gap-2">
                      <button class="btn btn-outline-secondary btn-sm" type="button" @click="editTask(task)">
                        Modifier
                      </button>
                      <button class="btn btn-outline-danger btn-sm" type="button" @click="deleteTask(task)">
                        Supprimer
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <nav v-if="totalPages > 1" class="d-flex flex-column flex-sm-row justify-content-between align-items-sm-center gap-2 mt-3" aria-label="Pagination des taches">
            <span class="text-muted small">Page {{ currentPage }} sur {{ totalPages }}</span>
            <ul class="pagination mb-0">
              <li class="page-item" :class="{ disabled: !previousPage }">
                <button class="page-link" type="button" @click="goToPage(currentPage - 1)">Precedent</button>
              </li>
              <li
                v-for="page in totalPages"
                :key="page"
                class="page-item"
                :class="{ active: page === currentPage }"
              >
                <button class="page-link" type="button" @click="goToPage(page)">{{ page }}</button>
              </li>
              <li class="page-item" :class="{ disabled: !nextPage }">
                <button class="page-link" type="button" @click="goToPage(currentPage + 1)">Suivant</button>
              </li>
            </ul>
          </nav>
        </div>
      </div>
    </div>
  </div>
</template>
