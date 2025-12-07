<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="userName" user-role="employee" />
        
        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Dashboard" user-type="employee" />
          
          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">Employee Dashboard <span class="badge bg-primary fs-6">Operational Hub</span></h2>
                  <p class="text-muted mb-0">Welcome back, {{ userName.split(/[ .]/)[0] }} Here's your daily overview and pending tasks</p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="stats-card bg-gradient-primary text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Today's Tasks</small>
                    <h4 class="fw-bold mb-0">8</h4>
                  </div>
                </div>
              </div>
            </div>

            <!-- Performance Metrics -->
            <div class="row g-4 mb-4">
              <div class="col-md-6">
                <div class="metric-card modern-card p-4 text-center hover-lift">
                  <div class="metric-icon bg-primary bg-opacity-10 text-primary rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
                    <i class="bi bi-credit-card fs-4"></i>
                  </div>
                  <h3 class="fw-bold text-dark mb-1">{{chequesCount}}</h3>
                  <small class="text-muted">Cheques to Validate</small>
                  <div class="progress mt-2" style="height: 4px;">
                    <div class="progress-bar bg-primary" style="width: 70%"></div>
                  </div>
                </div>
              </div>
              <div class="col-md-6">
                <div class="metric-card modern-card p-4 text-center hover-lift">
                  <div class="metric-icon bg-success bg-opacity-10 text-success rounded-circle d-inline-flex align-items-center justify-content-center mb-3">
                    <i class="bi bi-cash-coin fs-4"></i>
                  </div>
                  <h3 class="fw-bold text-dark mb-1">{{loanCount}}</h3>
                  <small class="text-muted">Loans to Process</small>
                  <div class="progress mt-2" style="height: 4px;">
                    <div class="progress-bar bg-success" style="width: 35%"></div>
                  </div>
                </div>
              </div>
            </div>

            <div class="row g-4">
              <!-- Today's Tasks -->
              <div class="col-lg-6">
                <div class="modern-card p-4 h-100">
                  <div class="d-flex justify-content-between align-items-center mb-4">
                    <h5 class="fw-bold text-dark mb-0">Today's Tasks</h5>
                    <span class="badge bg-primary">Priority</span>
                  </div>
                  
                  <div class="tasks-list">
                    <div v-for="task in todaysTasks2" :key="task.id" 
                         class="task-item p-3 border-bottom">
                      <div class="d-flex align-items-center gap-3">
                        <div :class="['task-status', task.statusClass]"></div>
                        <div class="flex-grow-1">
                          <div class="fw-semibold text-dark">{{ task.title }}</div>
                          <small class="text-muted">{{ task.description }}</small>
                        </div>
                        <div class="task-meta text-end">
                          <small :class="['badge', task.priorityClass]">{{ task.priority }}</small>
                        </div>
                      </div>
                    </div>
                  </div>

                </div>
              </div>

              <!-- Quick Actions -->
              <div class="col-lg-6">
                <div class="modern-card p-4 h-100">
                  <h5 class="fw-bold text-dark mb-4">Quick Actions</h5>
                  
                  <div class="row g-3">
                    <div class="col-md-6" v-for="action in quickActions" :key="action.name">
                      <template v-if="action.name === 'Apply for Leave'">
                        <button @click="openLeaveModal" type="button" class="text-decoration-none btn p-0 w-100" aria-label="Apply for Leave">
                          <div class="action-card text-center p-4 rounded-3 hover-lift border w-100">
                            <div :class="['action-icon rounded-circle d-inline-flex align-items-center justify-content-center mb-3', action.bgClass]">
                              <i :class="action.icon"></i>
                            </div>
                            <div class="fw-semibold text-dark mb-2">{{ action.name }}</div>
                            <small class="text-muted">{{ action.description }}</small>
                          </div>
                        </button>
                      </template>
                      <template v-else>
                        <router-link :to="action.path" class="text-decoration-none">
                          <div class="action-card text-center p-4 rounded-3 hover-lift border">
                            <div :class="['action-icon rounded-circle d-inline-flex align-items-center justify-content-center mb-3', action.bgClass]">
                              <i :class="action.icon"></i>
                            </div>
                            <div class="fw-semibold text-dark mb-2">{{ action.name }}</div>
                            <small class="text-muted">{{ action.description }}</small>
                          </div>
                        </router-link>
                      </template>
                    </div>
                  </div>
                </div>
              </div>
            </div>

          </main>
        </div>
      </div>
    </div>
    

    <!-- Edit Modal -->
    <!-- Leave Application Modal -->
    <div v-if="showLeaveModal" class="modal-backdrop-custom">
      <div class="modal-card-custom p-4">
        <h5 class="mb-3 fw-semibold">Apply for Leave</h5>

        <!-- Start Date -->
        <div class="mb-3">
          <label class="form-label fw-medium">Start Date</label>
          <input type="date" v-model="leaveForm.startDate" class="form-control" />
        </div>

        <!-- End Date -->
        <div class="mb-3">
          <label class="form-label fw-medium">End Date</label>
          <input type="date" v-model="leaveForm.endDate" class="form-control" />
        </div>

        <!-- Reason -->
        <div class="mb-3">
          <label class="form-label fw-medium">Reason</label>
          <textarea
            v-model="leaveForm.reason"
            class="form-control"
            rows="3"
            placeholder="Enter the reason for leave"
          ></textarea>
        </div>

        <!-- Buttons -->
        <div class="text-end">
          <button class="btn btn-secondary me-2" @click="closeLeaveModal">Cancel</button>
          <button class="btn btn-primary" @click="submitLeave">Submit Request</button>
        </div>
      </div>
    </div>


  </div>
