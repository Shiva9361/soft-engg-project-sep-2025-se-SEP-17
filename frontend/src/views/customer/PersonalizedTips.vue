<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent user-name="John Doe" user-role="Customer" />
        
        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Personalized Tips" user-type="customer" />
          
          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">
                    Personalized Financial Tips 
                    <span class="badge bg-info fs-6">AI Generated</span>
                  </h2>
                  <p class="text-muted mb-0">Smart insights tailored to your spending patterns and financial goals</p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="stats-card bg-gradient-info text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Tips Generated</small>
                    <h4 class="fw-bold mb-0">{{ aiTips.length + savingSuggestions.length + investmentRecommendations.length }}</h4>
                  </div>
                </div>
              </div>
            </div>

            <!-- AI Tips Grid -->
            <div class="row g-4">
              <div class="col-lg-6" v-for="(tip, index) in allTips" :key="index">
                <div class="tip-card modern-card p-4 h-100 hover-lift">
                  <div class="d-flex align-items-start gap-3 mb-3">
                    <div :class="['tip-icon rounded-circle d-flex align-items-center justify-content-center', tip.iconClass]">
                      <i :class="tip.icon"></i>
                    </div>
                    <div>
                      <h5 class="fw-bold text-dark mb-1">{{ tip.title }}</h5>
                      <small class="text-muted">Generated {{ formatDate(tip.generatedAt) }}</small>
                    </div>
                  </div>
                  
                  <p class="text-dark mb-3">{{ tip.content }}</p>
                  
                  <!-- UPDATED: Removed Apply + Bookmark -->
                  <div class="tip-meta d-flex justify-content-start align-items-center mt-2">
                    <i class="bi bi-graph-up text-success me-2"></i>
                    <small class="text-muted">
                      Potential Impact: 
                      <strong class="text-success">{{ tip.impact || 'High' }}</strong>
                    </small>
                  </div>
                </div>
              </div>
            </div>

            <!-- Financial Health Score -->
            <div class="modern-card p-4 mt-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h5 class="fw-bold text-dark mb-2">Your Financial Health Score</h5>
                  <p class="text-muted mb-0">Based on spending habits, savings rate, and investment diversity</p>
                </div>
                <div class="col-md-4">
                  <div class="score-display text-center">
                    <div class="score-circle mx-auto position-relative mb-3" :style="scoreStyle">
                      <div class="score-value fw-bold text-dark">{{ healthScore || '--' }}</div>
                      <small class="text-muted">/100</small>
                    </div>
                    <div class="score-label fw-semibold" :class="scoreColorClass">{{ healthStatus || 'Loading...' }}</div>
                  </div>
                </div>
              </div>
              
              <div class="progress mt-3" style="height: 8px;">
                <div class="progress-bar" :class="scoreColorClass.replace('text-', 'bg-')" :style="`width: ${healthScore || 0}%`"></div>
              </div>
              
              <div class="row text-center mt-2">
                <div class="col">
                  <small class="text-muted">Analysis</small>
                  <div class="fw-semibold text-dark small" v-if="healthFactors.length === 0">No data</div>
                  <div class="fw-semibold text-dark small" v-else>
                    <ul class="list-unstyled mb-0">
                      <li v-for="(factor, i) in healthFactors.slice(0, 2)" :key="i">{{ factor }}</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>

            <!-- Monthly Insights -->
            <div class="modern-card p-4 mt-4">
              <h5 class="fw-bold text-dark mb-4">Monthly Spending Insights</h5>
              <div class="row g-4">
                <div class="col-md-4">
                  <div class="insight-card text-center p-3">
                    <div class="insight-icon bg-primary bg-opacity-10 text-primary rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
                      <i class="bi bi-cart3"></i>
                    </div>
                    <h4 class="fw-bold text-dark">{{ formatCurrency(spendingAnalysis.totalSpent) }}</h4>
                    <small class="text-muted">Monthly Spending</small>
                    <div class="trend text-success small mt-1">
                      {{ spendingAnalysis.categoryBreakdown ? Object.keys(spendingAnalysis.categoryBreakdown).length + ' Categories' : 'No Data' }}
                    </div>
                  </div>
                </div>
                <div class="col-md-4">
                  <div class="insight-card text-center p-3">
                    <div class="insight-icon bg-success bg-opacity-10 text-success rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
                      <i class="bi bi-piggy-bank"></i>
                    </div>
                    <h4 class="fw-bold text-dark">{{ spendingAnalysis.trends && spendingAnalysis.trends.length > 0 ? 'Analyzed' : '--' }}</h4>
                    <small class="text-muted">Savings Rate</small>
                    <div class="trend text-success small mt-1">
                      {{ spendingAnalysis.trends && spendingAnalysis.trends[0] ? spendingAnalysis.trends[0].substring(0, 20) + '...' : 'No trend data' }}
                    </div>
                  </div>
                </div>
                <div class="col-md-4">
                  <div class="insight-card text-center p-3">
                    <div class="insight-icon bg-warning bg-opacity-10 text-warning rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
                      <i class="bi bi-credit-card"></i>
                    </div>
                    <h4 class="fw-bold text-dark">{{ spendingAnalysis.anomalies ? spendingAnalysis.anomalies.length : 0 }}</h4>
                    <small class="text-muted">Anomalies Detected</small>
                    <div class="trend text-danger small mt-1">Check details</div>
                  </div>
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

