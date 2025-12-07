<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">

        <HeaderComponent :user-name="userName" user-role="Employee" />

        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Cash Flow Forecast" user-type="employee" />

          <main class="col-lg-9">

            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-6">
                  <h2 class="fw-bold text-dark mb-2">Cash Flow Forecast</h2>
                  <p class="text-muted mb-0">Visualize inflows, outflows, and AI predictions</p>
                </div>
                <div class="col-md-6 text-end">
                
                </div>
              </div>
            </div>

            <!-- Controls -->
            <div class="row g-4 mb-4">
              <div class="col-md-4">
                <label class="form-label fw-semibold">Branch</label>
                <select v-model="selectedBranch" class="form-select">
                  <option v-for="branch in branches" :key="branch.branchId" :value="branch.branchId">{{ branch.branchName }}</option>
                </select>
              </div>
              <div class="col-md-4">
                <label class="form-label fw-semibold">Start Date</label>
                <input type="date" v-model="forecastStart" class="form-control" />
              </div>
              <div class="col-md-4">
                <label class="form-label fw-semibold">End Date</label>
                <input type="date" v-model="forecastEnd" class="form-control" />
              </div>
            </div>

            <div class="d-grid mb-4">
              <button class="btn btn-success-modern py-3" @click="generateForecast" :disabled="isLoading">
                <span v-if="isLoading" class="spinner-border spinner-border-sm me-2"></span>
                <i class="bi bi-graph-up me-2" v-else></i>
                {{ isLoading ? 'Generating...' : 'Generate Forecast' }}
              </button>
            </div>

            <!-- Forecast + Historical Chart -->
            <div class="modern-card p-4 mb-4">
              <h5 class="fw-bold text-dark mb-4">Cash Flow Chart</h5>
              <canvas id="forecastChart"></canvas>
            </div>

            <!-- AI Recommendations -->
            <div class="modern-card p-4 mb-4">
              <h5 class="fw-bold text-dark mb-3">
                <i class="bi bi-lightbulb text-warning"></i> AI Recommendations
              </h5>
              <ul v-if="aiInsights.length" class="text-muted">
                <li v-for="(insight, index) in aiInsights" :key="index">{{ insight }}</li>
              </ul>
              <div v-else class="text-center text-muted py-4">
                <i class="bi bi-clipboard-data display-1 opacity-25"></i>
                <p class="mt-3">Insights will appear here after generating forecast.</p>
              </div>
            </div>

            <!-- Historical Data Table -->
            <div class="modern-card p-4 mb-4" v-if="historicalData.length">
              <h5 class="fw-bold text-dark mb-3">Historical Data</h5>
              <table class="table table-striped">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Cash Inflow</th>
                    <th>Cash Outflow</th>
                    <th>Closing Balance</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in historicalData" :key="item.dataId">
                    <td>{{ formatDate(item.date) }}</td>
                    <td>{{ item.cashInflow.toLocaleString() }}</td>
                    <td>{{ item.cashOutflow.toLocaleString() }}</td>
                    <td>{{ item.closingBalance.toLocaleString() }}</td>
                  </tr>
                </tbody>
              </table>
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

