<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="userName" user-role="employee" />
        
        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Cheque Validation" user-type="employee" />
          
          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">Cheque Validation Dashboard</h2>
                  <p class="text-muted mb-0">Validate cheques, review pending requests, and view history</p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="stats-card bg-gradient-primary text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Pending Tasks</small>
                    <h4 class="fw-bold mb-0">{{ pendingRequests.length }}</h4>
                  </div>
                </div>
              </div>
            </div>

            <!-- SECTION 1: Validate Cheque (Self-Service) -->
            <div class="row g-4 mb-5">
              <div class="col-12">
                <h5 class="fw-bold text-dark mb-3">Validate New Cheque</h5>
              </div>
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
                      <span v-if="isLoading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                      <i class="bi bi-shield-check me-2" v-else></i>
                      {{ isLoading ? 'Processing...' : 'Process with AI Validation' }}
                    </button>
                  </div>
                  <div v-if="error" class="alert alert-danger mt-3">
                    {{ error }}
                  </div>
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
                      <div class="text-dark fw-bold text-end" style="max-width: 200px;">{{ validationResult.message }}</div>
                    </div>

                    <div v-if="validationResult.validated_data">
                        <div class="result-item d-flex justify-content-between align-items-center p-3 border-bottom" v-for="(value, key) in validationResult.validated_data" :key="key">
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
                      <i class="bi" :class="validationResult.is_valid ? 'bi-check-circle-fill text-success' : 'bi-exclamation-triangle-fill text-warning'"></i>
                      <small class="fw-medium">{{ validationResult.message }}</small>
                    </div>
                  </div>

                  <!-- Direct Approve/Reject Actions -->
                  <div class="mt-4" v-if="validationResult">
                    <div class="mb-3">
                      <label class="form-label fw-semibold">Employee Note</label>
                      <textarea class="form-control" v-model="selfActionMessage" rows="2" placeholder="Optional note..."></textarea>
                    </div>
                    <div class="d-flex gap-2">
                      <button class="btn btn-success flex-grow-1 py-3" @click="submitAndApprove" :disabled="isSubmitting">
                        <span v-if="isSubmitting" class="spinner-border spinner-border-sm me-2"></span>
                        <i class="bi bi-check-circle me-2" v-else></i>
                        Approve
                      </button>
                      <button class="btn btn-danger flex-grow-1 py-3" @click="submitAndReject" :disabled="isSubmitting">
                        <span v-if="isSubmitting" class="spinner-border spinner-border-sm me-2"></span>
                        <i class="bi bi-x-circle me-2" v-else></i>
                        Reject
                      </button>
                    </div>
                  </div>

                </div>
              </div>
            </div>

            <!-- SECTION 2: Pending Requests -->
            <div class="modern-card p-4 mb-5">
              <h5 class="fw-bold text-dark mb-3">Pending Requests</h5>
              <div class="table-responsive">
                <table class="table table-hover align-middle">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Customer</th>
                      <th>Amount</th>
                      <th>Account</th>
                      <th>Date</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="request in pendingRequests" :key="request.id">
                      <td class="fw-semibold">#{{ request.id }}</td>
                      <td>User {{ request.user_id }}</td>
                      <td>₹{{ request.amount }}</td>
                      <td>{{ request.account_number }}</td>
                      <td>{{ formatDate(request.created_at) }}</td>
                      <td><span class="badge bg-warning text-dark">Pending</span></td>
                      <td>
                        <button class="btn btn-primary btn-sm" @click="openReviewModal(request, false)">
                          <i class="bi bi-eye me-1"></i> Review
                        </button>
                      </td>
                    </tr>
                    <tr v-if="pendingRequests.length === 0">
                      <td colspan="7" class="text-center py-4 text-muted">No pending requests found.</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            <!-- SECTION 3: Processed Cheques (History) -->
            <div class="modern-card p-4">
              <h5 class="fw-bold text-dark mb-3">Processed Cheques (History)</h5>
              <div class="table-responsive">
                <table class="table table-hover align-middle">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Customer</th>
                      <th>Amount</th>
                      <th>Account</th>
                      <th>Date</th>
                      <th>Status</th>
                      <th>Message</th>
                      <th>Details</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="request in historyRequests" :key="request.id">
                      <td class="fw-semibold">#{{ request.id }}</td>
                      <td>User {{ request.user_id }}</td>
                      <td>₹{{ request.amount }}</td>
                      <td>{{ request.account_number }}</td>
                      <td>{{ formatDate(request.created_at) }}</td>
                      <td>
                        <span class="badge" :class="request.status === 'APPROVED' ? 'bg-success' : 'bg-danger'">
                          {{ request.status }}
                        </span>
                      </td>
                      <td class="text-muted small">{{ request.employee_message || '-' }}</td>
                      <td>
                        <button class="btn btn-outline-secondary btn-sm" @click="openReviewModal(request, true)">
                          <i class="bi bi-info-circle me-1"></i> View
                        </button>
                      </td>
                    </tr>
                    <tr v-if="historyRequests.length === 0">
                      <td colspan="8" class="text-center py-4 text-muted">No history found.</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

          </main>
        </div>
      </div>
    </div>

    <!-- Review/Details Modal -->
    <div class="modal fade show" v-if="showModal" style="display: block; background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content border-0 shadow-lg">
          <div class="modal-header border-bottom-0 pb-0">
            <h5 class="modal-title fw-bold">
                {{ isReadOnly ? 'Cheque Details' : 'Review Cheque' }} #{{ selectedRequest?.id }}
            </h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body p-4">
            <div class="row g-4">
              <div class="col-md-6">
                <h6 class="fw-bold mb-3">Cheque Image</h6>
                <div class="cheque-image-container bg-light rounded-3 p-2 border text-center">
                  <img :src="'data:image/jpeg;base64,' + selectedRequest?.cheque_image_base64" class="img-fluid rounded" alt="Cheque Image" style="max-height: 300px;">
                </div>
              </div>
              <div class="col-md-6">
                <h6 class="fw-bold mb-3">Details</h6>
                <ul class="list-group mb-4">
                  <li class="list-group-item d-flex justify-content-between align-items-center">
                    <span class="text-muted">Amount</span>
                    <span class="fw-bold">₹{{ selectedRequest?.amount }}</span>
                  </li>
                  <li class="list-group-item d-flex justify-content-between align-items-center">
                    <span class="text-muted">Account Number</span>
                    <span class="fw-bold">{{ selectedRequest?.account_number }}</span>
                  </li>
                  <li class="list-group-item d-flex justify-content-between align-items-center">
                    <span class="text-muted">Submitted On</span>
                    <span>{{ formatDate(selectedRequest?.created_at) }}</span>
                  </li>
                  <li class="list-group-item d-flex justify-content-between align-items-center">
                    <span class="text-muted">Status</span>
                    <span class="badge" :class="getStatusClass(selectedRequest?.status)">{{ selectedRequest?.status }}</span>
                  </li>
                </ul>

                <div v-if="selectedRequest?.automated_validation_result" class="alert alert-info mb-4">
                  <h6 class="alert-heading fw-bold"><i class="bi bi-robot me-2"></i>AI Analysis</h6>
                  <p class="mb-0 small">{{ selectedRequest.automated_validation_result.validation_message || selectedRequest.automated_validation_result.message || 'AI Validation Completed' }}</p>
                  <div class="mt-2 small">
                      <div v-if="selectedRequest.automated_validation_result.extracted_amount">
                          <strong>Extracted Amount:</strong> {{ selectedRequest.automated_validation_result.extracted_amount }}
                      </div>
                      <div v-if="selectedRequest.automated_validation_result.extracted_account_number">
                          <strong>Extracted Account:</strong> {{ selectedRequest.automated_validation_result.extracted_account_number }}
                      </div>
                      <div v-if="selectedRequest.automated_validation_result.extracted_date">
                          <strong>Extracted Date:</strong> {{ selectedRequest.automated_validation_result.extracted_date }}
                      </div>
                  </div>
                </div>

                <!-- Actions or Read-Only Message -->
                <div v-if="!isReadOnly">
                    <div class="mb-3">
                    <label class="form-label fw-semibold">Message / Reason</label>
                    <textarea class="form-control" v-model="actionMessage" rows="3" placeholder="Enter reason for rejection or approval note..."></textarea>
                    </div>

                    <div class="d-flex gap-2">
                    <button class="btn btn-success flex-grow-1" @click="approveRequest" :disabled="isProcessing">
                        <span v-if="isProcessing" class="spinner-border spinner-border-sm me-2"></span>
                        Approve
                    </button>
                    <button class="btn btn-danger flex-grow-1" @click="rejectRequest" :disabled="isProcessing">
                        <span v-if="isProcessing" class="spinner-border spinner-border-sm me-2"></span>
                        Reject
                    </button>
                    </div>
                </div>
                <div v-else>
                    <div class="mb-3">
                        <label class="form-label fw-semibold">Employee Message</label>
                        <div class="p-3 bg-light rounded border">
                            {{ selectedRequest?.employee_message || 'No message provided.' }}
                        </div>
                    </div>
                </div>

              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import HeaderComponent from '@/components/HeaderComponent.vue'
