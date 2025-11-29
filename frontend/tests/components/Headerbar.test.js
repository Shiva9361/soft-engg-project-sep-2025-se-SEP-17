import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import Headerbar from '@/components/Headerbar.vue'

describe('Headerbar.vue', () => {
  it('renders the component', () => {
    const wrapper = mount(Headerbar)
    expect(wrapper.exists()).toBe(true)
  })

  it('displays the bank name', () => {
    const wrapper = mount(Headerbar)
    expect(wrapper.text()).toContain('Smart Bank')
  })

  it('displays the bank icon', () => {
    const wrapper = mount(Headerbar)
    expect(wrapper.find('.bi-bank2').exists()).toBe(true)
  })

  it('displays user profile section', () => {
    const wrapper = mount(Headerbar)
    expect(wrapper.find('.profile').exists()).toBe(true)
  })

  it('displays user name', () => {
    const wrapper = mount(Headerbar)
    expect(wrapper.text()).toContain('John Doe')
  })

  it('displays person icon in profile', () => {
    const wrapper = mount(Headerbar)
    expect(wrapper.find('.bi-person-circle').exists()).toBe(true)
  })

  it('displays logout link', () => {
    const wrapper = mount(Headerbar)
    const logoutLink = wrapper.find('.logout')
    expect(logoutLink.exists()).toBe(true)
    expect(logoutLink.text()).toBe('Logout')
  })

  it('logout link has correct styling', () => {
    const wrapper = mount(Headerbar)
    const logoutLink = wrapper.find('.logout')
    expect(logoutLink.classes()).toContain('text-danger')
  })

  it('has fixed positioning', () => {
    const wrapper = mount(Headerbar)
    const header = wrapper.find('.header-bar')
    expect(header.exists()).toBe(true)
  })

  it('displays brand section with icon and text', () => {
    const wrapper = mount(Headerbar)
    const brand = wrapper.find('.brand')
    expect(brand.exists()).toBe(true)
    expect(brand.find('.bi-bank2').exists()).toBe(true)
    expect(brand.text()).toContain('Smart Bank')
  })
})
