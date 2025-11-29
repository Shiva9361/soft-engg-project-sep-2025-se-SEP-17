import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import PersonalizeTips from '@/views/PersonalizeTips.vue'

describe('PersonalizeTips.vue', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(PersonalizeTips, {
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

  it('displays personalized tips section', () => {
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

  it('displays tips or insights', () => {
    const cards = wrapper.findAll('.summary-card, .tip-card')
    expect(cards.length).toBeGreaterThan(0)
  })
})
