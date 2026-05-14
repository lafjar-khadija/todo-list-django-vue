<script setup>
import { Chart, ArcElement, DoughnutController, Legend, Tooltip } from "chart.js";
import { computed, nextTick, onMounted, ref, watch } from "vue";
import api from "../services/api";

Chart.register(ArcElement, DoughnutController, Legend, Tooltip);

const emit = defineEmits(["notify", "unauthorized"]);

const stats = ref(null);
const loading = ref(false);
const isVisible = ref(false);
const chartCanvas = ref(null);
let chart = null;

const chartValues = computed(() => {
  if (!stats.value) {
    return [0, 0];
  }

  return [stats.value.completed, stats.value.pending];
});

const renderChart = async () => {
  await nextTick();

  if (!chartCanvas.value || !stats.value) {
    return;
  }

  if (chart) {
    chart.destroy();
  }

  chart = new Chart(chartCanvas.value, {
    type: "doughnut",
    data: {
      labels: ["Terminees", "En cours"],
      datasets: [
        {
          data: chartValues.value,
          backgroundColor: ["#198754", "#ffc107"],
          borderWidth: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: "bottom",
        },
      },
    },
  });
};

const loadStats = async () => {
  try {
    loading.value = true;
    const response = await api.get("dashboard/stats/");
    stats.value = response.data;
    isVisible.value = true;
    renderChart();
  } catch (err) {
    if (err.response?.status === 401) {
      emit("unauthorized");
      return;
    }

    if (err.response?.status !== 403) {
      emit("notify", "Impossible de charger le dashboard admin.", "danger");
    }

    isVisible.value = false;
  } finally {
    loading.value = false;
  }
};

watch(stats, renderChart);

onMounted(loadStats);
</script>

<template>
  <section v-if="isVisible" class="card task-card shadow-sm mb-4">
    <div class="card-body">
      <div class="d-flex flex-column flex-md-row justify-content-between gap-2 mb-3">
        <div>
          <h2 class="h5 mb-1">Dashboard admin</h2>
          <p class="text-muted small mb-0">Statistiques globales des taches.</p>
        </div>
        <button class="btn btn-outline-primary btn-sm" type="button" :disabled="loading" @click="loadStats">
          Actualiser
        </button>
      </div>

      <div class="row g-3 align-items-center">
        <div class="col-12 col-lg-7">
          <div class="row g-3">
            <div class="col-12 col-sm-4">
              <div class="stat-box">
                <span class="text-muted small">Total</span>
                <strong>{{ stats.total }}</strong>
              </div>
            </div>
            <div class="col-12 col-sm-4">
              <div class="stat-box">
                <span class="text-muted small">Terminees</span>
                <strong>{{ stats.completed }}</strong>
              </div>
            </div>
            <div class="col-12 col-sm-4">
              <div class="stat-box">
                <span class="text-muted small">En cours</span>
                <strong>{{ stats.pending }}</strong>
              </div>
            </div>
          </div>
        </div>

        <div class="col-12 col-lg-5">
          <div class="chart-wrap">
            <canvas ref="chartCanvas" aria-label="Statistiques des taches"></canvas>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
