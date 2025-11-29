import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import Help from '@/views/Help.vue'

describe('Help.vue', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(Help, {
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

  it('displays help section', () => {
    expect(wrapper.find('.support-hero').exists()).toBe(true)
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

  it('displays help content or FAQs', () => {
    const contentArea = wrapper.find('.card, .help-content, .faq')
    expect(contentArea.exists()).toBe(true)
  })
})
