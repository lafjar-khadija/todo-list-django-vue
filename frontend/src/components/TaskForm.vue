<script setup>
import { computed, reactive, ref, watch } from "vue";

const props = defineProps({
  task: {
    type: Object,
    default: null,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  resetSignal: {
    type: Number,
    default: 0,
  },
});

const emit = defineEmits(["submit", "cancel"]);

const form = reactive({
  title: "",
  description: "",
  completed: false,
  image: null,
});

const isEditing = computed(() => Boolean(props.task));
const fileInput = ref(null);
const currentImageUrl = computed(() => props.task?.image_url ?? props.task?.image ?? null);

const resetForm = () => {
  form.title = props.task?.title ?? "";
  form.description = props.task?.description ?? "";
  form.completed = Boolean(props.task?.completed);
  form.image = null;

  if (fileInput.value) {
    fileInput.value.value = "";
  }
};

watch(() => props.task, resetForm, { immediate: true });
watch(
  () => props.resetSignal,
  () => {
    if (!isEditing.value) {
      resetForm();
    }
  },
);

const handleImageChange = (event) => {
  form.image = event.target.files?.[0] ?? null;
};

const handleSubmit = () => {
  emit("submit", {
    title: form.title.trim(),
    description: form.description.trim(),
    completed: form.completed,
    image: form.image,
  });
};
</script>

<template>
  <form class="card task-card shadow-sm" @submit.prevent="handleSubmit">
    <div class="card-body">
      <div class="d-flex flex-column flex-sm-row justify-content-between gap-2 mb-3">
        <div>
          <h2 class="h5 mb-1">{{ isEditing ? "Modifier la tache" : "Ajouter une tache" }}</h2>
          <p class="text-muted small mb-0">Renseignez les informations de la tache.</p>
        </div>
      </div>

      <div class="mb-3">
        <label for="task-title" class="form-label">Titre</label>
        <input
          id="task-title"
          v-model="form.title"
          type="text"
          class="form-control"
          placeholder="Ex: Preparer le rapport"
          required
        />
      </div>

      <div class="mb-3">
        <label for="task-description" class="form-label">Description</label>
        <textarea
          id="task-description"
          v-model="form.description"
          class="form-control"
          rows="4"
          placeholder="Details de la tache"
        ></textarea>
      </div>

      <div class="form-check form-switch mb-4">
        <input
          id="task-completed"
          v-model="form.completed"
          class="form-check-input"
          type="checkbox"
          role="switch"
        />
        <label class="form-check-label" for="task-completed">Tache terminee</label>
      </div>

      <div class="mb-4">
        <label for="task-image" class="form-label">Image</label>
        <input
          id="task-image"
          ref="fileInput"
          class="form-control"
          type="file"
          accept="image/*"
          @change="handleImageChange"
        />
        <div v-if="currentImageUrl && !form.image" class="mt-2">
          <img :src="currentImageUrl" alt="Image actuelle" class="task-preview" />
        </div>
        <p v-if="form.image" class="text-muted small mt-2 mb-0">{{ form.image.name }}</p>
      </div>

      <div class="d-grid d-sm-flex gap-2">
        <button class="btn btn-primary" type="submit" :disabled="loading || !form.title.trim()">
          {{ loading ? "Enregistrement..." : isEditing ? "Mettre a jour" : "Ajouter" }}
        </button>
        <button
          v-if="isEditing"
          class="btn btn-outline-secondary"
          type="button"
          :disabled="loading"
          @click="emit('cancel')"
        >
          Annuler
        </button>
      </div>
    </div>
  </form>
</template>
