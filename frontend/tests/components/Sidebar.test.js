import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import SidebarComponent from '@/components/SidebarComponent.vue'

describe('SidebarComponent.vue', () => {
  beforeEach(() => {
    vi.stubGlobal('localStorage', {
      getItem: vi.fn().mockImplementation(key => (key === 'user_name' ? 'Test User' : null)),
      setItem: vi.fn(),
      removeItem: vi.fn()
    })
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  const factory = () =>
    mount(SidebarComponent, {
      props: {
        currentPage: 'Dashboard',
        userType: 'customer'
      },
      global: {
        stubs: { 'router-link': true },
      },
    })

  it('renders the component', () => {
    const wrapper = factory()
    expect(wrapper.exists()).toBe(true)
  })

  it('shows user info', () => {
    const wrapper = factory()
    expect(wrapper.text()).toContain('Test User')
    expect(wrapper.text().toLowerCase()).toContain('customer')
  })

  it('renders navigation items', () => {
    const wrapper = factory()
    const links = wrapper.findAll('router-link-stub')
    expect(links.length).toBeGreaterThan(0)
  })
})
