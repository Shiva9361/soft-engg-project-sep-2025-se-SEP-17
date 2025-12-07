<template>
  <aside class="col-lg-3">
    <div class="modern-card p-4 h-100">
      <!-- User Quick Info -->
      <div class="text-center mb-4">
        <div class="user-avatar-large bg-gradient-primary text-white rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
          <i class="bi bi-person-fill fs-5"></i>
        </div>
        <h6 class="fw-bold text-dark mb-1">{{ currentUser }}</h6>
        <small class="text-muted text-uppercase">{{ userType }}</small>
      </div>

      <!-- Navigation -->
      <nav class="d-flex flex-column gap-2">
        <router-link 
          v-for="item in navItems" 
          :key="item.name"
          :to="item.path"
          class="text-decoration-none"
        >
          <div 
            :class="['nav-item p-3 rounded-3 d-flex align-items-center gap-3 transition-all', 
                     { 'nav-item-active': currentPage === item.name }]"
          >
            <div class="nav-icon d-flex align-items-center justify-content-center">
              <i :class="item.icon"></i>
            </div>
            <span class="fw-medium">{{ item.name }}</span>
            <i class="bi bi-chevron-right ms-auto fs-6 text-muted"></i>
          </div>
        </router-link>
      </nav>

      <!-- Quick Stats -->
      <div class="mt-5 pt-4 border-top">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <small class="text-muted">Last login</small>
          <small class="fw-semibold text-dark">Today, 09:42 AM</small>
        </div>
        <div class="d-flex justify-content-between align-items-center">
          <small class="text-muted">Session active</small>
          <div class="status-indicator bg-success rounded-circle"></div>
        </div>
      </div>
    </div>
  </aside>
</template>

<script>
export default {
  name: 'SidebarComponent',
  props: {
    currentPage: {
      type: String,
      required: true
    },
    userType: {
      type: String,
      required: true
    }
  },
  computed: {
    currentUser() {
      // return this.userType === 'customer' ? 'John Doe' : 
      //        this.userType === 'employee' ? 'Jane Smith' : 'Admin';
             return localStorage.getItem('user_name') || 'User';
    },
    navItems() {
      const items = {
        customer: [
          { name: 'Dashboard', path: '/customer/dashboard', icon: 'bi bi-speedometer2' },
          { name: 'Cheque Validation', path: '/customer/cheque-validation', icon: 'bi bi-credit-card' },
          { name: 'Loan Application', path: '/customer/loan-application', icon: 'bi bi-cash-stack' },
          { name: 'Personalized Tips', path: '/customer/personalized-tips', icon: 'bi bi-lightbulb' },
          { name: 'Branch Map', path: '/customer/branch-map', icon: 'bi bi-geo-alt' },
          { name: 'Chatbot', path: '/customer/chatbot', icon: 'bi bi-robot' }
        ],
        employee: [
          { name: 'Dashboard', path: '/employee/dashboard', icon: 'bi bi-speedometer2' },
          { name: 'Cheque Validation', path: '/employee/cheque-validation', icon: 'bi bi-credit-card' },
          { name: 'Loan Disbursement', path: '/employee/loan-disbursement', icon: 'bi bi-cash-coin' },
          { name: 'Cash Flow Forecast', path: '/employee/cash-flow-forecast', icon: 'bi bi-graph-up' }
        ],
        admin: [
          { name: 'Dashboard', path: '/admin/dashboard', icon: 'bi bi-speedometer2' },
          { name: 'Employee Management', path: '/admin/employee-management', icon: 'bi bi-people' },
          { name: 'Reports', path: '/admin/reports', icon: 'bi bi-bar-chart' }
        ]
      }
      return items[this.userType] || []
    }
  }
}
</script>

<style scoped>
.user-avatar-large {
  width: 70px;
  height: 70px;
  font-size: 1.5rem;
}

.nav-item {
  transition: all 0.3s ease;
  color: var(--dark-gray);
  border: 1px solid transparent;
}

.nav-item:hover {
  background: var(--light-teal);
  color: var(--accent-teal);
  border-color: var(--accent-teal);
  transform: translateX(5px);
}

.nav-item-active {
  background: var(--light-teal) !important;
  color: var(--accent-teal) !important;
  border-color: var(--accent-teal) !important;
  font-weight: 600 !important;
}

.nav-icon {
  width: 24px;
  height: 24px;
  color: inherit;
}

.status-indicator {
  width: 8px;
  height: 8px;
}

.transition-all {
  transition: all 0.3s ease;
}
</style>
