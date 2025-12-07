import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'

const routes = [
  {
    path: '/',
    name: 'Login',
    component: Login
  },
  {
    path: '/customer/dashboard',
    name: 'CustomerDashboard',
    component: () => import('../views/customer/Dashboard.vue')
  },
  {
    path: '/customer/cheque-validation',
    name: 'ChequeValidation',
    component: () => import('../views/customer/ChequeValidation.vue')
  },
  {
    path: '/customer/loan-application',
    name: 'LoanApplication',
    component: () => import('../views/customer/LoanApplication.vue')
  },
  {
    path: '/customer/personalized-tips',
    name: 'PersonalizedTips',
    component: () => import('../views/customer/PersonalizedTips.vue')
  },
  {
    path: '/customer/branch-map',
    name: 'BranchMap',
    component: () => import('../views/customer/BranchMap.vue')
  },
  {
    path: '/customer/chatbot',
    name: 'Chatbot',
    component: () => import('../views/customer/Chatbot.vue')
  },
  {
    path: '/employee/dashboard',
    name: 'EmployeeDashboard',
    component: () => import('../views/employee/Dashboard.vue')
  },
  {
    path: '/employee/cheque-validation',
    name: 'EmployeeChequeValidation',
    component: () => import('../views/employee/ChequeValidation.vue')
  },
  {
    path: '/employee/loan-disbursement',
    name: 'EmployeeLoanDisbursement',
    component: () => import('../views/employee/LoanDisbursement.vue')
  },
  {
    path: '/employee/cash-flow-forecast',
    name: 'EmployeeCashFlowForecast',
    component: () => import('../views/employee/CashFlowForecast.vue')
  },
  {
    path: '/admin/dashboard',
    name: 'AdminDashboard',
    component: () => import('../views/admin/Dashboard.vue')
  },
  {
    path: '/admin/employee-management',
    name: 'EmployeeManagement',
    component: () => import('../views/admin/EmployeeManagement.vue')
  },
  {
    path: '/admin/reports',
    name: 'Reports',
    component: () => import('../views/admin/Reports.vue')
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router
