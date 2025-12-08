import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import Cheque from '@/views/customer/ChequeValidation.vue'

describe('Cheque.vue', () => {
  let wrapper

  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn(async () => ({ ok: true, json: async () => ({}) })))
    vi.stubGlobal('localStorage', {
      getItem: vi.fn().mockReturnValue(null),
      setItem: vi.fn(),
      removeItem: vi.fn()
    })

    wrapper = mount(Cheque, {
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

  it('shows cheque validation page header', () => {
    expect(wrapper.find('.page-header').text()).toContain('Cheque Validation')
  })

  it('has file upload section', () => {
    expect(wrapper.find('.upload-area').exists()).toBe(true)
  })

  it('displays validation button', () => {
    const buttons = wrapper.findAll('button')
    expect(buttons.length).toBeGreaterThan(0)
  })

  it('stubs header and sidebar components', () => {
    expect(wrapper.findComponent({ name: 'HeaderComponent' }).exists()).toBe(true)
    expect(wrapper.findComponent({ name: 'SidebarComponent' }).exists()).toBe(true)
  })

  it('renders main content', () => {
    expect(wrapper.find('main').exists()).toBe(true)
  })
})
