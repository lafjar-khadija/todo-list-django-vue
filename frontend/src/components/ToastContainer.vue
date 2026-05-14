<script setup>
defineProps({
  toasts: {
    type: Array,
    required: true,
  },
});

const emit = defineEmits(["close"]);
</script>

<template>
  <div class="toast-area">
    <div
      v-for="toast in toasts"
      :key="toast.id"
      class="toast show align-items-center border-0 mb-2"
      :class="`text-bg-${toast.type}`"
      role="alert"
      aria-live="assertive"
      aria-atomic="true"
    >
      <div class="d-flex">
        <div class="toast-body">{{ toast.message }}</div>
        <button
          type="button"
          class="btn-close btn-close-white me-2 m-auto"
          aria-label="Fermer"
          @click="emit('close', toast.id)"
        ></button>
      </div>
    </div>
  </div>
</template>
