import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import PersonalizeTips from '@/views/customer/PersonalizedTips.vue'

const okResponse = data => ({ ok: true, json: async () => data })

describe('PersonalizeTips.vue', () => {
  let wrapper

  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn(async (url) => {
      if (url.includes('tips')) {
        return okResponse({ tips: [{ tipId: 1, title: 'Save more', content: 'Use budget', generatedAt: new Date().toISOString() }] })
      }
      if (url.includes('health-score')) {
        return okResponse({ score: 75, status: 'Healthy', factors: ['Good savings'] })
      }
      if (url.includes('spending-analysis')) {
        return okResponse({ totalSpent: 0, categoryBreakdown: {}, trends: [], anomalies: [] })
      }
      if (url.includes('savings')) {
        return okResponse({ suggestions: ['Cut costs'] })
      }
      if (url.includes('investment-recommendations')) {
        return okResponse({ recommendations: ['Invest in index funds'] })
      }
      return okResponse({})
    }))

    vi.stubGlobal('localStorage', {
      getItem: vi.fn().mockReturnValue(null),
      setItem: vi.fn(),
      removeItem: vi.fn()
    })

    wrapper = mount(PersonalizeTips, {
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

  it('shows page header and tips', async () => {
    await flushPromises()
    expect(wrapper.find('.page-header').exists()).toBe(true)
    const cards = wrapper.findAll('.tip-card')
    expect(cards.length).toBeGreaterThan(0)
  })

  it('stubs header and sidebar components', () => {
    expect(wrapper.findComponent({ name: 'HeaderComponent' }).exists()).toBe(true)
    expect(wrapper.findComponent({ name: 'SidebarComponent' }).exists()).toBe(true)
  })
})
