<template>
  <div class="customer-dashboard">
    <!-- Fixed Header -->
    <Headerbar />

    <div class="d-flex">
      <!-- Sidebar -->
      <Sidebar />

      <!-- Main Content -->
      <main class="main flex-grow-1">
        <!-- Hero Section -->
        <div class="hero d-flex justify-content-between align-items-center p-4 mb-4 shadow-sm">
          <div>
            <h4 class="fw-bold text-white mb-1">AI Cheque Verification</h4>
            <p class="text-light mb-0">
              Upload your cheques for instant AI-powered verification and processing.
            </p>
          </div>
          <div class="hero-icon">
            <i class="bi bi-cloud-upload text-white fs-2"></i>
          </div>
        </div>

        <!-- Upload + AI Preview Section -->
        <div class="row g-4 mb-4">
          <!-- Upload Section -->
          <div class="col-lg-6">
            <div class="card border-0 shadow-sm p-4 h-100">
              <h6 class="fw-bold mb-3">Upload New Cheque</h6>
              <div
                class="upload-box text-center p-5 rounded-4 border-dashed d-flex flex-column justify-content-center align-items-center"
              >
                <i class="bi bi-upload fs-1 text-primary mb-3"></i>
                <p class="fw-semibold text-secondary mb-1">Drop your cheque here</p>
                <p class="text-muted small mb-3">or click to browse files</p>
                <button class="btn btn-primary px-4 mb-2">Choose File</button>
                <small class="text-muted">Supports JPG, PNG, PDF up to 10MB</small>
              </div>
            </div>
          </div>

          <!-- AI Preview Section -->
          <div class="col-lg-6">
            <div class="card border-0 shadow-sm p-4 h-100">
              <h6 class="fw-bold mb-3">AI Verification Status</h6>
              <div
                class="text-center text-muted p-5 d-flex flex-column justify-content-center align-items-center"
              >
                <i class="bi bi-shield-check fs-1 text-secondary mb-3"></i>
                <p>Upload a cheque to start AI verification</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Recent Cheque Submissions -->
        <div class="card border-0 shadow-sm p-4">
          <h6 class="fw-bold mb-3">Recent Cheque Submissions</h6>
          <div class="table-responsive">
            <table class="table align-middle">
              <thead class="table-light">
                <tr>
                  <th>Cheque ID</th>
                  <th>Amount</th>
                  <th>Date</th>
                  <th>Bank</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td class="fw-semibold">CH001234</td>
                  <td>₹2,450.00</td>
                  <td>15-Jan-2025</td>
                  <td>First National Bank</td>
                  <td><span class="badge bg-success-subtle text-success">Verified</span></td>
                  <td><i class="bi bi-eye text-primary"></i> View</td>
                </tr>
                <tr>
                  <td class="fw-semibold">CH001235</td>
                  <td>₹890.50</td>
                  <td>14-Jan-2025</td>
                  <td>City Bank</td>
                  <td><span class="badge bg-warning-subtle text-warning">Pending</span></td>
                  <td><i class="bi bi-eye text-primary"></i> View</td>
                </tr>
                <tr>
                  <td class="fw-semibold">CH001236</td>
                  <td>₹1,200.00</td>
                  <td>13-Jan-2025</td>
                  <td>Metro Bank</td>
                  <td><span class="badge bg-danger-subtle text-danger">Rejected</span></td>
                  <td><i class="bi bi-eye text-primary"></i> View</td>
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

/* Global layout */
.customer-dashboard {
  background-color: #f8fafc;
  height: 100vh;
  overflow: hidden;
}

/* Main content area scrolls only */
.main {
  margin-top: 70px; /* below header */
  margin-left: 230px; /* beside sidebar */
  padding: 2rem;
  height: calc(100vh - 70px);
  overflow-y: auto;
  background-color: #f8fafc;
}

/* Hero styling */
.hero {
  background: linear-gradient(90deg, #1a73e8 0%, #2563eb 100%);
  border-radius: 12px;
  color: #fff;
}

/* Upload Box */
.upload-box {
  background-color: #f9fafb;
  border: 2px dashed #cbd5e1;
  transition: all 0.3s ease;
}
.upload-box:hover {
  background-color: #f1f5ff;
  border-color: #1a73e8;
}
.border-dashed {
  border-style: dashed !important;
}

/* Cards */
.card {
  border-radius: 14px;
  background-color: #fff;
  transition: box-shadow 0.2s ease;
}
.card:hover {
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.08);
}

/* Table */
.table {
  font-size: 0.95rem;
}
.table thead {
  background-color: #f1f5f9;
  font-weight: 600;
}
.table tbody tr:hover {
  background-color: #f9fafb;
}

/* Scrollbar for main area */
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