export default {
  components: { HeaderComponent, SidebarComponent },
  data() {
    const today = new Date().toISOString().slice(0, 10)
    const threeMonthsLater = new Date()
    threeMonthsLater.setMonth(threeMonthsLater.getMonth() + 3)

    return {
      userName: '',
      branches: [],
      selectedBranch: '',
      forecastStart: today,
      forecastEnd: threeMonthsLater.toISOString().slice(0, 10),
      historicalData: [],
      forecastData: [],
      aiInsights: [],
      chartInstance: null,
      highDemandDays: [],
      isLoading: false
    }
  },
  async mounted() {
    await this.fetchBranches()
    this.userName = localStorage.getItem('user_name') || 'Employee';
  },
  methods: {
    async fetchBranches() {
      try {
        const token = localStorage.getItem('access_token')
        const response = await fetch('http://localhost:8000/branches/', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        })
        if (!response.ok) throw new Error('Failed to fetch branches')
        this.branches = await response.json()
        console.log(this.branches)
        if (this.branches.length > 0) {
          this.selectedBranch = this.branches[0].branchId
        }
      } catch (error) {
        console.error('Error fetching branches:', error)
      }
    },
    async generateForecast() {
      this.isLoading = true
      try {
        const branchId = (this.selectedBranch).toString()
        const token = localStorage.getItem('access_token')
        const headers = {
          'Authorization': `Bearer ${token}`
        }

        // Prepare all fetch promises
        const fetchHistorical = fetch(`http://localhost:8000/cashflow/historical?branchId=${branchId}&start_date=${this.getPastDate(90)}&end_date=${this.forecastStart}`, { headers })
        
        const fetchForecast = fetch('http://localhost:8000/cashflow/forecast', {
          method: 'POST',
          headers: { 
            'Content-Type': 'application/json',
            ...headers
          },
          body: JSON.stringify({ branchId, forecastStart: this.forecastStart, forecastEnd: this.forecastEnd })
        })

        const fetchInsights = fetch(`http://localhost:8000/cashflow/recommendations?branchId=${branchId}`, { headers })
        
        const fetchHighDemand = fetch(`http://localhost:8000/cashflow/high-demand?branchId=${branchId}`, { headers })

        const [histResp, forecastResp, insightsResp, highResp] = await Promise.all([
          fetchHistorical,
          fetchForecast,
          fetchInsights,
          fetchHighDemand
        ])

        if (!histResp.ok) throw new Error('Failed to fetch historical data')
        if (!forecastResp.ok) throw new Error('Failed to fetch forecast')
        if (!insightsResp.ok) throw new Error('Failed to fetch recommendations')
        if (!highResp.ok) throw new Error('Failed to fetch high demand days')

        const [histJson, forecastJson, insightsJson, highJson] = await Promise.all([
          histResp.json(),
          forecastResp.json(),
          insightsResp.json(),
          highResp.json()
        ])

        this.historicalData = histJson
        this.forecastData = forecastJson.items
        this.aiInsights = insightsJson
        this.highDemandDays = highJson

        console.log('Forecast generated successfully')
        this.renderChart()
      } catch (err) {
        console.error(err)
        alert('Failed to generate forecast')
      } finally {
        this.isLoading = false
      }
    },
    renderChart() {
      const ctx = document.getElementById('forecastChart')
      if (!ctx) return
      if (this.chartInstance) this.chartInstance.destroy()

      const labels = [
        ...this.historicalData.map(h => this.formatDate(h.date)),
        ...this.forecastData.map(f => this.formatDate(f.forecastDate))
      ]

      const historicalInflow = this.historicalData.map(h => h.cashInflow)
      const historicalOutflow = this.historicalData.map(h => h.cashOutflow)
      const forecastValues = this.forecastData.map(f => f.predictedDemand)

      const historyPadding = Array(forecastValues.length).fill(null)
      const forecastPadding = Array(historicalInflow.length).fill(null)

      const datasets = [
        {
          label: 'Historical Inflow',
          data: [...historicalInflow, ...historyPadding],
          backgroundColor: 'rgba(40, 167, 69, 0.6)'
        },
        {
          label: 'Historical Outflow',
          data: [...historicalOutflow, ...historyPadding],
          backgroundColor: 'rgba(220, 53, 69, 0.6)'
        },
        {
          label: 'Forecast Demand',
          data: [...forecastPadding, ...forecastValues],
          backgroundColor: this.forecastData.map(f =>
            f.confidence >= 0.8 ? 'rgba(40, 167, 69, 0.8)' :
            f.confidence >= 0.6 ? 'rgba(255, 193, 7, 0.8)' : 'rgba(220, 53, 69, 0.8)'
          )
        }
      ]

      const allDates = [
        ...this.historicalData.map(h => h.date),
        ...this.forecastData.map(f => f.forecastDate)
      ]
      
      const borderColors = allDates.map(dateStr => {
         return this.highDemandDays.includes(dateStr) ? '#dc3545' : 'transparent'
      })

      datasets.push({
        label: 'High-Demand Day Marker',
        data: Array(labels.length).fill(0), // Dummy data for border visualization
        type: 'line',
        pointBackgroundColor: 'transparent',
        borderColor: 'transparent', // Main line invisible
        pointBorderColor: borderColors,
        pointBorderWidth: 3,
        pointRadius: 6,
        pointHoverRadius: 8
      })

      this.chartInstance = new Chart(ctx, {
        type: 'bar',
        data: { labels, datasets },
        options: {
          responsive: true,
          plugins: { legend: { position: 'top' } },
          scales: { 
            y: { beginAtZero: true },
            x: { stacked: true } 
          }
        }
      })
    },
    formatDate(dateStr) {
      return new Date(dateStr).toLocaleDateString()
    },
    getPastDate(daysAgo) {
      const d = new Date()
      d.setDate(d.getDate() - daysAgo)
      return d.toISOString().slice(0, 10)
    }
  }
}
</script>

<style scoped>
/* Modern banking dashboard style */
.page-header {
  background-color: #f8f9fa;
  border-radius: 12px;
}
.stats-card {
  font-size: 0.9rem;
}
</style>
