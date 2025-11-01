<template>
  <div class="customer-dashboard">
    <!-- Fixed Header -->
    <Headerbar />

    <div class="d-flex">
      <!-- Fixed Sidebar -->
      <Sidebar />

      <!-- Main Content -->
      <main class="main flex-grow-1">
        <!-- Page Hero -->
        <div class="hero d-flex justify-content-between align-items-center p-4 mb-4 shadow-sm">
          <div>
            <h4 class="fw-bold text-white mb-1">Loan Application</h4>
            <p class="text-light mb-0">Apply for personal, home, or auto loans</p>
          </div>
          <div class="hero-icon">
            <i class="bi bi-bank text-white fs-2"></i>
          </div>
        </div>

        <!-- Loan Details -->
        <div class="card-custom mb-4">
          <h6 class="fw-semibold mb-3 text-primary">Loan Details</h6>
          <div class="row g-3 align-items-center">
            <div class="col-md-3">
              <label class="form-label small text-muted fw-semibold">Loan Type</label>
              <select class="form-select shadow-none border-light-subtle">
                <option>Personal Loan</option>
                <option>Home Loan</option>
                <option>Auto Loan</option>
              </select>
            </div>
            <div class="col-md-3">
              <label class="form-label small text-muted fw-semibold">Tenure</label>
              <select class="form-select shadow-none border-light-subtle">
                <option>3 Years</option>
                <option selected>5 Years</option>
                <option>10 Years</option>
              </select>
            </div>
            <div class="col-md-3">
              <label class="form-label small text-muted fw-semibold">Amount Requested</label>
              <input type="text" class="form-control shadow-none border-light-subtle" value="₹5,00,000" />
            </div>
            <div class="col-md-2">
              <label class="form-label small text-muted fw-semibold">Interest Rate</label>
              <input type="text" class="form-control shadow-none border-light-subtle" value="10% p.a." />
            </div>
            <div class="col-md-1 text-end mt-4">
              <button class="btn btn-primary w-100 rounded-pill shadow-sm">Apply</button>
            </div>
          </div>
        </div>

        <!-- AI Suggestions -->
        <div class="card-custom mb-4">
          <h6 class="fw-semibold mb-3 text-primary">AI Insights</h6>
          <ul class="list-unstyled mb-0">
            <li class="py-2 border-bottom">
              <i class="bi bi-check-circle-fill text-success me-2"></i>
              <strong>Eligibility:</strong> Eligible for Personal and Home Loans up to ₹10,00,000.
            </li>
            <li class="py-2 border-bottom">
              <i class="bi bi-lightbulb-fill text-warning me-2"></i>
              <strong>Recommended Loan:</strong> ₹5,00,000 for 5 years tenure.
            </li>
            <li class="py-2 border-bottom">
              <i class="bi bi-graph-up text-primary me-2"></i>
              <strong>AI Interest Rate:</strong> 9.5% p.a. (Based on your credit profile)
            </li>
            <li class="py-2">
              <i class="bi bi-shield-check text-info me-2"></i>
              <strong>Risk Status:</strong> No inconsistencies detected.
            </li>
          </ul>
          <p class="text-muted small mt-3">
            *These suggestions are auto-generated based on your financial history and credit score.
          </p>
        </div>

        <!-- Recent Loan Applications -->
        <div class="card-custom">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h6 class="fw-semibold text-primary mb-0">Recent Loan Applications</h6>
            <a href="#" class="text-decoration-none small text-primary fw-semibold">View All</a>
          </div>

          <div class="table-responsive">
            <table class="table align-middle table-borderless">
              <thead class="table-light">
                <tr>
                  <th>Loan ID</th>
                  <th>Type</th>
                  <th>Amount</th>
                  <th>Status</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>#LN001</td>
                  <td>Home Loan</td>
                  <td>₹20,00,000</td>
                  <td><span class="badge bg-success-subtle text-success px-3 py-2">Approved</span></td>
                  <td>10-Oct-2025</td>
                </tr>
                <tr>
                  <td>#LN002</td>
                  <td>Personal Loan</td>
                  <td>₹5,00,000</td>
                  <td><span class="badge bg-warning-subtle text-warning px-3 py-2">Pending</span></td>
                  <td>12-Oct-2025</td>
                </tr>
                <tr>
                  <td>#LN003</td>
                  <td>Auto Loan</td>
                  <td>₹8,50,000</td>
                  <td><span class="badge bg-danger-subtle text-danger px-3 py-2">Rejected</span></td>
                  <td>08-Oct-2025</td>
                </tr>
              </tbody>
            </table>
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

/* Hero Banner */
.hero {
  background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
  border-radius: 14px;
  color: #fff;
}

/* Card Styling */
.card-custom {
  background: #ffffff;
  border-radius: 14px;
  padding: 1.75rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transition: all 0.25s ease-in-out;
}
.card-custom:hover {
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
}

/* Text + Icons */
h6 {
  letter-spacing: 0.3px;
}
.text-primary {
  color: #1e3a8a !important;
}

/* Table */
.table thead {
  font-weight: 600;
  color: #334155;
}
.table tbody tr {
  border-bottom: 1px solid #f1f5f9;
}
.table tbody tr:hover {
  background-color: #f8fafc;
}

/* Scrollbar */
.main::-webkit-scrollbar {
  width: 8px;
}
.main::-webkit-scrollbar-thumb {
  background-color: #cbd5e1;
  border-radius: 10px;
}
.main::-webkit-scrollbar-thumb:hover {
  background-color: #94a3b8;
}
</style>
