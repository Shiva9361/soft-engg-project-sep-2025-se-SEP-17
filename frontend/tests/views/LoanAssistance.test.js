import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import LoanAssistance from '@/views/customer/LoanApplication.vue'

const okResponse = data => ({ ok: true, json: async () => data })

describe('LoanAssistance.vue', () => {
  let wrapper

  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn(async (url) => {
      if (url.includes('loans/eligibility')) {
        return okResponse({ isEligible: true, maxLoanAmount: 500000, recommendedTenure: 60, interestRate: 8.5, conditions: [] })
      }
      if (url.includes('loans/me')) {
        return okResponse([])
      }
      return okResponse({})
    }))

    vi.stubGlobal('localStorage', {
      getItem: vi.fn().mockReturnValue(null),
      setItem: vi.fn(),
      removeItem: vi.fn()
    })

    wrapper = mount(LoanAssistance, {
      global: {
        stubs: {
          HeaderComponent: true,
          SidebarComponent: true,
        }
      }
    })
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('renders the component', () => {
    expect(wrapper.exists()).toBe(true)
  })

  it('shows loan application header and form', async () => {
    await flushPromises()
    expect(wrapper.find('.page-header').text()).toContain('Loan Application')
    expect(wrapper.find('select').exists()).toBe(true)
    expect(wrapper.find('input').exists()).toBe(true)
  })

  it('stubs header and sidebar components', () => {
    expect(wrapper.findComponent({ name: 'HeaderComponent' }).exists()).toBe(true)
    expect(wrapper.findComponent({ name: 'SidebarComponent' }).exists()).toBe(true)
  })

  it('renders main content', () => {
    expect(wrapper.find('main').exists()).toBe(true)
  })
})
