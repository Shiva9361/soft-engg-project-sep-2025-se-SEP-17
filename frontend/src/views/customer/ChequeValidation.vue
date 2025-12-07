<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="userName" user-role="customer" />
        
        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Cheque Validation" user-type="customer" />
          
          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">
                    Cheque Validation 
                    <span class="badge bg-primary fs-6">AI Powered</span>
                  </h2>
                  <p class="text-muted mb-0">Upload cheques for instant AI validation and signature verification</p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="stats-card bg-gradient-primary text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Processing Time</small>
                    <h4 class="fw-bold mb-0">< 30s</h4>
                  </div>
                </div>
              </div>
            </div>

            <div class="row g-4">
              <!-- Upload Section -->
              <div class="col-lg-6">
                <div class="modern-card p-4 h-100">
                  <div class="d-flex align-items-center gap-3 mb-4">
                    <div class="section-icon bg-primary bg-opacity-10 text-primary rounded-circle d-flex align-items-center justify-content-center">
                      <i class="bi bi-cloud-arrow-up fs-5"></i>
                    </div>
                    <div>
                      <h5 class="fw-bold text-dark mb-1">Upload Cheque</h5>
                      <p class="text-muted small mb-0">Supported: JPG, PNG, PDF • Max 10MB</p>
                    </div>
                  </div>

                  <!-- Input Fields -->
                  <div class="mb-4">
                    <label for="accountNumber" class="form-label fw-semibold">Account Number</label>
                    <input type="text" class="form-control" id="accountNumber" v-model="accountNumber" placeholder="Enter account number">
                  </div>

                  <div class="mb-4">
                    <label for="amount" class="form-label fw-semibold">Amount</label>
                    <div class="input-group">
                      <span class="input-group-text">₹</span>
                      <input type="number" class="form-control" id="amount" v-model="amount" placeholder="Enter amount">
                    </div>
                  </div>

                  <div class="upload-area border-2 border-dashed rounded-3 p-5 text-center mb-4" @click="triggerFileInput">
                    <i class="bi bi-file-earmark-image display-4 text-muted mb-3"></i>
                    <h6 class="fw-semibold text-dark mb-2" v-if="!selectedFile">Drop your cheque image here</h6>
                    <h6 class="fw-semibold text-dark mb-2" v-else>{{ selectedFile.name }}</h6>
                    <p class="text-muted small mb-3" v-if="!selectedFile">or click to browse files</p>
                    <input type="file" class="d-none" id="chequeUpload" ref="fileInput" @change="handleFileUpload" accept="image/*">

                    <button class="btn btn-primary-modern" v-if="!selectedFile">
                      <i class="bi bi-folder2-open me-2"></i>
                      Select File
                    </button>
                  </div>

                  <div class="d-grid">
                    <button class="btn btn-success-modern py-3" @click="validateCheque" :disabled="isLoading || !isFormValid">
                      <span v-if="isLoading" class="spinner-border spinner-border-sm me-2"></span>
                      <i class="bi bi-shield-check me-2" v-else></i>
                      {{ isLoading ? 'Processing...' : 'Process with AI Validation' }}
                    </button>
                  </div>

                  <div v-if="error" class="alert alert-danger mt-3">{{ error }}</div>
                </div>
              </div>

              <!-- AI Preview Section -->
              <div class="col-lg-6">
                <div class="modern-card p-4 h-100">
                  <div class="d-flex align-items-center gap-3 mb-4">
                    <div class="section-icon bg-success bg-opacity-10 text-success rounded-circle d-flex align-items-center justify-content-center">
                      <i class="bi bi-robot fs-5"></i>
                    </div>
                    <div>
                      <h5 class="fw-bold text-dark mb-1">AI Validation Results</h5>
                      <p class="text-muted small mb-0">Real-time analysis and suggestions</p>
                    </div>
                  </div>

                  <div class="validation-results" v-if="validationResult">

                    <div class="result-item d-flex justify-content-between align-items-center p-3 border-bottom">
                      <div class="d-flex align-items-center gap-3">
                        <div class="status-indicator" :class="validationResult.is_valid ? 'bg-success' : 'bg-danger'"></div>
                        <div>
                          <div class="fw-medium text-dark">Validation Status</div>
                          <small class="text-muted">Overall result</small>
                        </div>
                      </div>
                      <div class="fw-bold" :class="validationResult.is_valid ? 'text-success' : 'text-danger'">
                        {{ validationResult.is_valid ? 'Valid' : 'Invalid' }}
                      </div>
                    </div>

                    <div class="result-item d-flex justify-content-between align-items-center p-3 border-bottom">
                      <div class="d-flex align-items-center gap-3">
                        <div class="status-indicator bg-info"></div>
                        <div>
                          <div class="fw-medium text-dark">Message</div>
                          <small class="text-muted">System response</small>
                        </div>
                      </div>
                      <div class="text-dark fw-bold text-end" style="max-width: 200px;">
                        {{ validationResult.message }}
                      </div>
                    </div>

                    <div v-if="validationResult.validated_data">
                      <div class="result-item d-flex justify-content-between align-items-center p-3 border-bottom"
                           v-for="(value, key) in validationResult.validated_data" :key="key">
                        <div class="d-flex align-items-center gap-3">
                          <div class="status-indicator bg-primary"></div>
                          <div>
                            <div class="fw-medium text-dark text-capitalize">{{ key.replace(/_/g, ' ') }}</div>
                            <small class="text-muted">Extracted data</small>
                          </div>
                        </div>
                        <div class="text-primary fw-bold">{{ value }}</div>
                      </div>
                    </div>

                  </div>

                  <div v-else class="text-center py-5 text-muted">
                    <i class="bi bi-clipboard-data display-1 opacity-25"></i>
                    <p class="mt-3">Upload a cheque and process it to see results here.</p>
                  </div>

                  <div class="alert mt-4" :class="validationResult?.is_valid ? 'alert-success' : 'alert-warning'" v-if="validationResult">
                    <div class="d-flex align-items-center gap-2">
                      <i class="bi"
                        :class="validationResult.is_valid ? 'bi-check-circle-fill text-success' : 'bi-exclamation-triangle-fill text-warning'"></i>
                      <small class="fw-medium">{{ validationResult.message }}</small>
                    </div>
                  </div>

                  <div class="d-grid mt-4" v-if="validationResult && validationResult.is_valid">
                    <button class="btn btn-primary-modern py-3" @click="submitCheque" :disabled="isSubmitting">
                      <span v-if="isSubmitting" class="spinner-border spinner-border-sm me-2"></span>
                      <i class="bi bi-send me-2" v-else></i>
                      {{ isSubmitting ? 'Submitting...' : 'Submit for Approval' }}
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Recent Validations -->
            <div class="modern-card p-4 mt-4">
              <h5 class="fw-bold text-dark mb-4">Recent Cheque Validations</h5>
              <div class="table-responsive">
                <table class="table table-hover">
                  <thead>
                    <tr>
                      <th>Cheque #</th>
                      <th>Amount</th>
                      <th>Date</th>
                      <th>Status</th>
                      <th>Message</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="request in chequeHistory" :key="request.id">
                      <td class="fw-semibold">CHQ{{ request.id }}</td>
                      <td>₹{{ request.amount }}</td>
                      <td>{{ formatDate(request.created_at) }}</td>

                      <td>
                        <span class="status-badge" :class="getStatusClass(request.status)">
                          {{ request.status }}
                        </span>
                      </td>

                      <!-- Dynamic Message Badge -->
                      <td>
                        <div v-if="request.status === 'PENDING'">
                          <span class="text-muted small">
                            <i class="bi bi-hourglass-split me-1"></i>Cheque is under review
                          </span>
                        </div>

                        <div v-else>
                          <span
                            v-if="request.employee_message"
                            class="message-badge"
                            :class="getMessageClass(request.status)"
                          >
                            {{ request.employee_message }}
                          </span>

                          <span v-else class="text-muted small">-</span>
                        </div>
                      </td>

                    </tr>

                    <tr v-if="chequeHistory.length === 0">
                      <td colspan="5" class="text-center text-muted py-4">
                        No recent validations found
                      </td>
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

