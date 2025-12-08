import { describe, it, expect } from 'vitest'
import router from '@/router/index.js'

describe('Router', () => {
  it('has login route', () => {
    const homeRoute = router.getRoutes().find(r => r.name === 'Login')
    expect(homeRoute).toBeDefined()
    expect(homeRoute.path).toBe('/')
  })

  it('has customer dashboard route', () => {
    const dashboardRoute = router.getRoutes().find(r => r.name === 'CustomerDashboard')
    expect(dashboardRoute).toBeDefined()
    expect(dashboardRoute.path).toBe('/customer/dashboard')
  })

  it('has cheque validation route', () => {
    const chequeRoute = router.getRoutes().find(r => r.name === 'ChequeValidation')
    expect(chequeRoute).toBeDefined()
    expect(chequeRoute.path).toBe('/customer/cheque-validation')
  })

  it('has loan application route', () => {
    const loanRoute = router.getRoutes().find(r => r.name === 'LoanApplication')
    expect(loanRoute).toBeDefined()
    expect(loanRoute.path).toBe('/customer/loan-application')
  })

  it('has personalized tips route', () => {
    const tipsRoute = router.getRoutes().find(r => r.name === 'PersonalizedTips')
    expect(tipsRoute).toBeDefined()
    expect(tipsRoute.path).toBe('/customer/personalized-tips')
  })

  it('has chatbot route', () => {
    const chatRoute = router.getRoutes().find(r => r.name === 'Chatbot')
    expect(chatRoute).toBeDefined()
    expect(chatRoute.path).toBe('/customer/chatbot')
  })

  it('has branch map route', () => {
    const branchRoute = router.getRoutes().find(r => r.name === 'BranchMap')
    expect(branchRoute).toBeDefined()
    expect(branchRoute.path).toBe('/customer/branch-map')
  })

  it('all routes have valid components', () => {
    const allRoutes = router.getRoutes()
    allRoutes.forEach(route => {
      expect(route.components || route.component).toBeDefined()
    })
  })
})