import SidebarComponent from '@/components/SidebarComponent.vue'

export default {
  name: 'EmployeeChequeValidation',
  components: {
    HeaderComponent,
    SidebarComponent
  },
  data() {
    return {
      userName: '',
      pendingRequests: [],
      historyRequests: [],
      showModal: false,
      selectedRequest: null,
      actionMessage: '',
      isProcessing: false,
      isReadOnly: false,
      
      // Validate Tab Data
      accountNumber: '',
      amount: '',
      selectedFile: null,
      fileBase64: null,
      validationResult: null,
      isLoading: false,
      isSubmitting: false,
      error: null,
      selfActionMessage: ''
    }
  },
  computed: {
    isFormValid() {
      return this.accountNumber && this.amount && this.selectedFile;
    }
  },
  methods: {
    async fetchPendingRequests() {
      try {
        const token = localStorage.getItem("access_token");
        const response = await fetch('http://localhost:8000/cheque/requests', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          this.pendingRequests = await response.json();
        }
      } catch (err) {
        console.error("Failed to fetch pending requests", err);
      }
    },
    async fetchHistoryRequests() {
      try {
        const token = localStorage.getItem("access_token");
        const response = await fetch('http://localhost:8000/cheque/history/all', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          this.historyRequests = await response.json();
        }
      } catch (err) {
        console.error("Failed to fetch history", err);
      }
    },
    openReviewModal(request, readOnly = false) {
      this.selectedRequest = request;
      this.actionMessage = '';
      this.isReadOnly = readOnly;
      this.showModal = true;
    },
    closeModal() {
      this.showModal = false;
      this.selectedRequest = null;
      this.actionMessage = '';
      this.isReadOnly = false;
    },
    async approveRequest() {
      if (!this.selectedRequest) return;
      this.isProcessing = true;
      try {
        const token = localStorage.getItem("access_token");
        const response = await fetch(`http://localhost:8000/cheque/requests/${this.selectedRequest.id}/approve`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({ message: this.actionMessage })
        });

        if (response.ok) {
          this.closeModal();
          this.fetchPendingRequests();
          // this.fetchHistoryRequests();
        } else {
          alert('Failed to approve request');
        }
      } catch (err) {
        console.error(err);
        alert('Error approving request');
      } finally {
        this.isProcessing = false;
      }
    },
    async rejectRequest() {
      if (!this.selectedRequest) return;
      if (!this.actionMessage) {
        alert('Please provide a reason for rejection.');
        return;
      }
      this.isProcessing = true;
      try {
        const token = localStorage.getItem("access_token");
        const response = await fetch(`http://localhost:8000/cheque/requests/${this.selectedRequest.id}/reject`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({ message: this.actionMessage })
        });

        if (response.ok) {
          this.closeModal();
          this.fetchPendingRequests();
          // this.fetchHistoryRequests();
        } else {
          alert('Failed to reject request');
        }
      } catch (err) {
        console.error(err);
        alert('Error rejecting request');
      } finally {
        this.isProcessing = false;
      }
    },
    formatDate(dateString) {
      if (!dateString) return '';
      return new Date(dateString).toLocaleString();
    },
    getStatusClass(status) {
        switch(status) {
            case 'APPROVED': return 'bg-success';
            case 'REJECTED': return 'bg-danger';
            case 'PENDING': return 'bg-warning text-dark';
            default: return 'bg-secondary';
        }
    },
    
    // Validate Tab Methods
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
          this.fileBase64 = e.target.result.split(',')[1];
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
        const response = await fetch('http://localhost:8000/cheque/validate', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({
            cheque_image_base64: this.fileBase64,
            account_number: this.accountNumber,
            amount: parseFloat(this.amount)
          })
        });
        if (!response.ok) throw new Error('Validation failed');
        this.validationResult = await response.json();
      } catch (err) {
        this.error = err.message || 'An error occurred during validation';
        console.error(err);
      } finally {
        this.isLoading = false;
      }
    },
    async submitAndApprove() {
        await this.submitAndProcess('approve');
    },
    async submitAndReject() {
        await this.submitAndProcess('reject');
    },
    async submitAndProcess(action) {
        if (!this.validationResult || !this.validationResult.is_valid) return;
        this.isSubmitting = true;
        try {
            const token = localStorage.getItem("access_token");
            const submitResponse = await fetch('http://localhost:8000/cheque/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    cheque_image_base64: this.fileBase64,
                    account_number: this.accountNumber,
                    amount: parseFloat(this.amount)
                })
            });
            if (!submitResponse.ok) throw new Error('Submission failed');
            const submitData = await submitResponse.json();
            const requestId = submitData.request_id;

            const actionUrl = `http://localhost:8000/cheque/requests/${requestId}/${action}`;
            const actionResponse = await fetch(actionUrl, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ message: this.selfActionMessage || (action === 'approve' ? 'Self-approved' : 'Self-rejected') })
            });

            if (!actionResponse.ok) throw new Error(`${action} failed`);

            alert(`Cheque successfully ${action}d`);
            
            // Reset form
            this.validationResult = null;
            this.accountNumber = '';
            this.amount = '';
            this.selectedFile = null;
            this.fileBase64 = null;
            this.selfActionMessage = '';
            
            // Refresh lists
            this.fetchPendingRequests();
            // this.fetchHistoryRequests();

        } catch (err) {
            this.error = err.message || `An error occurred during ${action}`;
            console.error(err);
        } finally {
            this.isSubmitting = false;
        }
    }
  },
  mounted() {
    this.fetchPendingRequests();
    this.fetchHistoryRequests();
    this.userName = localStorage.getItem('user_name') || 'Employee';
  }
}
</script>

<style scoped>
.modern-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(0, 0, 0, 0.05);
}
.upload-area {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-color: #cbd5e1 !important;
  transition: all 0.3s ease;
  cursor: pointer;
}
.upload-area:hover {
  border-color: #0d6efd !important;
  background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
}
.border-dashed {
  border-style: dashed !important;
}
.section-icon {
  width: 48px;
  height: 48px;
}
.status-indicator {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}
.result-item {
  transition: all 0.3s ease;
}
.result-item:hover {
  background-color: #f8fafc;
  border-radius: 8px;
}
</style>
