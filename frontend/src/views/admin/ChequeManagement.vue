<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent user-name="Employee" user-role="Employee" />

        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Cheque Management" user-type="admin" />

          <main class="col-lg-9">
            <!-- Welcome Section -->
            <div class="welcome-section modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">Cheque Management</h2>
                  <p class="text-muted mb-0">Review and process pending cheque validations</p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="quick-balance bg-gradient-primary text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Pending Requests</small>
                    <h4 class="fw-bold mb-0">{{ pendingRequests.length }}</h4>
                  </div>
                </div>
              </div>
            </div>

            <!-- Pending Requests List -->
            <div class="modern-card p-4">
              <h5 class="fw-bold text-dark mb-3">Pending Requests</h5>
              
              <div class="table-responsive">
                <table class="table table-hover">
                  <thead>
                    <tr>
                      <th>Request ID</th>
                      <th>User ID</th>
                      <th>Amount</th>
                      <th>Account #</th>
                      <th>Date</th>
                      <th>AI Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="request in pendingRequests" :key="request.id">
                      <td class="fw-semibold">CHQ{{ request.id }}</td>
                      <td>{{ request.user_id }}</td>
                      <td>₹{{ request.amount }}</td>
                      <td>{{ request.account_number }}</td>
                      <td>{{ formatDate(request.created_at) }}</td>
                      <td>
                        <span class="badge" :class="getAIStatusClass(request)">
                          {{ getAIStatusText(request) }}
                        </span>
                      </td>
                      <td>
                        <button class="btn btn-sm btn-outline-primary me-2" @click="openReviewModal(request)">
                          <i class="bi bi-eye me-1"></i>Review
                        </button>
                      </td>
                    </tr>
                    <tr v-if="pendingRequests.length === 0">
                        <td colspan="7" class="text-center text-muted py-4">No pending requests found</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

          </main>
        </div>
      </div>
    </div>

    <!-- Review Modal -->
    <div v-if="showModal" class="modal-backdrop">
      <div class="modal-card p-4">
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h5 class="fw-bold m-0">Review Cheque Request #{{ selectedRequest.id }}</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
        </div>
        
        <div class="row g-3">
            <div class="col-md-12 text-center mb-3">
                <img :src="`data:image/jpeg;base64,${selectedRequest.cheque_image_base64}`" class="img-fluid rounded border" style="max-height: 200px;" alt="Cheque Image">
            </div>
            
            <div class="col-md-6">
                <label class="small text-muted">Claimed Amount</label>
                <div class="fw-bold">₹{{ selectedRequest.amount }}</div>
            </div>
            <div class="col-md-6">
                <label class="small text-muted">Claimed Account</label>
                <div class="fw-bold">{{ selectedRequest.account_number }}</div>
            </div>
            
            <div class="col-12">
                <div class="p-3 bg-light rounded border">
                    <h6 class="fw-bold mb-2 small text-uppercase text-muted">AI Validation Result</h6>
                    <div v-if="selectedRequest.automated_validation_result">
                        <div class="d-flex justify-content-between mb-1">
                            <span>Extracted Date:</span>
                            <span class="fw-medium">{{ selectedRequest.automated_validation_result.extracted_date || 'N/A' }}</span>
                        </div>
                        <div class="d-flex justify-content-between mb-1">
                            <span>Extracted Amount:</span>
                            <span class="fw-medium">₹{{ selectedRequest.automated_validation_result.extracted_amount || 'N/A' }}</span>
                        </div>
                        <div class="d-flex justify-content-between">
                            <span>Extracted Account:</span>
                            <span class="fw-medium">{{ selectedRequest.automated_validation_result.extracted_account_number || 'N/A' }}</span>
                        </div>
                    </div>
                    <div v-else class="text-danger small">
                        AI Validation Failed or Incomplete
                    </div>
                </div>
            </div>
        </div>

        <div class="d-flex justify-content-end gap-2 mt-4">
          <button class="btn btn-danger" @click="processRequest('reject')" :disabled="isProcessing">
            <i class="bi bi-x-circle me-1"></i>Reject
          </button>
          <button class="btn btn-success" @click="processRequest('approve')" :disabled="isProcessing">
            <i class="bi bi-check-circle me-1"></i>Approve
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import HeaderComponent from '@/components/HeaderComponent.vue'
import SidebarComponent from '@/components/SidebarComponent.vue'

const BASE_URL = 'http://localhost:8000/cheque'

export default {
  name: 'ChequeManagement',
  components: { HeaderComponent, SidebarComponent },
  data() {
    return {
      pendingRequests: [],
      showModal: false,
      selectedRequest: null,
      isProcessing: false
    }
  },
  mounted() {
    this.fetchPendingRequests()
  },
  methods: {
    async fetchPendingRequests() {
      try {
        const token = localStorage.getItem('access_token')
        const res = await fetch(`${BASE_URL}/requests`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        this.pendingRequests = await res.json()
      } catch (err) {
        console.error('Error fetching requests:', err)
      }
    },

    openReviewModal(request) {
      this.selectedRequest = request
      this.showModal = true
    },

    closeModal() {
      this.showModal = false
      this.selectedRequest = null
    },

    async processRequest(action) {
        if (!this.selectedRequest) return;
        
        this.isProcessing = true;
        try {
            const token = localStorage.getItem('access_token')
            const res = await fetch(`${BASE_URL}/requests/${this.selectedRequest.id}/${action}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    ...(token ? { Authorization: `Bearer ${token}` } : {})
                }
            })
            
            if (!res.ok) throw new Error(`HTTP ${res.status}`)
            
            alert(`Request ${action}ed successfully`);
            this.closeModal();
            this.fetchPendingRequests();
        } catch (err) {
            console.error(`Error ${action}ing request:`, err)
            alert(`Failed to ${action} request`)
        } finally {
            this.isProcessing = false;
        }
    },
    
    formatDate(dateString) {
        if (!dateString) return '';
        return new Date(dateString).toLocaleDateString();
    },
    
    getAIStatusClass(request) {
        if (!request.automated_validation_result) return 'bg-warning text-dark';
        // Assuming if result exists, it was valid enough to be stored, or we check specific fields
        // But logic in service says result is stored if valid.
        return 'bg-success text-white';
    },
    
    getAIStatusText(request) {
        return request.automated_validation_result ? 'Verified' : 'Manual Review Needed';
    }
  }
}
</script>

<style scoped>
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

/* Modal Styles */
.modal-backdrop {
  position: fixed;
  top:0; left:0; right:0; bottom:0;
  background: rgba(0,0,0,0.5);
  display: flex;
  justify-content:center;
  align-items:center;
  z-index: 1050;
}
.modal-card {
  background:#fff;
  border-radius:10px;
  width: 500px;
  max-width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}
</style>
