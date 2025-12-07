<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="username" user-role="admin" />

        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Employee Management" user-type="admin" />

          <main class="col-lg-9">
            <!-- Welcome Section -->
            <div class="welcome-section modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">Employee Management</h2>
                  <p class="text-muted mb-0">Add, remove, or update employee details</p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="quick-balance bg-gradient-primary text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Available Balance</small>
                    <h4 class="fw-bold mb-0">₹1,25,000</h4>
                  </div>
                </div>
              </div>
            </div>

            <!-- Add New Employee Section -->
            <div class="modern-card p-4 mb-4">
              <h5 class="fw-bold text-dark mb-3">Add New Employee</h5>

              <div class="d-flex flex-wrap align-items-center gap-3">
                <div class="flex-grow-1">
                  <input 
                    type="text" 
                    v-model="newEmployee.username" 
                    class="form-control custom-input" 
                    placeholder="Jane Smith"
                  >
                </div>

                <div class="flex-grow-1">
                  <input 
                    type="email" 
                    v-model="newEmployee.email" 
                    class="form-control custom-input" 
                    placeholder="Email Address"
                  >
                </div>

                <div class="flex-grow-1">
                  <input 
                    type="text" 
                    v-model="newEmployee.role" 
                    class="form-control custom-input" 
                    placeholder="Role (Admin / Employee / Branch Officer)"
                  >
                </div>

                <div class="flex-grow-1">
                  <input 
                    type="password" 
                    v-model="newEmployee.password" 
                    class="form-control custom-input" 
                    placeholder="Password"
                  >
                </div>

                <button 
                  class="btn btn-outline-primary fw-semibold" 
                  @click="addEmployee"
                >
                  Add Employee/Customer
                </button>
              </div>
            </div>

            <!-- Employee List -->
            <div class="modern-card p-4">
              <h5 class="fw-bold text-dark mb-3">Users List</h5>
              
              <div class="recent-activities-list">
                <div 
                  v-for="employee in employees" 
                  :key="employee.userId" 
                  class="activity-item d-flex justify-content-between align-items-center p-3 border-bottom"
                >
                  <div class="flex-grow-1">
                    <div class="fw-semibold text-dark">{{ employee.username }}</div>
                    <small class="text-muted">{{ employee.email }} • {{ employee.role }}</small>
                  </div>
                  <div class="text-end">
                    <small 
                      :class="[ 
                        'badge px-3 py-2 rounded-pill fw-semibold', 
                        employee.status === 'Active' ? 'bg-success-subtle text-success' : 'bg-warning-subtle text-warning' 
                      ]"
                    >
                      {{ employee.status }}
                    </small>
                    <button class="btn btn-link btn-sm text-primary ms-2" @click="openEditModal(employee)">
                      Edit
                    </button>
                  </div>
                </div>
              </div>
            </div>


          </main>
        </div>
      </div>
    </div>

    <!-- Edit Modal -->
    <div v-if="showModal" class="modal-backdrop">
      <div class="modal-card p-4">
        <h5>Edit Employee</h5>
        <input v-model="editEmployeeData.username" class="form-control mb-3" placeholder="Username" />
        <input v-model="editEmployeeData.email" class="form-control mb-3" placeholder="Email" />
        <input v-model="editEmployeeData.role" class="form-control mb-3" placeholder="Role" />
        <div class="text-end">
          <button class="btn btn-secondary me-2" @click="closeModal">Cancel</button>
          <button class="btn btn-primary" @click="saveEmployee">Save</button>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import HeaderComponent from '@/components/HeaderComponent.vue'
import SidebarComponent from '@/components/SidebarComponent.vue'

const BASE_URL = 'http://127.0.0.1:8000/admin'

export default {
  name: 'EmployeeManagement',
  components: { HeaderComponent, SidebarComponent },
  data() {
    return {
      newEmployee: { username: '', email: '', role: '', password: '' },
      employees: [],
      username: '',
      showModal: false,
      editEmployeeData: {},
    }
  },
  mounted() {
    this.fetchEmployees()
    this.username = localStorage.getItem('user_name') || 'Admin';
  },
  methods: {
    async fetchEmployees() {
      try {
        const token = localStorage.getItem('access_token')
        const res = await fetch(`${BASE_URL}/list?skip=0&limit=100`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        console.log('Fetched employees:', data)
        // Use the status provided by the backend (Active/Inactive)
        this.employees = data
      } catch (err) {
        console.error('Error fetching employees:', err)
      }
    },

    async addEmployee() {
      if (!this.newEmployee.username || !this.newEmployee.email || !this.newEmployee.role || !this.newEmployee.password) {
        alert('Please fill all fields')
        return
      }

      try {
        const token = localStorage.getItem('access_token')
        const res = await fetch(`${BASE_URL}/`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...(token ? { Authorization: `Bearer ${token}` } : {})
          },
          body: JSON.stringify(this.newEmployee)
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const addedEmployee = await res.json()
       
        this.employees.unshift({ ...addedEmployee, status: 'Active' })
        alert(`${this.newEmployee.role} added successfully!`)
        this.newEmployee = { username: '', email: '', role: '', password: '' }
      } catch (err) {
        console.error('Error adding employee:', err)
        alert('Failed to add employee.')
      }
    },

    openEditModal(employee) {
      this.editEmployeeData = { ...employee }
      this.showModal = true
    },

    closeModal() {
      this.showModal = false
    },

    async saveEmployee() {
      try {
        const token = localStorage.getItem('access_token')
        const res = await fetch(`${BASE_URL}/${this.editEmployeeData.userId}`, {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            ...(token ? { Authorization: `Bearer ${token}` } : {})
          },
          body: JSON.stringify({
            username: this.editEmployeeData.username,
            email: this.editEmployeeData.email,
            role: this.editEmployeeData.role
          }),
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const updated = await res.json()
        if (idx !== -1) {
             // Preserve the calculated status from the list
             this.employees[idx] = { ...updated, status: this.employees[idx].status }
        }
        this.closeModal()
        alert('Employee updated successfully!')
      } catch (err) {
        console.error('Error updating employee:', err)
        alert('Failed to update employee.')
      }
    }
  }
}
</script>

<style scoped>
.custom-input {
  border: 1px dashed #555;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 0.95rem;
}
.custom-input:focus {
  outline: none;
  box-shadow: 0 0 0 0.1rem rgba(0, 0, 0, 0.1);
}
.btn-outline-dark {
  border-radius: 8px;
}

.recent-activities-list .activity-item {
  border-top: 1px dashed var(--medium-gray) !important;
}
.recent-activities-list .activity-item:last-child {
  border-bottom: 1px dashed var(--medium-gray) !important;
}

/* Modal Styles */
.modal-backdrop {
  position: fixed;
  top:0; left:0; right:0; bottom:0;
  background: rgba(0,0,0,0.5);
  display: flex;
  justify-content:center;
  align-items:center;
}
.modal-card {
  background:#fff;
  border-radius:10px;
  width: 400px;
  padding: 20px;
}
</style>
