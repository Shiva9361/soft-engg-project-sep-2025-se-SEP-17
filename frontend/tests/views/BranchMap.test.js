import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import BranchMap from '@/views/BranchMap.vue'

describe('BranchMap.vue', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(BranchMap, {
      global: {
        stubs: {
          Headerbar: true,
          Sidebar: true
        }
      }
    })
  })

  it('renders the component', () => {
    expect(wrapper.exists()).toBe(true)
  })

  it('displays branch map section', () => {
    expect(wrapper.find('.hero').exists()).toBe(true)
  })

  it('renders Headerbar component', () => {
    expect(wrapper.findComponent({ name: 'Headerbar' }).exists()).toBe(true)
  })

  it('renders Sidebar component', () => {
    expect(wrapper.findComponent({ name: 'Sidebar' }).exists()).toBe(true)
  })

  it('has main content area', () => {
    expect(wrapper.find('.main').exists()).toBe(true)
  })

  it('has map container or branch list', () => {
    const container = wrapper.find('.map-container, .branch-list, .card')
    expect(container.exists()).toBe(true)
  })
})