</template>

<script>
import HeaderComponent from '@/components/HeaderComponent.vue'
import SidebarComponent from '@/components/SidebarComponent.vue'

export default {
  name: 'EmployeeDashboard',
  components: {
    HeaderComponent,
    SidebarComponent
  },
  data() {
    return {
      userName: '',
      apiBase: "http://localhost:8000",
      todaysTasks2: [],
      showModal: false,
      showLeaveModal: false,
      editEmployeeData: {},
      chequesCount: 0,  
      loanCount: 0,
      leaveForm: {
        startDate: "",
        endDate: "",
        reason: "",
      },
      quickActions: [
        {
          name: 'Cheque Validation',
          path: '/employee/cheque-validation',
          icon: 'bi bi-credit-card',
          bgClass: 'bg-primary bg-opacity-10 text-primary',
          description: 'Process cheques'
        },
        {
          name: 'Loan Disbursement',
          path: '/employee/loan-disbursement',
          icon: 'bi bi-cash-coin',
          bgClass: 'bg-success bg-opacity-10 text-success',
          description: 'Approve loans'
        },
        {
          name: 'Cash Flow Forecast',
          path: '/employee/cash-flow-forecast',
          icon: 'bi bi-graph-up',
          bgClass: 'bg-warning bg-opacity-10 text-warning',
          description: 'View analytics'
        },
        {
          name: 'Apply for Leave',
          path: '#',
          icon: 'bi bi-calendar-plus',
          bgClass: 'bg-info bg-opacity-10 text-info',
          description: 'Apply for leave'
        }
      ],
      
    }
  },

  mounted() {
    this.fetchEmployeeTasks();
    this.userName = localStorage.getItem('user_name') || 'Employee';
    this.fetchChequesToValidate();
    this.fetchLoansToProcess();
  },
  methods: {
    
    async fetchEmployeeTasks() {
      try {
        const res = await fetch(`${this.apiBase}/dashboard/employee/tasks`, {
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${localStorage.getItem("access_token")}`
          }
        });
        const data = await res.json();

        this.todaysTasks2 = data.tasks.map(task => ({
          id: task.id,
          title: task.title,
          description: task.description,
          time: new Date(task.scheduled_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
          status: task.status,
          statusClass: task.status === 'pending' ? 'status-pending' : task.status === 'in-progress' ? 'status-in-progress' : 'status-completed',
          priority: task.priority,
          priorityClass: task.priority === 'High' ? 'bg-danger' : task.priority === 'Medium' ? 'bg-warning' : 'bg-info'
        }));
        console.log("Employee tasks loaded:", this.todaysTasks2);
      } catch (error) {
        console.error("Error loading loans:", error);
      }
    },
    openLeaveModal() {
      this.leaveForm = { startDate: '', endDate: '', reason: '' }
      this.showLeaveModal = true
    },

    async fetchLoansToProcess() {
      
      try {
        const token = localStorage.getItem('access_token');

        const res = await fetch(`http://127.0.0.1:8000/loans/all`, {
          method: "GET",
          headers: {
            "Accept": "application/json",
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {})
          }
        });

        if (!res.ok) {
          throw new Error(`Failed to fetch account overview. Status: ${res.status}`);
        }

        const loans = await res.json();   // array of loans
        const pendingStatuses = ["SUBMITTED", "UNDER_REVIEW"];

        this.loanCount = loans.filter(loan => 
          pendingStatuses.includes(loan.status)
        ).length;

        console.log("Loans to Process:", this.loanCount);
      } catch (err) {
        console.error("Error fetching Loan Counts:", err);
      }
    },
    async fetchChequesToValidate() {
      try {
        const token = localStorage.getItem('access_token');

        const res = await fetch(`http://127.0.0.1:8000/cheque/requests`, {
          method: "GET",
          headers: {
            "Accept": "application/json",
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {})
          }
        });

        if (!res.ok) {
          throw new Error(`Failed to fetch account overview. Status: ${res.status}`);
        }

        const cheques = await res.json();   
        this.chequesCount = cheques.length;     

        console.log("Cheque Count:", this.chequesCount);

      } catch (err) {
        console.error("Error fetching Cheque Counts:", err);
      }
    },

    closeLeaveModal() {
      this.showLeaveModal = false
    },

    closeModal() {
      this.showModal = false
    },

    async submitLeave() {
      const { startDate, endDate, reason } = this.leaveForm
      if (!startDate) {
        alert('Please select a start date for the leave.')
        return
      }
      if (!reason || reason.trim() === '') {
        alert('Please enter a reason for the leave.')
        return
      }

      const start = new Date(startDate)
      const finish = endDate ? new Date(endDate) : new Date(startDate)
      if (finish < start) {
        alert('End date cannot be earlier than start date.')
        return
      }

      const payload = {
        start_date: startDate,
        end_date: endDate || startDate,
        reason: reason.trim()
      }

      try {
        const token = localStorage.getItem('access_token')
        const res = await fetch(`${this.apiBase}/dashboard/leave/`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...(token ? { Authorization: `Bearer ${token}` } : {})
          },
          body: JSON.stringify(payload)
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const response = await res.json()
        console.log('Leave request submitted successfully:', response)
        alert('Leave request submitted successfully!')
      } catch (err) {
        console.error('Error submitting leave request:', err)
        alert('Failed to submit leave request.')
      }

      this.showLeaveModal = false
    },
  },
  computed: {
    currentDate() {
      return new Date().toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }
  }
}
</script>

