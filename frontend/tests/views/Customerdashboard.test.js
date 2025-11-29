import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import Customerdashboard from '@/views/Customerdashboard.vue'

describe('Customerdashboard.vue', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(Customerdashboard, {
      global: {
        stubs: {
          Headerbar: true,
          Sidebar: true,
          'router-link': true
        }
      }
    })
  })

  it('renders the component', () => {
    expect(wrapper.exists()).toBe(true)
  })

  it('displays welcome message', () => {
    expect(wrapper.text()).toContain('Welcome back')
  })

  it('shows user name in greeting', () => {
    expect(wrapper.text()).toContain('John')
  })

  it('displays hero section', () => {
    expect(wrapper.find('.hero').exists()).toBe(true)
  })

  it('shows account balance section', () => {
    expect(wrapper.text()).toContain('Account Balance')
  })

  it('displays account balance amount', () => {
    expect(wrapper.text()).toContain('₹28,500')
  })

  it('shows primary savings account label', () => {
    expect(wrapper.text()).toContain('Primary Savings Account')
  })

  it('has transfer money button', () => {
    const routerLinks = wrapper.findAllComponents({ name: 'router-link' })
    expect(routerLinks.length).toBeGreaterThan(0)
  })

  it('has download statement button', () => {
    expect(wrapper.text()).toContain('Download Statement')
  })

  it('displays AI-Powered Quick Actions section', () => {
    expect(wrapper.text()).toContain('AI-Powered Quick Actions')
  })

  it('shows check validation action', () => {
    expect(wrapper.text()).toContain('Check Validation')
    expect(wrapper.text()).toContain('AI-powered cheque verification')
  })

  it('shows AI chatbot action', () => {
    expect(wrapper.text()).toContain('AI Chatbot')
    expect(wrapper.text()).toContain('Instant banking help')
  })

  it('shows financial insights action', () => {
    expect(wrapper.text()).toContain('Financial Insights')
    expect(wrapper.text()).toContain('AI-driven spending analysis')
  })

  it('shows branch locator action', () => {
    expect(wrapper.text()).toContain('Branch Locator')
    expect(wrapper.text()).toContain('AI-powered branch suggestions')
  })

  it('displays recent transactions section', () => {
    expect(wrapper.text()).toContain('Recent Transactions')
  })

  it('shows transaction items', () => {
    expect(wrapper.find('.transaction-item').exists()).toBe(true)
  })

  it('displays person icon in hero', () => {
    expect(wrapper.find('.bi-person-circle').exists()).toBe(true)
  })

  it('renders Headerbar component', () => {
    expect(wrapper.findComponent({ name: 'Headerbar' }).exists()).toBe(true)
  })

  it('renders Sidebar component', () => {
    expect(wrapper.findComponent({ name: 'Sidebar' }).exists()).toBe(true)
  })

  it('has action cards with icons', () => {
    const actionCards = wrapper.findAll('.action-card')
    expect(actionCards.length).toBe(4)
  })
})
