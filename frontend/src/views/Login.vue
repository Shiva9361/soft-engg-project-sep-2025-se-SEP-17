<template>
  <div class="login-container min-vh-100 d-flex flex-column justify-content-center">
    <!-- Header -->
    <div
      class="glass-effect rounded-3 p-4 mb-5 d-flex justify-content-between align-items-center w-100 shadow-sm"
    >
      <div class="d-flex align-items-center ms-5">
        <div class="bank-logo me-3">
          <i class="bi bi-bank2 text-primary fs-2"></i>
        </div>
        <div>
          <h1 class="h3 mb-0 fw-bold text-gradient">SmartBank</h1>
          <small class="text-muted">Next Generation Banking</small>
        </div>
      </div>
      <nav class="d-none d-md-flex gap-4 me-5">
        <a href="#" class="text-decoration-none text-dark fw-medium hover-text-primary">Home</a>
        <a href="#" class="text-decoration-none text-dark fw-medium hover-text-primary">About</a>
        <a href="#" class="text-decoration-none text-dark fw-medium hover-text-primary">Help</a>
        <a href="#" class="text-decoration-none text-dark fw-medium hover-text-primary">Contact</a>
      </nav>
    </div>
    <!-- Main Content -->
    <div class="container-fluid flex-grow-1 d-flex align-items-center justify-content-center">
      <div class="row justify-content-center w-100">
        <div class="col-xl-8">
          <!-- Login Card -->
          <div class="modern-card overflow-hidden">
            <div class="row g-0">
              <!-- Login Form -->
              <div class="col-lg-6 p-5 d-flex flex-column justify-content-center">
                <div class="text-center mb-4">
                  <h2 class="fw-bold text-dark mb-2">Welcome Back</h2>
                  <p class="text-muted">Sign in to your SmartBank portal</p>
                </div>
                <form @submit.prevent="handleLogin">
                  <!-- Email (User ID) -->
                  <div class="mb-4">
                    <label class="form-label fw-semibold text-dark">Email</label>
                    <div class="input-group">
                      <span class="input-group-text bg-light border-end-0">
                        <i class="bi bi-person text-muted"></i>
                      </span>
                      <input
                        type="email"
                        class="form-control border-start-0 ps-0"
                        placeholder="Enter your email"
                        v-model="email"
                      />
                    </div>
                  </div>
                  <!-- Password -->
                  <div class="mb-4">
                    <label class="form-label fw-semibold text-dark">Password</label>
                    <div class="input-group">
                      <span class="input-group-text bg-light border-end-0">
                        <i class="bi bi-lock text-muted"></i>
                      </span>
                      <input
                        type="password"
                        class="form-control border-start-0 ps-0"
                        placeholder="Enter your password"
                        v-model="password"
                      />
                      <span class="input-group-text bg-light border-start-0 cursor-pointer"
                            @click="togglePasswordVisibility">
                        <i :class="showPassword ? 'bi bi-eye-slash' : 'bi bi-eye'" class="text-muted"></i>
                      </span>
                    </div>
                  </div>
                  <!-- Remember / Forgot -->
                  <div class="d-flex justify-content-between align-items-center mb-4">
                    <div class="form-check">
                      <input class="form-check-input" type="checkbox" id="rememberMe" v-model="rememberMe" />
                      <label class="form-check-label small text-muted" for="rememberMe">
                        Remember me
                      </label>
                    </div>
                    <a href="#" class="text-decoration-none text-primary fw-medium small">
                      Forgot password?
                    </a>
                  </div>
                  <!-- Error message -->
                  <p v-if="errorMsg" class="text-danger mb-3">{{ errorMsg }}</p>
                  <!-- Submit button -->
                  <button
                    class="btn btn-primary-modern w-100 py-3 fw-semibold"
                    :disabled="loading"
                    style="color: white;"
                  >
                    {{ loading ? "Signing in…" : "Sign In to Portal" }}
                    <i class="bi bi-arrow-right ms-2"></i>
                  </button>
                </form>
              </div>
              <!-- Illustration Side -->
              <div class="col-lg-6 bg-gradient-primary text-white p-5 d-flex flex-column justify-content-center">
                <div class="text-center">
                  <div class="illustration-container mb-4">
                    <i class="bi bi-shield-lock display-1 opacity-75"></i>
                  </div>
                  <h3 class="fw-bold mb-3">Secure Banking Portal</h3>
                  <p class="opacity-75 mb-4">
                    Access your accounts, manage loans, and get AI‑powered
                    financial insights in one secure platform.
                  </p>
                  <div class="security-features">
                    <div class="d-flex align-items-center justify-content-center gap-3 mb-2">
                      <i class="bi bi-check-circle-fill text-success"></i>
                      <span class="small">256‑bit SSL Encryption</span>
                    </div>
                    <div class="d-flex align-items-center justify-content-center gap-3 mb-2">
                      <i class="bi bi-check-circle-fill text-success"></i>
                      <span class="small">Multi‑factor Authentication</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <!-- Footer -->
          <div class="text-center mt-4">
            <p class="text-muted small">
              © 2024 SmartBank. All rights reserved.
              <a href="#" class="text-decoration-none text-muted">Privacy Policy</a>
              •
              <a href="#" class="text-decoration-none text-muted">Terms of Service</a>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
