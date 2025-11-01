<template>
  <div class="customer-dashboard">
    <Headerbar />
    <div class="d-flex">
      <Sidebar />

      <main class="main flex-grow-1">
        <!-- Hero -->
        <div class="hero d-flex justify-content-between align-items-center p-4 mb-4 shadow-sm">
          <div>
            <h4 class="fw-bold text-white mb-1">AI Banking Assistant</h4>
            <p class="text-light mb-0">Get instant help with your banking through our intelligent assistant.</p>
          </div>
          <i class="bi bi-robot text-white fs-2"></i>
        </div>

        <div class="row gx-4">
          <!-- Left column: quick questions / capabilities -->
          <aside class="col-lg-3 mb-4">
            <div class="card shadow-sm mb-3 p-3">
              <h6 class="fw-semibold mb-2">Quick Questions</h6>
              <div class="d-flex flex-column gap-2">
                <button
                  v-for="(q, i) in quickQuestions"
                  :key="i"
                  :class="['btn btn-ghost rounded-pill text-start', { active: selectedQuick === q }]"
                  @click="onQuickClick(q)"
                >
                  {{ q }}
                </button>
              </div>
            </div>

            <div class="card shadow-sm p-3">
              <h6 class="fw-semibold mb-2">AI Capabilities</h6>
              <ul class="list-unstyled mb-0 small text-muted">
                <li class="mb-2"><i class="bi bi-check2-circle text-success me-2"></i>Account Information</li>
                <li class="mb-2"><i class="bi bi-check2-circle text-success me-2"></i>Transaction History</li>
                <li class="mb-2"><i class="bi bi-check2-circle text-success me-2"></i>Loan Assistance</li>
                <li class="mb-2"><i class="bi bi-check2-circle text-success me-2"></i>Branch Locator</li>
                <li class="mb-2"><i class="bi bi-check2-circle text-success me-2"></i>Financial Advice</li>
              </ul>
            </div>
          </aside>

          <!-- Chat area -->
          <section class="col-lg-9">
            <div class="card chat-card shadow-sm d-flex flex-column p-3">
              <!-- header inside card -->
              <div class="d-flex align-items-center mb-3">
                <div class="avatar ai me-2"><i class="bi bi-robot"></i></div>
                <div>
                  <div class="fw-semibold">AI Assistant</div>
                  <small class="text-success">Online • Ready to help</small>
                </div>
              </div>

              <!-- messages -->
              <div class="chat-body flex-grow-1 mb-3" ref="chatBody">
                <div
                  v-for="(m, idx) in messages"
                  :key="idx"
                  :class="['chat-line', m.sender]"
                >
                  <div class="avatar-wrap">
                    <div v-if="m.sender === 'bot'" class="avatar ai"><i class="bi bi-robot"></i></div>
                    <div v-else class="avatar user"><i class="bi bi-person-circle"></i></div>
                  </div>

                  <div class="bubble-wrap">
                    <div class="bubble" v-html="formatMessage(m.text)"></div>
                    <div class="time small text-muted mt-1">{{ m.time }}</div>
                  </div>
                </div>

                <!-- typing indicator -->
                <div v-if="isTyping" class="chat-line bot">
                  <div class="avatar-wrap">
                    <div class="avatar ai"><i class="bi bi-robot"></i></div>
                  </div>
                  <div class="bubble-wrap">
                    <div class="bubble typing">
                      <span class="dot"></span>
                      <span class="dot"></span>
                      <span class="dot"></span>
                    </div>
                    <div class="time small text-muted mt-1">AI is typing…</div>
                  </div>
                </div>
              </div>

              <!-- quick suggestions (in chat) -->
              <div class="mb-3 d-flex flex-wrap gap-2">
                <button
                  v-for="(s, i) in suggestions"
                  :key="i"
                  class="btn btn-outline-primary btn-sm"
                  @click="sendQuickMessage(s)"
                >{{ s }}</button>
              </div>

              <!-- input area -->
              <div class="chat-input d-flex align-items-center gap-2">
                <input
                  v-model="userMessage"
                  @keyup.enter="sendMessage"
                  type="text"
                  class="form-control"
                  placeholder="Type your message (try: 'What's my balance?')"
                  :disabled="isTyping"
                />
                <button class="btn btn-primary" @click="sendMessage" :disabled="isTyping">
                  <i class="bi bi-send"></i>
                </button>
              </div>
            </div>
          </section>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
/* ChatAssistant.vue
   - header + sidebar are reused
   - progressive bot streaming, typing indicator
   - voice input via Web Speech (optional)
*/

