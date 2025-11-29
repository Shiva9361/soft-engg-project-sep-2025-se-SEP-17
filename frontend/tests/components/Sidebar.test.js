import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import Sidebar from '@/components/Sidebar.vue'

describe('Sidebar.vue', () => {
  it('renders the component', () => {
    const wrapper = mount(Sidebar, {
      global: {
        stubs: {
          'router-link': true
        }
      }
    })
    expect(wrapper.exists()).toBe(true)
  })

  it('displays the sidebar container', () => {
    const wrapper = mount(Sidebar, {
      global: {
        stubs: {
          'router-link': true
        }
      }
    })
    expect(wrapper.find('.sidebar-menu').exists()).toBe(true)
  })

  it('has navigation menu', () => {
    const wrapper = mount(Sidebar, {
      global: {
        stubs: {
          'router-link': true
        }
      }
    })
    expect(wrapper.find('nav').exists()).toBe(true)
  })

  it('contains router links', () => {
    const wrapper = mount(Sidebar, {
      global: {
        stubs: {
          'router-link': true
        }
      }
    })
    const routerLinks = wrapper.findAllComponents({ name: 'router-link' })
    expect(routerLinks.length).toBeGreaterThan(0)
  })
})
