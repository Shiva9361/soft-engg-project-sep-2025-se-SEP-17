<template>
  <div class="customer-dashboard">
    <Headerbar />
    <div class="d-flex">
      <Sidebar />

      <main class="main flex-grow-1">
        <!-- Hero -->
        <section class="hero d-flex justify-content-between align-items-center p-4 mb-4 shadow-sm">
          <div>
            <h4 class="fw-bold text-white mb-1">Transfer Money</h4>
            <p class="text-light mb-0 small">
              Securely send funds between your SmartBank and other accounts.
            </p>
          </div>
          <i class="bi bi-send-check text-white fs-2"></i>
        </section>

        <!-- Transfer Type -->
        <section class="transfer-type mb-4">
          <div class="btn-group">
            <button v-for="(type, i) in transferTypes" :key="i"
              class="btn btn-outline-primary"
              :class="{ active: activeType === type }"
              @click="activeType = type">
              {{ type }}
            </button>
          </div>
        </section>

        <!-- Transfer Form -->
        <div class="row g-4">
          <div class="col-lg-8">
            <div class="card border-0 shadow-sm p-4">
              <h6 class="fw-semibold mb-3">Transfer Details</h6>
              <form @submit.prevent="submitTransfer">
                <div class="mb-3">
                  <label class="form-label small fw-semibold">From Account</label>
                  <select v-model="form.from" class="form-select" required>
                    <option disabled value="">Select Account</option>
                    <option v-for="acc in accounts" :key="acc.id" :value="acc">
                      {{ acc.name }} — ₹{{ acc.balance.toLocaleString() }}
                    </option>
                  </select>
                </div>

                <div class="mb-3">
                  <label class="form-label small fw-semibold">To Account</label>
                  <input v-model="form.to" type="text" class="form-control" placeholder="Enter beneficiary account number" required />
                </div>

                <div class="mb-3">
                  <label class="form-label small fw-semibold">Amount</label>
                  <div class="input-group">
                    <span class="input-group-text">₹</span>
                    <input v-model.number="form.amount" type="number" class="form-control fs-5 fw-semibold" placeholder="0.00" required />
                  </div>
                </div>

                <div class="mb-3">
                  <label class="form-label small fw-semibold">Remarks (optional)</label>
                  <input v-model="form.remarks" type="text" class="form-control" placeholder="Purpose of transfer" />
                </div>

                <div class="text-end">
                  <button type="submit" class="btn btn-primary px-4">
                    <i class="bi bi-arrow-right-circle me-1"></i> Transfer Now
                  </button>
                </div>
              </form>
            </div>
          </div>

          <!-- AI Insights -->
          <div class="col-lg-4">
            <div class="card border-0 shadow-sm p-4">
              <h6 class="fw-semibold text-primary mb-3">Smart Insights</h6>
              <ul class="list-unstyled small text-muted">
                <li v-for="(tip, i) in insights" :key="i" class="mb-2">
                  <i :class="tip.icon" class="me-2"></i>{{ tip.text }}
                </li>
              </ul>
              <hr />
              <div class="text-center small text-muted">
                <i class="bi bi-shield-check text-success me-1"></i> All transfers are encrypted and secured.
              </div>
            </div>
          </div>
        </div>

        <!-- Confirmation Modal -->
        <div v-if="confirmation" class="alert alert-success mt-4">
          <i class="bi bi-check-circle me-2"></i>
          ₹{{ form.amount.toLocaleString() }} successfully transferred to {{ form.to }}.
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import Headerbar from '@/components/Headerbar.vue'
import Sidebar from '@/components/Sidebar.vue'
import { ref } from 'vue'

const transferTypes = ['Own Account', 'SmartBank Account', 'Other Bank', 'International']
const activeType = ref('Own Account')

const accounts = [
  { id: 1, name: 'Savings Account - 1234', balance: 24500 },
  { id: 2, name: 'Salary Account - 5678', balance: 102300 },
]

const form = ref({ from: '', to: '', amount: null, remarks: '' })
const confirmation = ref(false)

function submitTransfer() {
  confirmation.value = true
  setTimeout(() => (confirmation.value = false), 4000)
  form.value = { from: '', to: '', amount: null, remarks: '' }
}

const insights = [
  { icon: 'bi bi-clock text-warning', text: 'Instant transfers available 24×7 via IMPS.' },
  { icon: 'bi bi-cash-coin text-success', text: 'You saved ₹15 on transaction fees this month.' },
  { icon: 'bi bi-calendar-check text-primary', text: 'Next scheduled transfer: ₹2,000 (AutoPay - Netflix).' },
]
</script>

<style scoped>
@import "https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css";
@import "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css";

.customer-dashboard {
  background-color: #f3f6fb;
  min-height: 100vh;
}

.main {
  margin-top: 70px;
  margin-left: 230px;
  padding: 2rem 2.5rem;
  min-height: calc(100vh - 70px);
  overflow-y: auto;
}

.hero {
  background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
  border-radius: 12px;
  color: #fff;
}

.btn-group .btn.active {
  background-color: #2563eb;
  color: #fff;
}

.input-group-text {
  background-color: #f1f5f9;
}

.main::-webkit-scrollbar {
  width: 8px;
}
.main::-webkit-scrollbar-thumb {
  background-color: #cbd5e1;
  border-radius: 10px;
}
</style>
