<template>
  <div class="customer-dashboard">
    <!-- Header -->
     <Headerbar />

    <div class="container-fluid d-flex">
      <!-- Sidebar -->
      <Sidebar />
     
      <!-- Main Content -->
      <main class="main flex-grow-1">
        <!-- Hero -->
        <div class="hero p-4 mb-4 d-flex justify-content-between align-items-center">
          <div>
            <h4 class="fw-bold text-white mb-1">Welcome back, John!</h4>
            <p class="text-light mb-0">Manage your banking with AI-powered insights</p>
          </div>
          <div class="hero-icon">
            <i class="bi bi-person-circle text-white fs-2"></i>
          </div>
        </div>

        <!-- Account Balance -->
        <div class="card shadow-sm border-0 p-4 mb-4">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <div>
              <h6 class="fw-bold mb-2">Account Balance</h6>
              <h3 class="fw-bold text-dark mb-0">₹28,500</h3>
              <small class="text-muted">Primary Savings Account</small>
            </div>
  
          </div>
          <div class="d-flex gap-3 flex-wrap">
            <router-link to="/transfermoney" class="btn btn-primary">
              <i class="bi bi-arrow-left-right me-2"></i>
              Transfer Money
            </router-link>

            <button class="btn btn-outline-primary">
              <i class="bi bi-download me-2"></i>Download Statement
            </button>
          </div>
        </div>

        <!-- Quick AI Actions -->
        <div class="card shadow-sm border-0 p-4 mb-4">
          <h6 class="fw-bold mb-3">AI-Powered Quick Actions</h6>
          <div class="row g-3">
            <div class="col-md-4 col-lg-3">
              <div class="action-card bg-soft-blue">
                <i class="bi bi-journal-check text-primary fs-5 me-2"></i>
                <div>
                  <h6 class="fw-bold mb-1">Check Validation</h6>
                  <small>AI-powered cheque verification</small>
                </div>
              </div>
            </div>
            <div class="col-md-4 col-lg-3">
              <div class="action-card bg-soft-green">
                <i class="bi bi-robot text-success fs-5 me-2"></i>
                <div>
                  <h6 class="fw-bold mb-1">AI Chatbot</h6>
                  <small>Instant banking help</small>
                </div>
              </div>
            </div>
            <div class="col-md-4 col-lg-3">
              <div class="action-card bg-soft-yellow">
                <i class="bi bi-lightbulb text-warning fs-5 me-2"></i>
                <div>
                  <h6 class="fw-bold mb-1">Financial Insights</h6>
                  <small>AI-driven spending analysis</small>
                </div>
              </div>
            </div>
            <div class="col-md-4 col-lg-3">
              <div class="action-card bg-soft-purple">
                <i class="bi bi-geo-alt text-purple fs-5 me-2"></i>
                <div>
                  <h6 class="fw-bold mb-1">Branch Locator</h6>
                  <small>AI-powered branch suggestions</small>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Recent Transactions -->
        <div class="card shadow-sm border-0 p-4">
          <h6 class="fw-bold mb-3">Recent Transactions</h6>
          <div class="transaction-item">
            <strong>29-Oct-2025</strong> • UPI Payment • <span class="text-danger">₹850</span>
          </div>
          <div class="transaction-item">
            <strong>27-Oct-2025</strong> • Salary Credit • <span class="text-success">₹75,000</span>
          </div>
          <div class="transaction-item">
            <strong>26-Oct-2025</strong> • Netflix Subscription • <span class="text-danger">₹499</span>
          </div>
          <div class="transaction-item">
            <strong>25-Oct-2025</strong> • Grocery Purchase • <span class="text-danger">₹2,350</span>
          </div>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import Headerbar from '@/components/Headerbar.vue'
import Sidebar from '@/components/Sidebar.vue'
</script>

<style scoped>
@import "https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css";
@import "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css";

.customer-dashboard {
  background-color: #f8fafc;
  height: 100vh;
  overflow: hidden; /* Prevent global scroll */
}


/* === MAIN CONTENT AREA === */
.main {
  margin-top: 70px; /* below fixed header */
  margin-left: 230px; /* beside fixed sidebar */
  padding: 2rem;
  height: calc(100vh - 70px);
  overflow-y: auto; /* 🆕 Only main content scrolls */
  background-color: #f8fafc;
}

/* Sidebar items */
.nav-item {
  padding: 0.6rem 1rem;
  border-radius: 8px;
  margin-bottom: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  font-weight: 500;
}
.nav-item.active,
.nav-item:hover {
  background-color: #e8f0fe;
  color: #1a73e8;
}

/* Hero */
.hero {
  background: #1a73e8;
  border-radius: 12px;
  color: #fff;
}

/* Action cards */
.action-card {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 1rem;
  border-radius: 10px;
  transition: all 0.2s ease;
}
.action-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.08);
}

/* Transactions */
.transaction-item {
  padding: 0.6rem 0;
  border-bottom: 1px dotted #d1d5db;
  font-size: 0.95rem;
}

/* Soft color backgrounds */
.bg-soft-blue {
  background-color: #eef4ff;
}
.bg-soft-green {
  background-color: #e8f9f0;
}
.bg-soft-yellow {
  background-color: #fff9e6;
}
.bg-soft-purple {
  background-color: #f4f0ff;
}
.text-purple {
  color: #7e57c2;
}
</style>
