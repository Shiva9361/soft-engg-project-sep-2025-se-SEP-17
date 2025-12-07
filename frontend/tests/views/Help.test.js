import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import Help from '@/views/Login.vue'

describe('Help (repurposed Login) view', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(Help, {
      global: {
        stubs: {
          'router-link': true,
        },
      },
    })
  })

  it('renders the component', () => {
    expect(wrapper.exists()).toBe(true)
  })

  it('shows login container', () => {
    expect(wrapper.find('.login-container').exists()).toBe(true)
  })

  it('has form controls', () => {
    const inputs = wrapper.findAll('input')
    expect(inputs.length).toBeGreaterThan(0)
  })
})
