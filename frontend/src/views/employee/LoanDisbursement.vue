<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="userName" user-role="Employee" />
        
        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Loan Disbursement" user-type="employee" />
          
          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">Loan Distribution Queue</h2>
                  <p class="text-muted mb-0">Final review and disbursement of approved loans</p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="stats-card bg-gradient-primary text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Today's Tasks</small>
                    <h4 class="fw-bold mb-0">8</h4>
                  </div>
                </div>
              </div>
            </div>

            <!-- Recent Activity -->
            <!-- SECTION 1: Pending (AI Process) -->
            <div class="modern-card p-4 mt-4">
              <h5 class="fw-bold text-dark mb-4">Pending Distribution (AI Process)</h5>
              <div v-if="pendingLoans.length === 0" class="text-muted text-center py-3">No pending loans.</div>
              
              <div
                v-for="activity in pendingLoans"
                :key="activity.id"
                class="d-flex justify-content-between align-items-center border border-2 border-dashed rounded-3 p-3 mb-2">

                <div>
                  <div class="fw-bold text-dark">Loan #{{ activity.id }}</div>
                  <small class="text-muted d-block">{{ activity.loanType }} - {{ activity.purpose }}</small>
                  <div class="mt-1">
                    <span class="fw-bold text-dark fs-5">₹{{ activity.amount.toLocaleString() }}</span>
                  </div>
                  <div class="mt-2">
                    <span class="badge bg-primary">Submitted</span>
                  </div>
                </div>

                <div class="d-flex gap-2">
                  <button class="btn btn-primary fw-semibold" @click="processLoan(activity)">
                    <i class="bi bi-cpu me-1"></i> Process with AI
                  </button>
                </div>
              </div>
            </div>

            <!-- SECTION 2: Requires Review (Manual Action) -->
            <div class="modern-card p-4 mt-4">
              <h5 class="fw-bold text-dark mb-4">Requires Manual Review</h5>
              <div v-if="underReviewLoans.length === 0" class="text-muted text-center py-3">No loans requiring review.</div>

              <div
                v-for="activity in underReviewLoans"
                :key="activity.id"
                class="d-flex justify-content-between align-items-center border border-2 border-warning rounded-3 p-3 mb-2 bg-warning bg-opacity-10">

                <div>
                  <div class="fw-bold text-dark">Loan #{{ activity.id }}</div>
                  <small class="text-muted d-block">{{ activity.loanType }} - {{ activity.purpose }}</small>
                  <div class="mt-1">
                    <span class="fw-bold text-dark fs-5">₹{{ activity.amount.toLocaleString() }}</span>
                  </div>
                  <!-- AI ANALYSIS DISPLAY --->
                  <div class="mt-2 text-danger fw-bold">
                    <i class="bi bi-exclamation-triangle-fill me-1"></i>
                    AI Flagged: High Risk (Score: {{ activity.riskScore }})
                  </div>
                </div>

                <div class="d-flex gap-2">
                  <button class="btn btn-sm btn-success fw-semibold" @click="updateStatus(activity, 'APPROVED')">
                    <i class="bi bi-check-lg me-1"></i> Approve
                  </button>
                  <button class="btn btn-sm btn-danger fw-semibold" @click="updateStatus(activity, 'REJECTED')">
                    <i class="bi bi-x-lg me-1"></i> Reject
                  </button>
                </div>
              </div>
            </div>

            <!-- SECTION 3: History -->
            <div class="modern-card p-4 mt-4">
              <h5 class="fw-bold text-dark mb-4">processed History</h5>
              <div v-if="historyLoans.length === 0" class="text-muted text-center py-3">No history found.</div>

              <div
                v-for="activity in historyLoans"
                :key="activity.id"
                class="d-flex justify-content-between align-items-center border-bottom p-3 mb-2">

                <div>
                  <div class="fw-bold text-dark">Loan #{{ activity.id }}</div>
                  <small class="text-muted d-block">{{ activity.loanType }} - {{ activity.purpose }}</small>
                  <div class="mt-1">
                    <span class="fw-bold text-dark fs-5">₹{{ activity.amount.toLocaleString() }}</span>
                  </div>
                </div>

                <div class="text-end">
                  <span v-if="activity.status === 'APPROVED'" class="badge bg-success mb-1">Approved</span>
                  <span v-else class="badge bg-danger mb-1">Rejected</span>
                  <div class="small text-muted">Risk: {{ activity.riskScore }}</div>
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
  name: 'EmployeeDashboard',
  components: { HeaderComponent, SidebarComponent },

  data() {
    return {
      userName: '',
      apiBase: "http://127.0.0.1:8000",
      recentActivities: [],
    }
  },

  computed: {
    pendingLoans() {
      return this.recentActivities.filter(l => l.status === 'SUBMITTED');
    },
    underReviewLoans() {
      return this.recentActivities.filter(l => l.status === 'UNDER_REVIEW');
    },
    historyLoans() {
      return this.recentActivities.filter(l => ['APPROVED', 'REJECTED'].includes(l.status));
    }
  },

  mounted() {
    this.fetchAllLoans();
    this.userName = localStorage.getItem('user_name') || 'Employee';
  },

  methods: {
    
    async fetchAllLoans() {
      try {
        const res = await fetch(`${this.apiBase}/loans/all`, { // Fetch ALL
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${localStorage.getItem("access_token")}`
          }
        });
        if (!res.ok) throw new Error("Failed to fetch loans");
        const data = await res.json();

        this.recentActivities = data.map(l => ({
          id: l.applicationId,
          chequeNumber: l.applicationId, 
          amount: l.requestedAmount,
          loanType: l.loanType,
          purpose: l.purpose,
          status: l.status,
          riskScore: l.riskScore
        }));
      } catch (error) {
        console.error("Error loading loans:", error);
      }
    },

    async processLoan(activity) {
      if (!confirm(`Process Loan #${activity.id} with AI?`)) return;

      try {
        const res = await fetch(`${this.apiBase}/loans/${activity.id}/process`, {
          method: "PATCH",
          headers: { 
            "Content-Type": "application/json",
            "Authorization": `Bearer ${localStorage.getItem("access_token")}`
          }
        });

        if (!res.ok) {
          const err = await res.json();
          throw new Error(err.detail || "Failed to process loan");
        }

        const updatedLoan = await res.json();
        
        const index = this.recentActivities.findIndex(l => l.id === activity.id);
        if (index !== -1) {
             this.recentActivities[index] = {
                ...this.recentActivities[index],
                status: updatedLoan.status,
                riskScore: updatedLoan.riskScore
             };
             // Force refresh
             this.recentActivities = [...this.recentActivities];
        }

        alert(`Processed! Status: ${updatedLoan.status} (Score: ${updatedLoan.riskScore})`);

      } catch (error) {
        console.error(error);
        alert(error.message);
      }
    },

    
    async updateStatus(activity, newStatus) {
      if (!confirm(`Are you sure you want to ${newStatus} Loan #${activity.id}?`)) return;

      try {
        const res = await fetch(`${this.apiBase}/loans/${activity.id}/status`, {
          method: "PATCH",
          headers: { 
            "Content-Type": "application/json",
            "Authorization": `Bearer ${localStorage.getItem("access_token")}`
          },
          body: JSON.stringify({ status: newStatus, remarks: "Manual action by employee" })
        });

        if (!res.ok) {
          const err = await res.json();
          throw new Error(err.detail || "Failed to update status");
        }

        const updatedLoan = await res.json();
        
        
        const index = this.recentActivities.findIndex(l => l.id === activity.id);
        if (index !== -1) {
             // We replace the object to trigger reactivity
             this.recentActivities[index] = {
                ...this.recentActivities[index],
                status: updatedLoan.status
             };
             
             this.recentActivities = [...this.recentActivities];
        }

        alert(`Loan ${newStatus} successfully!`);

      } catch (error) {
        console.error(error);
        alert(error.message);
      }
    }
  }
}
</script>

<style scoped>
.metric-card {
  transition: all 0.3s ease;
  border: 1px solid var(--medium-gray);
}

.metric-card:hover {
  border-color: var(--secondary-blue);
  transform: translateY(-5px);
}

.metric-icon {
  width: 60px;
  height: 60px;
}

.task-status {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-pending {
  background-color: var(--warning-orange);
}

.status-in-progress {
  background-color: var(--secondary-blue);
}

.status-completed {
  background-color: var(--success-green);
}

.task-item {
  transition: all 0.3s ease;
}

.task-item:hover {
  background-color: #f8fafc;
  border-radius: 8px;
}

.action-icon {
  width: 50px;
  height: 50px;
  font-size: 1.25rem;
}

.action-card {
  transition: all 0.3s ease;
  border: 1px solid var(--medium-gray);
}

.action-card:hover {
  border-color: var(--secondary-blue);
  transform: translateY(-2px);
}

.activity-icon {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
}

.activity-item {
  transition: all 0.3s ease;
}

.activity-item:hover {
  background-color: #f8fafc;
  border-radius: 8px;
}
</style>