export default {
  name: 'PersonalizedTips',
  components: { HeaderComponent, SidebarComponent },
  data() {
    return {
      aiTips: [],
      savingSuggestions: [],
      investmentRecommendations: [],
      spendingAnalysis: {
        totalSpent: 0,
        categoryBreakdown: {},
        trends: [],
        anomalies: []
      },
      healthScore: 0,
      healthStatus: '',
      healthFactors: []
    }
  },
  mounted() {
    this.fetchAllData()
  },
  methods: {
    getToken() {
      return localStorage.getItem('access_token')
    },
    async fetchAllData() {
       await Promise.all([
         this.fetchTips(),
         this.fetchHealthScore(),
         this.fetchSpendingAnalysis(),
         this.fetchSavings(),
         this.fetchInvestments()
       ])
    },
    async fetchTips() {
      try {
        const res = await fetch('http://127.0.0.1:8000/financial-advisory/tips', {
          headers: { Authorization: `Bearer ${this.getToken()}` }
        })
        if (!res.ok) throw new Error('Failed to fetch tips')
        const data = await res.json()
        this.aiTips = data.tips.map((tip, index) => ({
          tipId: tip.tipId,
          title: tip.title,
          content: tip.content,
          generatedAt: tip.generatedAt,
          impact: tip.priority ? 'High' : 'Medium',
          icon: this.getIcon(index),
          iconClass: this.getIconClass(index)
        }))
      } catch (e) {
        console.error(e)
      }
    },
    async fetchHealthScore() {
      try {
        const res = await fetch('http://127.0.0.1:8000/financial-advisory/health-score', {
          headers: { Authorization: `Bearer ${this.getToken()}` }
        })
        if (res.ok) {
           const data = await res.json()
           this.healthScore = data.score
           this.healthStatus = data.status
           this.healthFactors = data.factors || []
        }
      } catch (e) {
        console.error("Health score error", e)
      }
    },
    async fetchSpendingAnalysis() {
      try {
        const end = new Date()
        const start = new Date()
        start.setDate(start.getDate() - 30)
        
        const res = await fetch('http://127.0.0.1:8000/financial-advisory/spending-analysis', {
          method: 'POST',
          headers: { 
            'Authorization': `Bearer ${this.getToken()}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            startDate: start.toISOString().split('T')[0],
            endDate: end.toISOString().split('T')[0]
          })
        })
        if (res.ok) {
           this.spendingAnalysis = await res.json()
        }
      } catch (e) {
         console.error("Spending analysis error", e)
      }
    },
    async fetchSavings() {
      try {
        const res = await fetch('http://127.0.0.1:8000/financial-advisory/savings', {
          headers: { Authorization: `Bearer ${this.getToken()}` }
        })
        if (res.ok) {
           const data = await res.json()
           this.savingSuggestions = data.suggestions.map(s => ({
             title: 'Saving Suggestion',
             content: s,
             generatedAt: new Date().toISOString(),
             priority: 1,
             iconClass: 'bg-info bg-opacity-10 text-info',
             icon: 'bi bi-piggy-bank'
           }))
        }
      } catch (e) { console.error(e) }
    },
    async fetchInvestments() {
      try {
        const res = await fetch('http://127.0.0.1:8000/financial-advisory/investment-recommendations?riskProfile=moderate', {
          headers: { Authorization: `Bearer ${this.getToken()}` }
        })
        if (res.ok) {
           const data = await res.json()
           this.investmentRecommendations = data.recommendations.map(r => ({
             title: 'Investment Idea',
             content: r,
             generatedAt: new Date().toISOString(),
             priority: 2,
             iconClass: 'bg-primary bg-opacity-10 text-primary',
             icon: 'bi bi-graph-up'
           }))
        }
      } catch (e) { console.error(e) }
    },
    getIcon(index) {
      const icons = ['bi bi-robot', 'bi bi-pie-chart', 'bi bi-graph-down', 'bi bi-credit-card']
      return icons[index % icons.length]
    },
    getIconClass(index) {
      const classes = [
        'bg-primary bg-opacity-10 text-primary',
        'bg-info bg-opacity-10 text-info',
        'bg-warning bg-opacity-10 text-warning',
        'bg-success bg-opacity-10 text-success'
      ]
      return classes[index % classes.length]
    },
    formatDate(dateStr) {
      if (!dateStr) return ''
      const d = new Date(dateStr)
      return d.toLocaleDateString()
    },
    formatCurrency(val) {
       return '₹' + (val || 0).toLocaleString()
    }
  },
  computed: {
    allTips() {
       return [
         ...this.aiTips, 
         ...this.savingSuggestions,
         ...this.investmentRecommendations
       ]
    },
    scoreColorClass() {
      if (this.healthScore >= 80) return 'text-success'
      if (this.healthScore >= 50) return 'text-info'
      return 'text-warning'
    },
    scoreStyle() {
      const percent = this.healthScore
      return {
        background: `conic-gradient(var(--success-green) 0% ${percent}%, #e2e8f0 ${percent}% 100%)`
      }
    }
  }
}
</script>

<style scoped>
.tip-icon { width: 48px; height: 48px; flex-shrink: 0; }
.tip-card { transition: all 0.3s ease; border-left: 4px solid transparent; }
.tip-card:hover { border-left-color: var(--accent-teal); transform: translateY(-2px); }
.score-circle {
  width: 100px; height: 100px;
  background: conic-gradient(var(--success-green) 0% 78%, #e2e8f0 78% 100%);
  border-radius: 50%; display: flex; align-items: center; justify-content: center; position: relative;
}
.score-circle::before { content: ''; position: absolute; width: 80px; height: 80px; background: white; border-radius: 50%; }
.score-value { font-size: 1.75rem; position: relative; z-index: 1; }
.insight-icon { width: 60px; height: 60px; font-size: 1.5rem; }
.insight-card { transition: all 0.3s ease; border-radius: 12px; border: 1px solid var(--medium-gray); }
.insight-card:hover { border-color: var(--secondary-blue); transform: translateY(-2px); }
.trend { font-weight: 600; }
</style>
