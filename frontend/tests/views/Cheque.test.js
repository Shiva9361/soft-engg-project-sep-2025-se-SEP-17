import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import Cheque from '@/views/Cheque.vue'

describe('Cheque.vue', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(Cheque, {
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

  it('displays cheque validation title', () => {
    expect(wrapper.find('.hero').exists()).toBe(true)
  })

  it('has file upload section', () => {
    expect(wrapper.find('.upload-box').exists()).toBe(true)
  })

  it('displays validation button', () => {
    const buttons = wrapper.findAll('button')
    expect(buttons.length).toBeGreaterThan(0)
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
})
