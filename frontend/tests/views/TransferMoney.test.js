import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import TransferMoney from '@/views/TransferMoney.vue'
import Headerbar from '@/components/Headerbar.vue'
import Sidebar from '@/components/Sidebar.vue'

describe('TransferMoney.vue', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(TransferMoney, {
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

  it('displays the transfer money title', () => {
    expect(wrapper.text()).toContain('Transfer Money')
  })

  it('displays hero section with description', () => {
    expect(wrapper.find('.hero').exists()).toBe(true)
    expect(wrapper.text()).toContain('Securely send funds')
  })

  it('has transfer type buttons', () => {
    expect(wrapper.find('.transfer-type').exists()).toBe(true)
  })

  it('displays transfer form', () => {
    expect(wrapper.find('form').exists()).toBe(true)
  })

  it('has from account select field', () => {
    const select = wrapper.find('select')
    expect(select.exists()).toBe(true)
    expect(wrapper.text()).toContain('From Account')
  })

  it('has to account input field', () => {
    const inputs = wrapper.findAll('input[type="text"]')
    expect(inputs.length).toBeGreaterThan(0)
    expect(wrapper.text()).toContain('To Account')
  })

  it('has amount input field', () => {
    const amountInput = wrapper.find('input[type="number"]')
    expect(amountInput.exists()).toBe(true)
    expect(wrapper.text()).toContain('Amount')
  })

  it('has remarks input field', () => {
    expect(wrapper.text()).toContain('Remarks')
  })

  it('has transfer submit button', () => {
    const button = wrapper.find('button[type="submit"]')
    expect(button.exists()).toBe(true)
    expect(button.text()).toContain('Transfer Now')
  })

  it('displays smart insights section', () => {
    expect(wrapper.text()).toContain('Smart Insights')
  })

  it('shows security message', () => {
    expect(wrapper.text()).toContain('encrypted and secured')
  })

  it('form has required validation', () => {
    const form = wrapper.find('form')
    const requiredInputs = form.findAll('[required]')
    expect(requiredInputs.length).toBeGreaterThan(0)
  })

  it('amount input accepts numbers', () => {
    const amountInput = wrapper.find('input[type="number"]')
    expect(amountInput.attributes('type')).toBe('number')
  })

  it('has currency symbol for amount', () => {
    const currencySymbol = wrapper.find('.input-group-text')
    expect(currencySymbol.exists()).toBe(true)
    expect(currencySymbol.text()).toBe('₹')
  })

  it('renders Headerbar component', () => {
    expect(wrapper.findComponent({ name: 'Headerbar' }).exists()).toBe(true)
  })

  it('renders Sidebar component', () => {
    expect(wrapper.findComponent({ name: 'Sidebar' }).exists()).toBe(true)
  })
})
