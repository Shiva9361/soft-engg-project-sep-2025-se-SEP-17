<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="userName" user-role="customer" />
        
        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Dashboard" user-type="customer" />
          
          <main class="col-lg-9">
            <!-- Welcome Section -->
            <div class="welcome-section modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">Good morning, {{ userName.split(/[ .]/)[0] }}! 👋</h2>
                  <p class="text-muted mb-0">Here's your financial overview for {{ currentDate }}</p>
                </div>
              </div>
            </div>

            <!-- Account Overview -->
            <div class="modern-card p-4 mb-4">
              <div class="d-flex justify-content-between align-items-center mb-4">
                <h5 class="fw-bold text-dark mb-0">Account Overview</h5>
              </div>
              
              <div class="row g-3">
                <div class="col-md-4">
                  <div class="metric-card text-center p-3 rounded-3 hover-lift">
                    <div class="metric-icon bg-success bg-opacity-10 text-success rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
                      <i class="bi bi-cash-stack"></i>
                    </div>
                    <h4 class="fw-bold text-dark mb-1">₹{{ availableBalance }}</h4>
                    <small class="text-muted">Current Balance</small>
                  </div>
                </div>
                <div class="col-md-4">
                  <div class="metric-card text-center p-3 rounded-3 hover-lift">
                    <div class="metric-icon bg-warning bg-opacity-10 text-warning rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
                      <i class="bi bi-clock-history"></i>
                    </div>
                    <h4 class="fw-bold text-dark mb-1">{{ loansCount }}</h4>
                    <small class="text-muted">Pending Loans</small>
                  </div>
                </div>
                <div class="col-md-4">
                  <div class="metric-card text-center p-3 rounded-3 hover-lift">
                    <div class="metric-icon bg-info bg-opacity-10 text-info rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
                      <i class="bi bi-arrow-left-right"></i>
                    </div>
                    <h4 class="fw-bold text-dark mb-1">{{ recentTransactions.length }}</h4>
                    <small class="text-muted">Recent Transactions</small>
                  </div>
                </div>

              </div>
            </div>

            <div class="row g-4">
              <!-- Recent Transactions -->
              <div class="col-md-6">
                <div class="modern-card p-4 h-100">
                  <div class="d-flex justify-content-between align-items-center mb-3">
                    <h6 class="fw-bold text-dark mb-0">Recent Transactions</h6>
                    <router-link to="#" class="text-primary text-decoration-none small fw-medium">
                      View All
                    </router-link>
                  </div>
                  
                  <div class="transaction-list">
                    <div v-for="(transaction, index) in recentTransactions" :key="index" 
                         class="transaction-item d-flex align-items-center justify-content-between p-3 border-bottom">
                      <div class="d-flex align-items-center gap-3">
                        <div :class="['transaction-icon rounded-circle d-flex align-items-center justify-content-center', 
                                     transaction.type === 'debit' ? 'bg-danger bg-opacity-10 text-danger' : 'bg-success bg-opacity-10 text-success']">
                          <i :class="transaction.icon"></i>
                        </div>
                        <div>
                          <div class="fw-medium text-dark">{{ transaction.description }}</div>
                          <small class="text-muted">{{ transaction.date }}</small>
                        </div>
                      </div>
                      <div :class="['fw-bold', transaction.type === 'debit' ? 'text-danger' : 'text-success']">
                        {{ transaction.amount }}
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Quick Actions -->
              <div class="col-md-6">
                <div class="modern-card p-4 h-100">
                  <h6 class="fw-bold text-dark mb-3">Quick Actions</h6>
                  
                  <div class="row g-3">
                    <div class="col-6" v-for="action in quickActions" :key="action.name">
                      <router-link :to="action.path" class="text-decoration-none">
                        <div class="action-card text-center p-3 rounded-3 hover-lift border">
                          <div :class="['action-icon rounded-circle d-inline-flex align-items-center justify-content-center mb-2', 
                                       action.bgClass]">
                            <i :class="action.icon"></i>
                          </div>
                          <div class="small fw-medium text-dark">{{ action.name }}</div>
                        </div>
                      </router-link>
                    </div>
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
  name: 'CustomerDashboard',
  components: {
    HeaderComponent,
    SidebarComponent
  },
  data() {
    return {
      userName: '',
      availableBalance: 0,
      recentTransactions: [],
      loansCount: 0,
      quickActions: [
        { name: 'Apply for Loan', path: '/customer/loan-application', icon: 'bi bi-cash-stack', bgClass: 'bg-warning bg-opacity-10 text-warning' },
        { name: 'Cheque Status', path: '/customer/cheque-validation', icon: 'bi bi-credit-card', bgClass: 'bg-info bg-opacity-10 text-info' },
        { name: 'View Tips', path: '/customer/personalized-tips', icon: 'bi bi-lightbulb', bgClass: 'bg-success bg-opacity-10 text-success' },
        { name: 'Locate Branch', path: '/customer/branch-map', icon: 'bi bi-geo-alt', bgClass: 'bg-primary bg-opacity-10 text-primary' }
      ]
    }
  },
  mounted() {
    this.userName = localStorage.getItem('user_name') || 'Customer';
    console.log('Username in Customer Dashboard.vue:', this.userName);
    this.fetchRecentTransactions();
    this.fetchAccountOverview();
    this.fetchLoans();
  },
  methods: {
    async fetchRecentTransactions(limit = 10) {
    try {
      const token = localStorage.getItem('access_token')
      const res = await fetch(`http://127.0.0.1:8000/transactions/me?limit=${limit}`, {
        method: "GET",
        headers: {
          "Accept": "application/json",
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {})
        }
      });

      if (!res.ok) {
        throw new Error(`Failed to fetch recent transactions. Status: ${res.status}`);
      }

      const data = await res.json();
      this.recentTransactions = data.map(tx => ({
        ...tx,
        icon: this.getIconForCategory(tx.category || tx.type)
      }));
      console.log("Recent Transactions:", this.recentTransactions);

    } catch (err) {
      console.error("Error fetching recent transactions:", err);
    }
  },

  getIconForCategory(category) {
      const cat = (category || '').toLowerCase();
      if (cat.includes('loan')) return 'bi bi-cash-coin';
      if (cat.includes('salary')) return 'bi bi-briefcase';
      if (cat.includes('food') || cat.includes('groceries')) return 'bi bi-cart';
      if (cat.includes('transport')) return 'bi bi-car-front';
      if (cat.includes('transfer')) return 'bi bi-arrow-left-right';
      if (cat.includes('deposit')) return 'bi bi-piggy-bank';
      if (cat.includes('withdrawal')) return 'bi bi-wallet2';
      return 'bi bi-receipt'; // Default
  },

    async fetchAccountOverview() {
      try {
        const token = localStorage.getItem('access_token');

        const res = await fetch(`http://127.0.0.1:8000/accounts/me`, {
          method: "GET",
          headers: {
            "Accept": "application/json",
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {})
          }
        });

        if (!res.ok) {
          throw new Error(`Failed to fetch account overview. Status: ${res.status}`);
        }

        const accounts = await res.json();  

        console.log("API Returned:", accounts);

        if (accounts.length > 0) {
          const rawBalance = accounts[0].balance;

      
          const numericBalance = parseFloat(rawBalance);

          this.availableBalance = Number(numericBalance.toFixed(2));
        } else {
          this.availableBalance = 0;
        }

        console.log("Available Balance:", this.availableBalance);

      } catch (err) {
        console.error("Error fetching available balance:", err);
      }
    },

    async fetchLoans() {
      // Implement fetching loans data if needed
      try {
        const token = localStorage.getItem('access_token');

        const res = await fetch(`http://127.0.0.1:8000/loans/me`, {
          method: "GET",
          headers: {
            "Accept": "application/json",
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {})
          }
        });

        if (!res.ok) {
          throw new Error(`Failed to fetch account overview. Status: ${res.status}`);
        }

        const loans = await res.json();   
        this.loansCount = loans.length;   

        console.log("Loan Count:", this.loansCount);

        console.log("Loan Counts", this.loansCount);

      } catch (err) {
        console.error("Error fetching available balance:", err);
      }
    }

  },
  computed: {
    currentDate() {
      return new Date().toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }
  }
}
</script>

<style scoped>
.welcome-section {
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  border-left: 4px solid var(--accent-teal);
}

.quick-balance {
  min-width: 180px;
}

.metric-icon {
  width: 50px;
  height: 50px;
}

.transaction-icon {
  width: 40px;
  height: 40px;
  font-size: 1rem;
}

.action-icon {
  width: 40px;
  height: 40px;
  font-size: 1.2rem;
}

.transaction-item:last-child {
  border-bottom: none !important;
}

.metric-card, .action-card {
  transition: all 0.3s ease;
  border: 1px solid var(--medium-gray);
}

.metric-card:hover, .action-card:hover {
  border-color: var(--secondary-blue);
  transform: translateY(-2px);
}
</style>