<script>

const API_BASE = "http://localhost:8000"; 
export default {
  name: "Login",
  data() {
    return {
      email: "",            
      password: "",         
      showPassword: false, 
      rememberMe: false,
      loading: false,
      errorMsg: ""
    };
  },
  methods: {
    togglePasswordVisibility() {
      this.showPassword = !this.showPassword;
    },
    async handleLogin() {
      if (!this.email || !this.password) {
        this.errorMsg = "Please fill in both Email and Password.";
        return;
      }
      this.loading = true;
      this.errorMsg = "";
      try {
        const resp = await fetch(`${API_BASE}/auth/login`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            email: this.email,
            password: this.password
          })
        });
        if (!resp.ok) {
          this.errorMsg =
            resp.status === 401
              ? "Invalid credentials – please try again."
              : `Login failed (status ${resp.status}).`;
          return;
        }
        const data = await resp.json(); 
        localStorage.setItem("access_token", data.access_token);
        localStorage.setItem("refresh_token", data.refresh_token);
        localStorage.setItem("token_type", data.token_type);
        localStorage.setItem("user_name", data.user_name);
        if (data.user_role) localStorage.setItem("user_role", data.user_role);
        const role = data.user_role?.toLowerCase() || "";
        switch (role) {
          case "customer":
            this.$router.push("/customer/dashboard");
            break;
          case "employee":
            this.$router.push("/employee/dashboard");
            break;
          case "admin":
            this.$router.push("/admin/dashboard");
            break;
          default:
            // Fallback – go to a generic home page
            this.$router.push("/");
        }
      } catch (e) {
        console.error("Login error:", e);
        this.errorMsg = "Network error – please try again later.";
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>
<style scoped>
.login-container {
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  position: relative;
  overflow: hidden;
  min-height: 100vh;
}
.login-container::before {
  content: "";
  position: absolute;
  top: -50%;
  right: -50%;
  width: 100%;
  height: 100%;
  background: radial-gradient(circle, rgba(10, 107, 90, 0.05) 0%, transparent 70%);
}
.bank-logo {
  width: 50px;
  height: 50px;
  background: var(--gradient-primary);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white !important;
}
.hover-text-primary:hover {
  color: var(--secondary-blue) !important;
}
.cursor-pointer {
  cursor: pointer;
}
.bg-gradient-primary {
  background: var(--gradient-primary) !important;
}
.illustration-container {
  animation: float 3s ease-in-out infinite;
}
@keyframes float {
  0%,
  100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-10px);
  }
}
</style>
