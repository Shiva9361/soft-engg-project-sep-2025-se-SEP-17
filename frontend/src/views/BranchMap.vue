<template>
  <div class="customer-dashboard">
    <!-- Fixed Header & Sidebar -->
    <Headerbar />
    <div class="d-flex">
      <Sidebar />

      <main class="main flex-grow-1">
        <!-- Hero -->
        <div class="hero d-flex justify-content-between align-items-center p-4 mb-4 shadow-sm">
          <div>
            <h4 class="fw-bold text-white mb-1">Branch & ATM Locator</h4>
            <p class="text-light mb-0">
              Find nearby SmartBank branches, get directions, and view AI-powered visit insights
            </p>
          </div>
          <i class="bi bi-geo-alt text-white fs-2"></i>
        </div>

        <!-- Search & Filters -->
        <div class="card border-0 shadow-sm p-3 mb-4">
          <div class="d-flex flex-wrap gap-3 align-items-center">
            <input
              type="text"
              class="form-control flex-grow-1"
              placeholder="Search city, branch name, or PIN code..."
            />
            <button class="btn btn-outline-primary">
              <i class="bi bi-geo-fill me-1"></i> Use My Location
            </button>
          </div>

          <div class="d-flex gap-3 mt-3 flex-wrap">
            <div
              v-for="(filter, i) in filters"
              :key="i"
              class="form-check form-switch"
            >
              <input class="form-check-input" type="checkbox" :id="filter.id" checked />
              <label class="form-check-label" :for="filter.id">{{ filter.label }}</label>
            </div>
          </div>
        </div>

        <!-- Map + Branch List -->
        <div class="map-list-container d-flex gap-4 mb-4 flex-wrap">
          <!-- Map -->
          <div class="map-container flex-grow-1 shadow-sm rounded">
            <iframe
              src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3153.504478074868!2d144.9574138153166!3d-37.81843787975116!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x6ad65d43f1fdfbaf%3A0xabcdef1234567890!2sSmartBank%20Branch!5e0!3m2!1sen!2sin!4v1632145678901!5m2!1sen!2sin"
              width="100%"
              height="100%"
              style="border:0;"
              allowfullscreen=""
              loading="lazy"
            ></iframe>
          </div>

          <!-- Branch List -->
          <div class="branch-list-container shadow-sm rounded bg-white p-3">
            <h6 class="fw-semibold text-primary mb-3">Nearby Branches</h6>
            <div class="branch-list-scroll">
              <div
                v-for="(branch, i) in branches"
                :key="i"
                class="branch-card border rounded-3 p-3 mb-3"
              >
                <div class="d-flex justify-content-between align-items-start">
                  <div>
                    <h6 class="fw-semibold mb-1">{{ branch.name }}</h6>
                    <p class="text-muted small mb-1">{{ branch.address }}</p>
                    <p class="text-muted small">
                      <i class="bi bi-geo-alt me-1"></i> {{ branch.distance }} km away
                    </p>
                    <span
                      class="badge"
                      :class="branch.isOpen ? 'bg-success-subtle text-success' : 'bg-danger-subtle text-danger'"
                    >
                      {{ branch.isOpen ? 'Open Now' : 'Closed' }}
                    </span>
                  </div>
                  <i class="bi bi-arrow-right-circle fs-5 text-primary"></i>
                </div>

                <div class="mt-2">
                  <small class="text-primary">
                    <i class="bi bi-lightbulb me-1"></i>{{ branch.aiTip }}
                  </small>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- AI Suggestions -->
        <div class="card border-0 shadow-sm p-4 mt-4">
          <h6 class="fw-semibold text-primary mb-3">AI Insights for Your Area</h6>
          <ul class="list-unstyled mb-0">
            <li
              v-for="(insight, i) in aiInsights"
              :key="i"
              class="py-2 border-bottom"
            >
              <i :class="insight.icon" class="me-2"></i>{{ insight.text }}
            </li>
          </ul>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import Headerbar from '@/components/Headerbar.vue'
import Sidebar from '@/components/Sidebar.vue'

const filters = [
  { id: 'branch', label: 'Branches' },
  { id: 'atm', label: 'ATMs' },
  { id: 'loan', label: 'Loan Desk' },
  { id: 'accessible', label: 'Accessibility' },
]

const branches = [
  {
    name: 'SmartBank - MG Road Branch',
    address: '123 MG Road, Bengaluru',
    distance: 1.2,
    isOpen: true,
    aiTip: 'Less crowded right now – best time to visit.',
  },
  {
    name: 'SmartBank - Indiranagar Branch',
    address: '45 Main Street, Indiranagar',
    distance: 3.5,
    isOpen: true,
    aiTip: 'Peak hours start at 12 PM. Visit before noon.',
  },
  {
    name: 'SmartBank - Koramangala Branch',
    address: '8th Block, Koramangala',
    distance: 5.1,
    isOpen: false,
    aiTip: 'Closed now. Opens at 9:30 AM tomorrow.',
  },
  {
    name: 'SmartBank - Whitefield Branch',
    address: 'ITPL Main Road, Whitefield',
    distance: 9.8,
    isOpen: true,
    aiTip: 'Moderate queue – expected waiting time 10 mins.',
  },
]

const aiInsights = [
  { icon: 'bi bi-clock text-warning', text: 'Best time to visit: 2 PM – 4 PM (less crowd).' },
  { icon: 'bi bi-car-front text-success', text: 'Parking available at 3 nearby branches.' },
  { icon: 'bi bi-people text-info', text: 'Loan advisor available today at MG Road Branch.' },
]
</script>

<style scoped>
@import "https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css";
@import "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css";

/* Layout */
.customer-dashboard {
  background-color: #f3f6fb;
  height: 100vh;
  overflow: hidden;
}

.main {
  margin-top: 70px;
  margin-left: 230px;
  padding: 2rem 2.5rem;
  height: calc(100vh - 70px);
  overflow-y: auto;
}

/* Hero */
.hero {
  background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
  border-radius: 14px;
  color: #fff;
}

/* Map + List Section */
.map-list-container {
  display: flex;
  height: 70vh;
  flex-wrap: nowrap;
}

.map-container {
  flex: 0 0 60%;
  height: 100%;
  border-radius: 12px;
  overflow: hidden;
}

.branch-list-container {
  flex: 0 0 38%;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.branch-list-scroll {
  overflow-y: auto;
  padding-right: 0.4rem;
}

.branch-list-scroll::-webkit-scrollbar {
  width: 6px;
}
.branch-list-scroll::-webkit-scrollbar-thumb {
  background-color: #cbd5e1;
  border-radius: 10px;
}

/* Branch Card */
.branch-card:hover {
  background-color: #f8fafc;
  transition: background 0.2s ease;
}

/* Scrollbar for main area */
.main::-webkit-scrollbar {
  width: 8px;
}
.main::-webkit-scrollbar-thumb {
  background-color: #cbd5e1;
  border-radius: 10px;
}

/* Responsive (mobile & tablet) */
@media (max-width: 992px) {
  .map-list-container {
    flex-direction: column;
    height: auto;
  }
  .map-container {
    flex: 1 1 100%;
    height: 300px;
  }
  .branch-list-container {
    flex: 1 1 100%;
    height: auto;
  }
}
</style>
