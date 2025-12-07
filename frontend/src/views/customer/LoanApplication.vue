<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="userName" user-role="customer" />
        
        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Loan Application" user-type="customer" />
          
          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">
                    Loan Application <span class="badge bg-success fs-6">AI Optimized</span>
                  </h2>
                  <p class="text-muted mb-0">
                    Get personalized loan offers with AI-powered eligibility assessment
                  </p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="stats-card bg-gradient-success text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Credit Score</small>
                    <h4 class="fw-bold mb-0">780</h4>
                  </div>
                </div>
              </div>
            </div>

            <div class="row g-4">
              <!-- Loan Application Form -->
              <div class="col-lg-8">
                <div class="modern-card p-4">
                  <h5 class="fw-bold text-dark mb-4">Apply for New Loan</h5>
                  
                  <div class="row g-4">
                    <div class="col-md-6">
                      <label class="form-label fw-semibold text-dark">Loan Type</label>
                      <select v-model="loanType" class="form-select fs-6 fw-semibold" @change="updateEligibility">
                        <option value="PERSONAL">Personal Loan</option>
                        <option value="HOME">Home Loan</option>
                        <option value="VEHICLE">Vehicle Loan</option>
                        <option value="EDUCATION">Education Loan</option>
                        <option value="BUSINESS">Business Loan</option>
                      </select>
                    </div>

                    <div class="col-md-6">
                      <label class="form-label fw-semibold text-dark">Amount</label>
                      <div class="input-group">
                        <span class="input-group-text bg-light border-end-0">₹</span>
                        <input type="number" class="form-control border-start-0 fs-5 fw-bold text-dark" 
                               v-model.number="amount" @input="updateEligibility">
                      </div>
                    </div>

                    <div class="col-md-6">
                      <label class="form-label fw-semibold text-dark">Tenure</label>
                      <div class="input-group">
                        <select class="form-select fs-6 fw-semibold" v-model.number="tenure" @change="updateEligibility">
                          <option :value="1">1 Year</option>
                          <option :value="2">2 Years</option>
                          <option :value="5">5 Years</option>
                          <option :value="7">7 Years</option>
                          <option :value="10">10 Years</option>
                        </select>
                        <span class="input-group-text bg-light">Years</span>
                      </div>
                    </div>

                    <div class="col-md-6">
                      <label class="form-label fw-semibold text-dark">Interest Rate</label>
                      <div class="interest-rate-display p-3 bg-light rounded-3 text-center">
                        <div class="text-muted small">AI Recommended Rate</div>
                        <div class="fs-4 fw-bold text-success">{{ eligibility ? eligibility.interestRate : 0 }}% p.a.</div>
                      </div>
                    </div>

                    <div class="col-md-12">
                      <div class="d-grid">
                        <button class="btn btn-success-modern py-3 fw-semibold" @click="submitLoan">
                          <i class="bi bi-send-check me-2"></i>
                          Submit Loan Application
                        </button>
                      </div>
                    </div>

                    <div class="col-md-12 mt-3" v-if="eligibility">
                      <div class="alert" :class="eligibility.isEligible ? 'alert-success' : 'alert-danger'">
                        <strong>Eligibility Status:</strong>
                        {{ eligibility.isEligible ? 'You are eligible!' : 'Not eligible for this loan.' }}
                        <div v-if="eligibility.isEligible">
                          Max Loan Amount: ₹{{ eligibility.maxLoanAmount }} <br>
                          Recommended Tenure: {{ eligibility.recommendedTenure }} years
                        </div>
                      </div>

                      <!-- Optional: show AI conditions -->
                      <div v-if="eligibility.conditions && eligibility.conditions.length" class="mt-2">
                        <strong>Conditions:</strong>
                        <ul>
                          <li v-for="cond in eligibility.conditions" :key="cond">{{ cond }}</li>
                        </ul>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Recent Applications -->
                <div class="modern-card p-4 mt-4">
                  <h5 class="fw-bold text-dark mb-4">Recent Loan Applications</h5>
                  <div class="applications-list">
                    <div v-for="application in recentApplications" :key="application.applicationId" 
                         class="application-item p-3 border-bottom">
                      <div class="row align-items-center">
                        <div class="col-md-4">
                          <div class="fw-semibold text-dark">{{ application.applicationId }}</div>
                          <small class="text-muted">{{ application.loanType }}</small>
                        </div>
                        <div class="col-md-3">
                          <div class="fw-bold text-dark">₹{{ application.requestedAmount }}</div>
                        </div>
                        <div class="col-md-3">
                          <span :class="['status-badge', getStatusClass(application.status)]">
                            {{ application.status }}
                          </span>
                        </div>
                        <div class="col-md-2 text-end">
                          <button class="btn btn-sm btn-outline-primary" @click="viewApplication(application.applicationId)">
                            View
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- AI Suggestions Sidebar -->
              <div class="col-lg-4">
                <div class="modern-card p-4 h-100">
                  <div class="d-flex align-items-center gap-3 mb-4">
                    <div class="section-icon bg-warning bg-opacity-10 text-warning rounded-circle d-flex align-items-center justify-content-center">
                      <i class="bi bi-stars fs-5"></i>
                    </div>
                    <h5 class="fw-bold text-dark mb-0">AI Suggestions</h5>
                  </div>

                  <div class="suggestions-list">
                    <div v-if="eligibility" class="suggestion-item p-3 border-bottom">
                      <div class="d-flex align-items-start gap-3">
                        <div class="suggestion-icon bg-success bg-opacity-10 text-success rounded-circle d-flex align-items-center justify-content-center">
                          <i class="bi bi-check-lg"></i>
                        </div>
                        <div>
                          <div class="fw-semibold text-dark mb-1">
                            {{ eligibility.isEligible ? 'Eligibility Confirmed' : 'Eligibility Denied' }}
                          </div>
                          <small class="text-muted">
                            You qualify for a maximum of ₹{{ eligibility.maxLoanAmount }} for {{ loanType }}.
                            Recommended Tenure: {{ eligibility.recommendedTenure }} years
                          </small>
                        </div>
                      </div>
                    </div>

                    <div v-else class="text-muted p-3">Eligibility data not loaded yet.</div>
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
  name: 'LoanApplication',
  components: { HeaderComponent, SidebarComponent },

  data() {
    return {
      loanType: 'PERSONAL',
      userName: '',
      amount: 500000,
      tenure: 5,
      purpose: 'Personal',
      recentApplications: [],
      eligibility: null,
      checkingEligibility: false
    }
  },

  mounted() {
    this.fetchLoans()
    this.updateEligibility()
    this.userName = localStorage.getItem('user_name') || 'Customer';
  },

  methods: {
    getToken() {
      return localStorage.getItem('access_token')
    },

    async fetchLoans() {
      try {
        const res = await fetch('http://127.0.0.1:8000/loans/me', {
          headers: { Authorization: `Bearer ${this.getToken()}` }
        })
        if (!res.ok) throw new Error('Failed to fetch loans')
        this.recentApplications = await res.json()
      } catch (e) {
        console.error(e)
      }
    },

    async updateEligibility() {
      if (this.checkingEligibility) return
      this.checkingEligibility = true
      try {
        const res = await fetch(`http://127.0.0.1:8000/loans/eligibility?loan_type=${this.loanType}&amount=${this.amount}`, {
          headers: { Authorization: `Bearer ${this.getToken()}` }
        })
        if (!res.ok) throw new Error('Eligibility check failed')
        const data = await res.json()
        console.log(data)

        // Normalize API response
        this.eligibility = {
          isEligible: data.isEligible,
          maxLoanAmount: Number(data.maxLoanAmount),
          recommendedTenure: (data.recommendedTenure / 12).toFixed(1), // months -> years
          interestRate: data.interestRate,
          conditions: data.conditions || []
        }
      } catch (e) {
        console.error(e)
      } finally {
        this.checkingEligibility = false
      }
    },

    async submitLoan() {
      if (!this.eligibility || !this.eligibility.isEligible) {
        alert('You are not eligible for this loan.')
        return
      }

      const payload = {
        loanType: this.loanType,
        requestedAmount: this.amount,
        tenure: this.tenure,
        purpose: this.purpose
      }

      try {
        const res = await fetch('http://127.0.0.1:8000/loans/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${this.getToken()}`
          },
          body: JSON.stringify(payload)
        })
        if (!res.ok) {
          const err = await res.json()
          console.error('Loan submission failed:', err)
          return
        }
        const newLoan = await res.json()
        this.recentApplications.unshift(newLoan)
        alert('Loan submitted successfully!')
        this.updateEligibility()
      } catch (e) {
        console.error(e)
      }
    },

    viewApplication(applicationId) {
      alert('View details for Application ID: ' + applicationId)
    },

    getStatusClass(status) {
      switch(status) {
        case 'APPROVED': return 'status-approved'
        case 'PENDING': return 'status-pending'
        case 'REJECTED': return 'status-rejected'
        case 'DRAFT': return 'status-draft'
        case 'SUBMITTED': return 'status-submitted'
        case 'UNDER_REVIEW': return 'status-under-review'
        default: return ''
      }
    }
  }
}
</script>

<style scoped>
.interest-rate-display {
  border-left: 4px solid var(--success-green);
}
.application-item:hover {
  background-color: #f8fafc;
  border-radius: 8px;
}
.suggestion-item:hover {
  background-color: #f8fafc;
  border-radius: 8px;
}
.status-approved { color: #198754; font-weight: 600; }
.status-pending { color: #ffc107; font-weight: 600; }
.status-rejected { color: #dc3545; font-weight: 600; }
.status-draft { color: #6c757d; font-weight: 600; }
.status-submitted { color: #0d6efd; font-weight: 600; }
.status-under-review { color: #fd7e14; font-weight: 600; }
</style>