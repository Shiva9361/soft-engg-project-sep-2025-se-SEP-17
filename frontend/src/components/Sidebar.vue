<template>
  <aside class="sidebar-menu">
    <div class="sidebar-logo text-center mb-4">
      <i class="bi bi-bank2 fs-3 text-primary"></i>
    </div>

    <nav class="nav flex-column">
      <router-link
        to="/Customerdashboard"
        class="nav-item"
        active-class="active"
      >
        <i class="bi bi-speedometer2 me-2"></i>
        Dashboard
      </router-link>

      <router-link
        to="/cheque"
        class="nav-item"
        active-class="active"
      >
        <i class="bi bi-journal-check me-2"></i>
        Cheque Validation
      </router-link>

      <router-link
        to="/loanassistance"
        class="nav-item"
        active-class="active"
      >
        <i class="bi bi-cash-coin me-2"></i>
        Loan Assistance
      </router-link>

      <router-link
        to="/personalizetips"
        class="nav-item"
        active-class="active"
      >
        <i class="bi bi-lightbulb me-2"></i>
        Financial Tips
      </router-link>

      <router-link
        to="/branchmap"
        class="nav-item"
        active-class="active"
      >
        <i class="bi bi-geo-alt me-2"></i>
        Branch Map
      </router-link>

      <router-link
        to="/chatbot"
        class="nav-item"
        active-class="active"
      >
        <i class="bi bi-robot me-2"></i>
        Chatbot
      </router-link>

      <router-link
        to="/help"
        class="nav-item"
        active-class="active"
      >
        <i class="bi bi-telephone me-2"></i>
        Help & Contact
      </router-link>
    </nav>
  </aside>
</template>

<style scoped>
.sidebar-menu {
  width: 230px;
  background: #fff;
  border-right: 1px solid #e5e7eb;
  position: fixed;
  top: 70px;
  left: 0;
  bottom: 0;
  overflow-y: auto;
  padding: 1.5rem 1rem;
}


.nav-item {
  display: flex;
  align-items: center;
  font-weight: 500;
  padding: 0.6rem 1rem;
  border-radius: 8px;
  margin-bottom: 6px;
  color: #111827;
  text-decoration: none;
  transition: all 0.2s ease;
}

/* Hover & Active states */
.nav-item:hover {
  background-color: #e8f0fe;
  color: #1a73e8;
}

.router-link-active,
.active {
  background-color: #e8f0fe;
  color: #1a73e8;
}
</style>
