import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import HomeView from '@/views/HomeView.vue'

describe('HomeView.vue', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(HomeView, {
      global: {
        stubs: {
          'router-link': true
        }
      }
    })
  })

  it('renders the component', () => {
    expect(wrapper.exists()).toBe(true)
  })

  it('displays home page content', () => {
    expect(wrapper.find('.landing-page').exists()).toBe(true)
  })

  it('has navigation or login elements', () => {
    const hasContent = wrapper.findAll('button, a, router-link').length > 0
    expect(hasContent).toBe(true)
  })
})