import { ref, nextTick, onMounted, onBeforeUnmount } from 'vue'
import Headerbar from '@/components/Headerbar.vue'
import Sidebar from '@/components/Sidebar.vue'

/* --- state --- */
const userMessage = ref('')
const messages = ref([
  {
    text: "Hello 👋 I'm SmartBank AI. How can I help you today?",
    sender: 'bot',
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
  },
])
const isTyping = ref(false)
const selectedQuick = ref(null)
const recording = ref(false)
const recognitionRef = ref(null)
const chatBody = ref(null)

/* --- content --- */
const quickQuestions = [
  "What's my account balance?",
  'Show recent transactions',
  "What's my credit score?",
  'Loan application status',
  'Find nearest branch',
  'Set up automatic payments',
]

const suggestions = [
  'Check my account balance',
  'Recent transactions',
  'Apply for a loan',
  'Find nearest branch',
  'Contact support',
]

/* --- helpers --- */
function pushUser(text) {
  messages.value.push({
    text,
    sender: 'user',
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
  })
  scrollToBottom()
}

function pushBot(text) {
  messages.value.push({
    text,
    sender: 'bot',
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
  })
  scrollToBottom()
}

function scrollToBottom() {
  nextTick(() => {
    const el = chatBody.value
    if (el) el.scrollTop = el.scrollHeight + 200
  })
}

function formatMessage(text) {
  // simple emoji / newline support and safe HTML encode
  const escaped = String(text)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
  return escaped.replace(/\n/g, '<br/>')
}

/* --- main send flow --- */
async function sendMessage() {
  const text = userMessage.value.trim()
  if (!text) return
  selectedQuick.value = null
  pushUser(text)
  userMessage.value = ''
  startBotResponse(text)
}

/* quick suggestions handlers */
function sendQuickMessage(text) {
  userMessage.value = text
  sendMessage()
}

function onQuickClick(q) {
  selectedQuick.value = q
  sendQuickMessage(q)
}

/* --- simulate streaming bot reply with typing indicator --- */
let streamingTimer = null
function startBotResponse(query) {
  // Determine a canned response based on keywords (you can wire to backend)
  isTyping.value = true

  // basic intent matching
  let responseText = "I'm sorry, I didn't understand. Could you rephrase?"
  const q = String(query).toLowerCase()
  if (q.includes('balance')) {
    responseText = 'Your current account balance is ₹28,47,650.75. Would you like a mini-statement?'
  } else if (q.includes('transaction') || q.includes('recent')) {
    responseText = "Last transactions:\n1. 22-Oct-2025 • ATM Withdrawal • ₹5,000\n2. 19-Oct-2025 • Online Transfer • ₹12,000\n3. 18-Oct-2025 • Salary Credit • ₹50,000"
  } else if (q.includes('loan')) {
    responseText = 'You are eligible for a personal loan up to <strong>₹5,00,000</strong> at 9.5% p.a. Would you like to apply?'
  } else if (q.includes('branch') || q.includes('nearest')) {
    responseText = 'Nearest branch: MG Road (1.2 km). Open now. Want directions?'
  } else if (q.includes('help') || q.includes('support') || q.includes('contact')) {
    responseText = 'You can reach support at <strong>1800-123-4567</strong> or we can schedule a callback. Which do you prefer?'
  } else if (q.includes('credit')) {
    responseText = 'Your current credit score is <strong>785</strong> — Excellent. We recommend low-interest loan offers.'
  }

  // Simulate progressive streaming: reveal tokens gradually
  simulateStreaming(responseText)
}

function simulateStreaming(fullText) {
  // remove AI typing state after complete
  let idx = 0
  isTyping.value = true

  // create a temporary message that we'll update progressively
  const tempMsg = {
    text: '',
    sender: 'bot',
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
  }
  messages.value.push(tempMsg)
  scrollToBottom()

  // streaming step: append characters in bursts for natural feel
  streamingTimer = setInterval(() => {
    // add 15-30 characters per tick (simulate varying speed)
    const chunkSize = 20 + Math.floor(Math.random() * 15)
    const nextIdx = Math.min(fullText.length, idx + chunkSize)
    tempMsg.text = fullText.slice(0, nextIdx)
    idx = nextIdx
    scrollToBottom()

    if (idx >= fullText.length) {
      clearInterval(streamingTimer)
      streamingTimer = null
      isTyping.value = false
      tempMsg.time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      // small final delay for realism
      setTimeout(() => scrollToBottom(), 120)
    }
  }, 120) // change this interval for faster/slower streaming
}

/* --- voice input (Web Speech API) --- */
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition || null
const speechSupported = !!SpeechRecognition

