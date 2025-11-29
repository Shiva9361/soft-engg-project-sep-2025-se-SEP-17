import { describe, it, expect } from 'vitest'
import router from '@/router/index.js'

describe('Router', () => {
  it('has home route', () => {
    const homeRoute = router.getRoutes().find(r => r.name === 'home')
    expect(homeRoute).toBeDefined()
    expect(homeRoute.path).toBe('/')
  })

  it('has customer dashboard route', () => {
    const dashboardRoute = router.getRoutes().find(r => r.name === 'customerdashboard')
    expect(dashboardRoute).toBeDefined()
    expect(dashboardRoute.path).toBe('/customerdashboard')
  })

  it('has cheque route', () => {
    const chequeRoute = router.getRoutes().find(r => r.name === 'cheque')
    expect(chequeRoute).toBeDefined()
    expect(chequeRoute.path).toBe('/cheque')
  })

  it('has loan assistance route', () => {
    const loanRoute = router.getRoutes().find(r => r.name === 'loanassistance')
    expect(loanRoute).toBeDefined()
    expect(loanRoute.path).toBe('/loanassistance')
  })

  it('has transfer money route', () => {
    const transferRoute = router.getRoutes().find(r => r.name === 'transfermoney')
    expect(transferRoute).toBeDefined()
    expect(transferRoute.path).toBe('/transfermoney')
  })

  it('has chatbot route', () => {
    const chatRoute = router.getRoutes().find(r => r.name === 'chatbot')
    expect(chatRoute).toBeDefined()
    expect(chatRoute.path).toBe('/chatbot')
  })

  it('has branch map route', () => {
    const branchRoute = router.getRoutes().find(r => r.name === 'branchmap')
    expect(branchRoute).toBeDefined()
    expect(branchRoute.path).toBe('/branchmap')
  })

  it('all routes have valid components', () => {
    const allRoutes = router.getRoutes()
    allRoutes.forEach(route => {
      expect(route.components || route.component).toBeDefined()
    })
  })
})
