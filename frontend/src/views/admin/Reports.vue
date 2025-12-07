<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="username" user-role="admin" />

        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Reports" user-type="admin" />

          <main class="col-lg-9">
            <!-- Welcome Section -->
            <div class="welcome-section modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">Reports & Dashboard</h2>
                  <p class="text-muted mb-0">View bank performance and operational analysis</p>
                </div>
                <div class="col-md-4 text-end">
                  <button class="btn btn-outline-primary" @click="generateReport">Generate Report</button>
                </div>
              </div>
            </div>

            <!-- Dashboard Metrics (unchanged) -->
            <div class="modern-card p-4 mb-4">
              <h5 class="fw-bold text-dark mb-3">Dashboard Metrics</h5>
              <div class="row">
                <div class="col-md-6 mb-4">
                  <canvas id="barChart"></canvas>
                </div>
                <div class="col-md-6 mb-4">
                  <canvas id="lineChart"></canvas>
                </div>
              </div>

              <div class="table-responsive mt-3">
                <table class="table table-striped table-bordered">
                  <thead>
                    <tr>
                      <th>Metric</th>
                      <th>Value</th>
                      <th>Notes</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>Active Users</td>
                      <td>{{ keyMetrics.activeUsers }}</td>
                      <td>Users currently active</td>
                    </tr>
                    <tr>
                      <td>Total Transactions</td>
                      <td>{{ keyMetrics.totalTransactions }}</td>
                      <td>Transactions processed this period</td>
                    </tr>
                    <tr>
                      <td>Loan Applications</td>
                      <td>{{ keyMetrics.loanApplicationsCount }}</td>
                      <td>Applications submitted this period</td>
                    </tr>
                    <tr>
                      <td>Active Loans</td>
                      <td>{{ keyMetrics.active_loans }}</td>
                      <td>Currently active loans</td>
                    </tr>
                    <tr>
                      <td>Total Revenue</td>
                      <td>{{ formatCurrency(keyMetrics.totalRevenue) }}</td>
                      <td>Revenue collected</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            <!-- Generated Report Section -->
            <div v-if="generatedReport" class="modern-card p-4 mb-4">
              <h5 class="fw-bold text-dark mb-3">Generated Report: {{ generatedReport.reportType }}</h5>

              <div class="d-flex justify-content-between mb-3">
                <small class="text-muted">Generated at: {{ new Date(generatedReport.generatedAt).toLocaleString() }}</small>
                <button class="btn btn-outline-success btn-sm" @click="downloadReport(generatedReport)">Download JSON</button>
              </div>

              <!-- Activities Table -->
              <div v-if="sortedActivities.length" class="table-responsive">
                <table class="table table-striped table-bordered">
                  <thead>
                    <tr>
                      <th>Log ID</th>
                      <th>User ID</th>
                      <th>Action</th>
                      <th>Resource</th>
                      <th>Timestamp</th>
                      <th>Meta Data</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="activity in sortedActivities" :key="activity.logId">
                      <td>{{ activity.logId }}</td>
                      <td>{{ activity.userId }}</td>
                      <td>{{ activity.action }}</td>
                      <td>{{ activity.resourceType }} {{ activity.resourceId }}</td>
                      <td>{{ new Date(activity.timestamp).toLocaleString() }}</td>
                      <td><pre>{{ JSON.stringify(activity.metaData, null, 2) }}</pre></td>
                    </tr>
                  </tbody>
                </table>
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
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)
const BASE_URL = 'http://127.0.0.1:8000/admin'

export default {
  name: 'AdminReports',
  components: { HeaderComponent, SidebarComponent },

  data() {
    return {
      username: '',
      keyMetrics: {},
      reportType: 'user_activity',
      generatedReport: null,
      barChartInstance: null,
      lineChartInstance: null
    }
  },

  mounted() {
    this.fetchDashboardMetrics()
    this.username = localStorage.getItem('user_name') || 'Admin';   
    console.log('Username in Reports.vue:', this.username);
  },

  computed: {
    sortedActivities() {
      if (!this.generatedReport?.data?.activities) return []
      return this.generatedReport.data.activities.slice().sort(
        (a, b) => new Date(b.timestamp) - new Date(a.timestamp)
      )
    }
  },

  methods: {
    async fetchDashboardMetrics() {
      try {
        const token = localStorage.getItem('access_token')
        const res = await fetch(`${BASE_URL}/dashboard/metrics`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        })
        const data = await res.json()
        this.keyMetrics = data

        const barCtx = document.getElementById('barChart').getContext('2d')
        if (this.barChartInstance) this.barChartInstance.destroy()
        this.barChartInstance = new Chart(barCtx, {
          type: 'bar',
          data: {
            labels: ['Active Users', 'Total Transactions', 'Loan Applications', 'Active Loans'],
            datasets: [{
              label: 'Counts',
              backgroundColor: ['#3b82f6', '#f59e0b', '#10b981', '#ef4444'],
              data: [data.activeUsers, data.totalTransactions, data.loanApplicationsCount, data.active_loans]
            }]
          },
          options: { responsive: true }
        })

        const lineCtx = document.getElementById('lineChart').getContext('2d')
        if (this.lineChartInstance) this.lineChartInstance.destroy()
        const revenueTrend = this.mockRevenueTrend(data.totalRevenue)
        this.lineChartInstance = new Chart(lineCtx, {
          type: 'line',
          data: {
            labels: revenueTrend.labels,
            datasets: [{
              label: 'Revenue',
              borderColor: '#10b981',
              backgroundColor: '#10b98133',
              fill: true,
              data: revenueTrend.data
            }]
          },
          options: { responsive: true }
        })

      } catch (err) {
        console.error('Error fetching dashboard metrics:', err)
      }
    },

    mockRevenueTrend(currentRevenue) {
      const months = ['Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
      const base = parseFloat(currentRevenue) / 6
      return { labels: months, data: months.map((_, i) => Math.round(base * (i + 1))) }
    },

    formatCurrency(val) {
      if (!val) return '₹0'
      return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(val)
    },

    async generateReport() {
      try {
        alert('Generating report...')
        const token = localStorage.getItem('access_token')
        const res = await fetch(`${BASE_URL}/reports/generate`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...(token ? { Authorization: `Bearer ${token}` } : {})
          },
          body: JSON.stringify({ reportType: this.reportType, parameters: {} })
        })
        const report = await res.json()
        this.generatedReport = report
      } catch (err) {
        console.error('Error generating report:', err)
        alert('Failed to generate report')
      }
    },

    downloadReport(report) {
      const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `${report.reportType}-${report.generatedAt}.json`
      link.click()
      URL.revokeObjectURL(url)
    }
  }
}
</script>

<style scoped>
.table { margin-top: 1rem; }
pre { margin: 0; white-space: pre-wrap; word-break: break-word; }
</style>
