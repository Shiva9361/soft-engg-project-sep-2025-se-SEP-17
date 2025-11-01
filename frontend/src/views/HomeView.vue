<template>
  <div class="landing-page">

    <!--  NAVBAR -->
   <nav class="navbar navbar-expand-lg bg-white shadow-sm fixed-top">
  <div class="container">
    <a class="navbar-brand fw-bold">
      <i class="bi bi-bank2 me-2"></i> SmartBank AI
    </a>

    <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navMenu">
      <span class="navbar-toggler-icon"></span>
    </button>

    <div class="collapse navbar-collapse" id="navMenu">
      <ul class="navbar-nav ms-auto">
        <li class="nav-item"><a class="nav-link">Home</a></li>
        <li class="nav-item"><a class="nav-link">About</a></li>
         <li class="nav-item"><a class="nav-link">Help</a></li>
        <li class="nav-item"><a class="nav-link">Contact</a></li>
      </ul>
    </div>
  </div>
</nav>


    <!-- HERO SECTION -->
    <section class="hero-section">

      <!-- background layers -->
      <div class="hero-gradient"></div>
      <div class="hero-bg"></div>

      <div class="container position-relative text-center hero-text">
        <h1 class="welcome-title">Welcome to SmartBank</h1>
        <p class="welcome-sub">Your intelligent banking companion</p>
      </div>

      <!-- Reduced Medium Box -->
      <div class="combined-wrapper">
        <div class="combined-box shadow-lg">

          <!-- LEFT LOGIN -->
          <div class="left-login p-4">
            <h3 class="fw-bold mb-2" style="margin-left: 40%;">Sign In</h3>
            <p class="small text-muted" style="margin-left: 36%;">Access your dashboard</p>

            <form @submit.prevent="onLogin">
              <div class="mb-2">
                <label class="form-label small fw-semibold">User ID</label>
                <input v-model="form.userId" type="text" class="form-control form-control-lg" placeholder="Enter User ID" required>
              </div>

              <div class="mb-2">
                <label class="form-label small fw-semibold">User Type</label>
                <select v-model="form.userType" class="form-select form-select-lg" required>
                  <option value="">Select type</option>
                  <option value="customer">Customer</option>
                  <option value="employee">Employee</option>
                  <option value="admin">Admin</option>
                </select>
              </div>

              <div class="mb-3">
                <label class="form-label small fw-semibold">Password</label>
                <input v-model="form.password" type="password" class="form-control form-control-lg" placeholder="Enter password" required>
              </div>

              <button class="btn btn-primary btn-lg w-100">Login</button>
              <div class="text-center mt-2">
                <a href="#" class="small">Forgot Password?</a>
              </div>
            </form>
          </div>

          <!-- RIGHT IMAGE -->
          <div class="right-image">
            <img src="@/assets/img.jpg" class="img-fluid hero-side-img" alt="">
          </div>

        </div>
      </div>
    </section>

    <!--  FOOTER -->
    <footer class="footer-dark py-4 text-center">
      <small>© 2025 SmartBank AI. All rights reserved.</small>
    </footer>

  </div>
</template>

<script>
export default {
  name: "LandingPage",
  data() {
    return {
      form: {
        userId: "",
        userType: "",
        password: ""
      }
    };
  },
  methods: {
    onLogin() {
      if (this.form.userId && this.form.userType && this.form.password) {
           if (this.form.userType === "customer") {
            localStorage.setItem("customerID", this.form.userId);
            localStorage.setItem("customerPassword", this.form.password);
            this.$router.push('/Customerdashboard');
        } else if (this.form.userType === "employee") {
          localStorage.setItem("employeeID", this.form.userId);
          localStorage.setItem("employeePassword", this.form.password);
          this.$router.push({ name: "EmployeeDashboard" });
        } else if (this.form.userType === "admin") {
          localStorage.setItem("adminID", this.form.userId);
          localStorage.setItem("adminPassword", this.form.password);
        
          this.$router.push({ name: "AdminDashboard" });
        }
      }

      
    }
  }
};
</script>

<style scoped>

.navbar {
  padding: 6px 0 !important;
  height: 60px !important;
}
.nav-link{
  color: #000;
  font-weight: 500;
}



.hero-section {
  position: relative;
  padding-top: 95px;
  padding-bottom: 80px;
  min-height: 430px;
}

.hero-gradient {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, #0f4bd8 0%, #052b80 60%);
  z-index: 0;
}

.hero-bg {
  position: absolute;
  inset: 0;
  background-image: url('@/assets/landing-page.jpg');
  background-size: cover;
  background-position: center;
  opacity: 0.17;
  z-index: 1;
}


.hero-text {
  z-index: 3;
}

.welcome-title {
  color: white;
  font-size: 40px;
  font-weight: 800;
}

.welcome-sub {
  color: white;
  opacity: 0.9;
  margin-top: -5px;
}


.combined-wrapper {
  margin-top: 30px;
  display: flex;
  justify-content: center;
  position: relative;
  z-index: 5;
}

.combined-wrapper::before {
  content: "";
  position: absolute;
  inset: 0;
  background: transparent;
}

.combined-box {
  display: flex;
  background: white;
  max-width: 1145px;
  width: 100%;
  border-radius: 16px;
  overflow: hidden;
  position: relative;   
  z-index: 10;          
}

/*Reduce height */
.right-image img,
.combined-box {
  height: 470px; /* Adjust if needed */
}

.left-login {
  width: 50%; /* Slightly larger form area */
  background: white;
  margin-left: 8px;
 
}

.right-image {
  width: 50%;
}

.hero-side-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Footer */
.footer-dark {
  background: white !important;
  color: black !important;
}
</style>
