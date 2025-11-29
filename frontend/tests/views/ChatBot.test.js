import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import ChatBot from '@/views/ChatBot.vue'

describe('ChatBot.vue', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(ChatBot, {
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

  it('displays chatbot section', () => {
    expect(wrapper.find('.hero').exists()).toBe(true)
  })

  it('has chat interface', () => {
    const chatContainer = wrapper.find('.chat-card, .chat-body')
    expect(chatContainer.exists()).toBe(true)
  })

  it('has message input field', () => {
    expect(wrapper.find('input, textarea').exists()).toBe(true)
  })

  it('has send button', () => {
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