<style scoped>
.metric-card {
  transition: all 0.3s ease;
  border: 1px solid var(--medium-gray);
}

.metric-card:hover {
  border-color: var(--secondary-blue);
  transform: translateY(-5px);
}

.metric-icon {
  width: 60px;
  height: 60px;
}

.task-status {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-pending {
  background-color: var(--warning-orange);
}

.status-in-progress {
  background-color: var(--secondary-blue);
}

.status-completed {
  background-color: var(--success-green);
}

.task-item {
  transition: all 0.3s ease;
}

.task-item:hover {
  background-color: #f8fafc;
  border-radius: 8px;
}

.action-icon {
  width: 50px;
  height: 50px;
  font-size: 1.25rem;
}

.action-card {
  transition: all 0.3s ease;
  border: 1px solid var(--medium-gray);
}

.action-card:hover {
  border-color: var(--secondary-blue);
  transform: translateY(-2px);
}

.activity-icon {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
}

.activity-item {
  transition: all 0.3s ease;
}

.activity-item:hover {
  background-color: #f8fafc;
  border-radius: 8px;
}
.modal-backdrop-custom {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.45);
  backdrop-filter: blur(3px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1050;
}

.modal-card-custom {
  background: #fff;
  width: 350px;
  border-radius: 12px;
  box-shadow: 0 8px 18px rgba(0, 0, 0, 0.2);
}

</style>