function startRecognition() {
  if (!SpeechRecognition) return
  const r = new SpeechRecognition()
  r.lang = 'en-IN'
  r.interimResults = false
  r.maxAlternatives = 1
  r.onresult = (ev) => {
    const text = ev.results[0][0].transcript
    userMessage.value = text
    // auto-send captured text
    sendMessage()
  }
  r.onerror = (err) => {
    // stop recording on error
    recording.value = false
    console.error('Speech recognition error', err)
  }
  r.onend = () => {
    recording.value = false
  }
  recognitionRef.value = r
  r.start()
  recording.value = true
}

function stopRecognition() {
  if (recognitionRef.value) {
    recognitionRef.value.stop()
    recognitionRef.value = null
  }
  recording.value = false
}

function toggleRecording() {
  if (!speechSupported) return
  if (recording.value) {
    stopRecognition()
  } else {
    startRecognition()
  }
}

/* lifecycle */
onMounted(() => {
  scrollToBottom()
})
onBeforeUnmount(() => {
  if (streamingTimer) clearInterval(streamingTimer)
  if (recognitionRef.value) recognitionRef.value.abort?.()
})
</script>

<style scoped>
@import "https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css";
@import "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css";

/* layout baseline */
.customer-dashboard {
  background-color: #f8fafc;
  min-height: 100vh;
}

/* main content area (header & sidebar assumed fixed) */
.main {
  margin-top: 70px;
  margin-left: 230px;
  padding: 2rem 2.5rem;
  min-height: calc(100vh - 70px);
  overflow-y: auto;
}

/* hero */
.hero {
  background: linear-gradient(90deg,#0f9d58 0%, #0b7b45 100%);
  border-radius: 12px;
  color: #fff;
}

/* left quick buttons */
.btn-ghost {
  background: #f6f9fc;
  border: 1px solid #eef2f6;
  color: #0f1724;
  padding: 0.5rem 0.75rem;
  text-align: left;
}
.btn-ghost.active {
  background: #e7f7ff;
  border-color: #cfeefc;
  box-shadow: 0 2px 8px rgba(14,165,233,0.08);
}

/* chat card */
.chat-card {
  background: #fff;
  border-radius: 12px;
  height: 75vh;
  display: flex;
  flex-direction: column;
}

/* avatar */
.avatar {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #eef4ff;
  color: #1e3a8a;
  font-size: 1.25rem;
  box-shadow: 0 2px 8px rgba(30,58,138,0.06);
}
.avatar.user {
  background: #fff0db;
  color: #b45309;
}
.avatar.ai {
  background: #e6f7f0;
  color: #047857;
}

/* chat body */
.chat-body {
  overflow-y: auto;
  padding: 0.5rem;
  flex-grow: 1;
}

/* each message row */
.chat-line {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
  align-items: flex-start;
}
.chat-line.bot {
  justify-content: flex-start;
}
.chat-line.user {
  justify-content: flex-end;
  flex-direction: row-reverse;
}

/* avatar wrap */
.avatar-wrap { width: 44px; }

/* bubble */
.bubble-wrap { max-width: 75%; }
.bubble {
  background: #f1f5f9;
  padding: 10px 14px;
  border-radius: 12px;
  color: #0f1724;
  box-shadow: 0 4px 12px rgba(2,6,23,0.04);
  white-space: pre-wrap;
  word-wrap: break-word;
}
.chat-line.user .bubble {
  background: linear-gradient(90deg,#2563eb,#1e40af);
  color: white;
}
.time { font-size: 11px; color: #94a3b8; }

/* typing indicator bubble */
.bubble.typing {
  display: inline-flex;
  gap: 6px;
  align-items: center;
  padding: 8px 12px;
}
.bubble.typing .dot {
  width: 7px;
  height: 7px;
  background: #2563eb;
  border-radius: 50%;
  display: inline-block;
  opacity: 0;
  animation: blink 1.2s infinite;
}
.bubble.typing .dot:nth-child(2) { animation-delay: 0.15s; }
.bubble.typing .dot:nth-child(3) { animation-delay: 0.3s; }

@keyframes blink {
  0% { opacity: 0; transform: translateY(0); }
  40% { opacity: 1; transform: translateY(-4px); }
  80% { opacity: 0; transform: translateY(0); }
}

/* suggestions & quick chips */
.suggestions { margin-bottom: 8px; }

/* input */
.chat-input { display:flex; gap:8px; align-items:center; }
.chat-input .form-control { border-radius: 12px; padding: 12px 14px; }

/* small responsive */
@media (max-width: 991px) {
  .main { margin-left: 0; padding: 1.25rem; }
  .chat-card { height: 60vh; }
  .avatar { width: 40px; height: 40px; }
}
</style>
