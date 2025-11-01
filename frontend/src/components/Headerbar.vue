<template>
  <header class="header-bar d-flex justify-content-between align-items-center">
    <div class="brand d-flex align-items-center">
      <i class="bi bi-bank2 me-2 fs-4 text-primary"></i>
      <span class="fw-bold fs-5">Smart Bank</span>
    </div>

    <div class="profile d-flex align-items-center gap-2">
      <i class="bi bi-person-circle text-primary fs-5"></i>
      <span>John Doe</span>
      <span class="text-muted">•</span>
      <a href="#" class="logout text-danger text-decoration-none fw-semibold">
        Logout
      </a>
    </div>
  </header>
</template>

<script setup></script>

<style scoped>
@import "https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css";
@import "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css";

.header-bar {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  background: #ffffff;
  border-bottom: 1px solid #e5e7eb;
  padding: 1rem 2rem;
  z-index: 1050; /* ensures it stays on top */
  height: 70px;
}
</style>
