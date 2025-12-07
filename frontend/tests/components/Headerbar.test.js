import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import HeaderComponent from '@/components/HeaderComponent.vue'

describe('HeaderComponent.vue', () => {
  const factory = () =>
    mount(HeaderComponent, {
      props: {
        userName: 'Test User',
        userRole: 'Customer',
      },
    })

  it('renders the component', () => {
    const wrapper = factory()
    expect(wrapper.exists()).toBe(true)
  })

  it('shows bank title', () => {
    const wrapper = factory()
    expect(wrapper.text()).toContain('SmartBank')
  })

  it('shows user info and logout button', () => {
    const wrapper = factory()
    expect(wrapper.text()).toContain('Test User')
    expect(wrapper.text()).toContain('Customer')
    expect(wrapper.find('button').text()).toContain('Logout')
  })

  it('logout button uses danger styling', () => {
    const wrapper = factory()
    const logoutButton = wrapper.find('button')
    expect(logoutButton.classes()).toContain('btn-outline-danger')
  })

  it('shows the bank icon and title', () => {
    const wrapper = factory()
    expect(wrapper.find('.bi-bank2').exists()).toBe(true)
    expect(wrapper.text()).toContain('SmartBank Portal')
  })
})
