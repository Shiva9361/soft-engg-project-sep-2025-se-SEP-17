<template>
  <header class="glass-effect rounded-3 p-3 mb-4">
    <div class="d-flex justify-content-between align-items-center">
      <div class="d-flex align-items-center gap-3">
        <div class="bank-logo-small">
          <i class="bi bi-bank2 text-white"></i>
        </div>
        <div>
          <h1 class="h4 mb-0 fw-bold text-gradient">SmartBank Portal</h1>
          <small class="text-muted">{{ userRole }} Dashboard</small>
        </div>
      </div>
      
      <div class="d-flex align-items-center gap-4">
        
        <!-- User Info -->
        <div class="d-flex align-items-center gap-2">
          <div class="user-avatar bg-primary text-white rounded-circle d-flex align-items-center justify-content-center">
            <i class="bi bi-person-fill"></i>
          </div>
          <div class="d-none d-sm-block">
            <div class="fw-semibold text-dark">{{ userName }}</div>
            <small class="text-muted">{{ userRole }}</small>
          </div>
        </div>
        
        <!-- Logout -->
        <button class="btn btn-outline-danger btn-sm" @click="handleLogout">
          <i class="bi bi-box-arrow-right me-1"></i>
          Logout
        </button>
      </div>
    </div>
  </header>
</template>

<script>
export default {
  name: 'HeaderComponent',
  props: {
    userName: {
      type: String,
      required: true
    },
    userRole: {
      type: String,
      required: true
    }
  },
  methods: {
    handleLogout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      localStorage.removeItem("token_type");
      localStorage.removeItem("user_name");
      localStorage.removeItem("user_role");
      this.$router.push('/')
    }
  }
}
</script>

<style scoped>
.bank-logo-small {
  width: 40px;
  height: 40px;
  background: var(--gradient-primary);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-avatar {
  width: 38px;
  height: 38px;
  font-size: 0.9rem;
}

.glass-effect {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: var(--shadow-sm);
}
</style>
