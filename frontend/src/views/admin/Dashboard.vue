<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <!-- Header -->
        <HeaderComponent :user-name="userName" user-role="admin" />

        <div class="row g-4 mt-2">
          <!-- Sidebar -->
          <SidebarComponent current-page="Dashboard" user-type="admin" />

          <!-- Main content -->
          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">
                    Admin Dashboard <span class="badge bg-success fs-6">Live Metrics</span>
                  </h2>
                  <p class="text-muted mb-0">Overview of system performance and user activity</p>
                </div>
              </div>
            </div>

            <!-- Key Metrics -->
            <div class="modern-card p-4 mb-4">
              <div class="d-flex justify-content-between align-items-center mb-4">
                <h5 class="fw-bold text-dark mb-0">Key Metrics</h5>
                <button class="btn btn-outline-primary btn-sm" @click="fetchDashboardMetrics">
                  <i class="bi bi-arrow-clockwise me-1"></i>
                  Refresh
                </button>
              </div>

              <div class="row g-3">
                <div class="col-md-3" v-for="(metric, index) in keyMetrics" :key="index">
                  <div class="metric-card text-center p-3 rounded-3 hover-lift">
                    <div class="metric-icon rounded-circle d-inline-flex align-items-center justify-content-center mb-3"
                         :class="metric.bgClass">
                      <i :class="metric.icon"></i>
                    </div>
                    <h4 class="fw-bold text-dark mb-1">{{ metric.value }}</h4>
                    <small class="text-muted">{{ metric.title }}</small>
                  </div>
                </div>
              </div>
            </div>

            <!-- Recent Activities -->
            <div class="modern-card p-4">
              <h5 class="fw-bold text-dark mb-3">Recent Activities</h5>
              <div class="recent-activities-list">
                <div v-for="(activity, index) in recentActivities" :key="index" 
                     class="activity-item p-3 border-dashed border-start-0 border-end-0">
                  <small class="text-dark">{{ activity.action }} — {{ activity.timestamp }}</small>
                </div>
              </div>
            </div>

          </main>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import HeaderComponent from '@/components/HeaderComponent.vue'
import SidebarComponent from '@/components/SidebarComponent.vue'

// ✅ Set your backend base URL here
const BASE_URL = 'http://127.0.0.1:8000'

export default {
  name: 'AdminDashboard',
  components: { HeaderComponent, SidebarComponent },
  data() {
    return {
      userName: '',
      currentDate: new Date().toLocaleDateString(),
      keyMetrics: [
        { title: 'Total Customers', value: 0, icon: 'bi bi-people', bgClass: 'bg-success bg-opacity-10 text-success' },
        { title: 'Active Loans', value: 0, icon: 'bi bi-cash-stack', bgClass: 'bg-warning bg-opacity-10 text-warning' },
        { title: 'Pending Cheques', value: 0, icon: 'bi bi-clock-history', bgClass: 'bg-info bg-opacity-10 text-info' },
        { title: 'Revenue', value: '₹0', icon: 'bi bi-award', bgClass: 'bg-primary bg-opacity-10 text-primary' }
      ],
      recentActivities: []
    }
  },
  mounted() {
    this.fetchDashboardMetrics()
    this.fetchRecentActivities()
    this.userName = localStorage.getItem('user_name') || 'Admin';
  },
  methods: {
    // Fetch dashboard metrics from backend
    async fetchDashboardMetrics() {
      try {
        console.log('Fetching dashboard metrics...')
        const token = localStorage.getItem('access_token') // optional if backend requires auth
        const response = await fetch(`${BASE_URL}/admin/dashboard/metrics`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        })
        if (!response.ok) throw new Error(`HTTP ${response.status}`)
        const data = await response.json()
        console.log('Metrics data:', data)

        // Map backend data to metrics display
        this.keyMetrics = [
          { title: 'Total Customers', value: data.totalCustomers, icon: 'bi bi-people', bgClass: 'bg-success bg-opacity-10 text-success' },
          { title: 'Active Loans', value: data.active_loans, icon: 'bi bi-cash-stack', bgClass: 'bg-warning bg-opacity-10 text-warning' },
          { title: 'Pending Cheques', value: data.totalTransactions, icon: 'bi bi-clock-history', bgClass: 'bg-info bg-opacity-10 text-info' },
          { title: 'Revenue', value: `₹${data.totalRevenue}`, icon: 'bi bi-award', bgClass: 'bg-primary bg-opacity-10 text-primary' }
        ]
      } catch (error) {
        console.error('Error fetching dashboard metrics:', error)
      }
    },

    // Fetch recent user activities from backend
    async fetchRecentActivities() {
      try {
        const userId = '1' // Replace with dynamic admin ID if needed
        const token = localStorage.getItem('access_token')

        const response = await fetch(`${BASE_URL}/admin/users/${userId}/activity`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        })
        if (!response.ok) throw new Error(`HTTP ${response.status}`)
        const data = await response.json()
        console.log('Recent activities:', data)

        // Map backend activity to human-readable display
        this.recentActivities = data.map(item => ({
          action: item.action || 'Unknown Action',
          timestamp: new Date(item.timestamp).toLocaleString()
        }))
      } catch (error) {
        console.error('Error fetching recent activities:', error)
      }
    }
  }
}
</script>

<style scoped>
/* Metric cards */
.metric-card {
  border: 1px dashed var(--medium-gray);
}
.metric-icon {
  width: 50px;
  height: 50px;
  font-size: 1.5rem;
}
.hover-lift {
  transition: transform 0.2s;
}
.hover-lift:hover {
  transform: translateY(-5px);
}

/* Recent activity list */
.recent-activities-list .activity-item {
  border-top: 1px dashed var(--medium-gray) !important;
}
.recent-activities-list .activity-item:last-child {
  border-bottom: 1px dashed var(--medium-gray) !important;
}

/* Quick balance / header badges */
.quick-balance {
  min-width: 180px;
}
</style>