export default {
  name: 'ChequeValidation',
  components: {
    HeaderComponent,
    SidebarComponent
  },
  data() {
    return {
      accountNumber: '',
      amount: '',
      userName: '',
      selectedFile: null,
      fileBase64: null,
      validationResult: null,
      isLoading: false,
      isSubmitting: false,
      error: null,
      chequeHistory: []
    }
  },

  computed: {
    isFormValid() {
      return this.accountNumber && this.amount && this.selectedFile;
    }
  },

  methods: {
    triggerFileInput() {
      this.$refs.fileInput.click();
    },

    handleFileUpload(event) {
      const file = event.target.files[0];
      if (file) {
        this.selectedFile = file;
        this.error = null;

        const reader = new FileReader();
        reader.onload = (e) => {
          this.fileBase64 = e.target.result.split(",")[1];
        };
        reader.readAsDataURL(file);
      }
    },

    async validateCheque() {
      if (!this.isFormValid) return;

      this.isLoading = true;
      this.error = null;
      this.validationResult = null;

      try {
        const token = localStorage.getItem("access_token");

        const response = await fetch("http://localhost:8000/cheque/validate", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`,
          },
          body: JSON.stringify({
            cheque_image_base64: this.fileBase64,
            account_number: this.accountNumber,
            amount: parseFloat(this.amount),
          }),
        });

        if (!response.ok) throw new Error("Validation failed");

        this.validationResult = await response.json();
      } catch (err) {
        this.error = err.message || "An error occurred during validation";
      } finally {
        this.isLoading = false;
      }
    },

    async submitCheque() {
      if (!this.validationResult || !this.validationResult.is_valid) return;

      this.isSubmitting = true;

      try {
        const token = localStorage.getItem("access_token");

        const response = await fetch("http://localhost:8000/cheque/submit", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`,
          },
          body: JSON.stringify({
            cheque_image_base64: this.fileBase64,
            account_number: this.accountNumber,
            amount: parseFloat(this.amount),
          }),
        });

        if (!response.ok) throw new Error("Submission failed");

        const data = await response.json();
        alert(data.message);

        this.validationResult = null;
        this.accountNumber = "";
        this.amount = "";
        this.selectedFile = null;
        this.fileBase64 = null;

        this.fetchHistory();
      } catch (err) {
        this.error = err.message || "Submission error";
      } finally {
        this.isSubmitting = false;
      }
    },

    async fetchHistory() {
      try {
        const token = localStorage.getItem("access_token");

        const response = await fetch("http://localhost:8000/cheque/history", {
          headers: {
            "Authorization": `Bearer ${token}`,
          },
        });

        if (response.ok) {
          this.chequeHistory = await response.json();
        }
      } catch (err) {
        console.error("Failed to fetch history:", err);
      }
    },

    formatDate(dateString) {
      if (!dateString) return "";
      return new Date(dateString).toLocaleDateString();
    },

    getStatusClass(status) {
      switch (status) {
        case "APPROVED":
          return "status-approved";
        case "REJECTED":
          return "status-rejected";
        case "PENDING":
          return "status-pending";
        default:
          return "";
      }
    },

    
    getMessageClass(status) {
      switch (status) {
        case "APPROVED":
          return "message-approved";
        case "REJECTED":
          return "message-rejected";
        case "PENDING":
          return "message-pending";
        default:
          return "";
      }
    },
  },

  mounted() {
    this.fetchHistory();
    this.userName = localStorage.getItem('user_name') || 'Customer';
  },
};
</script>

<style scoped>
.upload-area {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-color: #cbd5e1 !important;
  transition: 0.3s ease;
  cursor: pointer;
}

.upload-area:hover {
  border-color: var(--secondary-blue) !important;
  background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
}

.border-2 { border-width: 2px !important; }
.border-dashed { border-style: dashed !important; }

.section-icon {
  width: 48px;
  height: 48px;
}

.status-indicator {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.table th {
  border-top: none;
  font-weight: 600;
  color: var(--dark-gray);
  font-size: 0.875rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.table td {
  vertical-align: middle;
  padding: 1rem 0.75rem;
}

/* Base message badge */
.message-badge {
  padding: 6px 10px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.875rem;
  display: inline-block;
}

/* APPROVED */
.message-approved {
  background-color: #d1fae5;
  color: #065f46;
}

/* REJECTED */
.message-rejected {
  background-color: #fee2e2;
  color: #991b1b;
}

/* PENDING */
.message-pending {
  background-color: #fef9c3;
  color: #92400e;
}
</style>
