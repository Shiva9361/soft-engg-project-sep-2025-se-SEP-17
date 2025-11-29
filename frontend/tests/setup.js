import { config } from '@vue/test-utils'

// Mock router-link globally
config.global.stubs = {
  'router-link': {
    template: '<a><slot /></a>',
  },
}

// Mock Bootstrap Icons
global.CSS = { supports: () => false }
