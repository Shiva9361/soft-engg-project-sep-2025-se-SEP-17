import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import Customerdashboard from '@/views/customer/Dashboard.vue'

const okResponse = data => ({ ok: true, json: async () => data })

describe('Customerdashboard.vue', () => {
  let wrapper

  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn(async (url) => {
      if (url.includes('/transactions/me')) {
        return okResponse([])
      }
      if (url.includes('/accounts/me')) {
        return okResponse([])
      }
      if (url.includes('/loans/me')) {
        return okResponse([])
      }
      return okResponse([])
    }))

    vi.stubGlobal('localStorage', {
      getItem: vi.fn().mockImplementation(key => (key === 'user_name' ? 'John Doe' : null)),
      setItem: vi.fn(),
      removeItem: vi.fn()
    })

    wrapper = mount(Customerdashboard, {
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

  it('shows greeting and overview sections', async () => {
    await flushPromises()
    expect(wrapper.text()).toContain('Good morning')
    expect(wrapper.find('.metric-card').exists()).toBe(true)
  })

  it('renders quick actions and transactions sections', async () => {
    await flushPromises()
    expect(wrapper.findAll('.action-card').length).toBeGreaterThan(0)
    expect(wrapper.text()).toContain('Recent Transactions')
  })

  it('stubs header and sidebar components', () => {
    expect(wrapper.findComponent({ name: 'HeaderComponent' }).exists()).toBe(true)
    expect(wrapper.findComponent({ name: 'SidebarComponent' }).exists()).toBe(true)
  })
})
