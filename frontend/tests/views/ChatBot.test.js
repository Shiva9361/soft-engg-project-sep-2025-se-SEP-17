import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import ChatBot from '@/views/customer/Chatbot.vue'

const okResponse = data => ({ ok: true, json: async () => data })

describe('ChatBot.vue', () => {
  let wrapper

  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn(async (url, opts) => {
      if (url.includes('/session') && (!opts || opts.method === 'POST')) {
        return okResponse({ sessionId: 'session-1' })
      }
      if (url.includes('/history')) {
        return okResponse({ messages: [] })
      }
      if (url.includes('/message')) {
        return okResponse([{ sender: 'BOT', content: 'Hello', timestamp: new Date().toISOString() }])
      }
      return okResponse({})
    }))

    vi.stubGlobal('localStorage', {
      getItem: vi.fn().mockReturnValue(null),
      setItem: vi.fn(),
      removeItem: vi.fn()
    })

    wrapper = mount(ChatBot, {
      global: {
        stubs: {
          HeaderComponent: true,
          SidebarComponent: true,
        }
      }
    })
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('renders the component', () => {
    expect(wrapper.exists()).toBe(true)
  })

  it('shows chatbot header and input', async () => {
    await flushPromises()
    expect(wrapper.find('.page-header').text()).toContain('SmartBank Assistant')
    expect(wrapper.find('.chat-messages').exists()).toBe(true)
    expect(wrapper.find('.chat-input').exists()).toBe(true)
    expect(wrapper.find('input').exists()).toBe(true)
  })

  it('stubs header and sidebar components', () => {
    expect(wrapper.findComponent({ name: 'HeaderComponent' }).exists()).toBe(true)
    expect(wrapper.findComponent({ name: 'SidebarComponent' }).exists()).toBe(true)
  })
})
