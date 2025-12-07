<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent :user-name="userName" user-role="customer" />

        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Chatbot" user-type="customer" />

          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">
                    SmartBank Assistant
                    <span class="badge bg-success fs-6">AI Powered</span>
                  </h2>
                  <p class="text-muted mb-0">Get instant answers to your banking questions 24/7</p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="stats-card bg-gradient-success text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Response Time</small>
                    <h4 class="fw-bold mb-0">< 5s</h4>
                  </div>
                </div>
              </div>
            </div>

            <div class="row g-4">
              <!-- Chat Area -->
              <div class="col-lg-8">
                <div class="modern-card p-0 overflow-hidden h-100">
                  <div class="chat-header bg-gradient-primary text-white p-4">
                    <div class="d-flex align-items-center gap-3">
                      <div class="chatbot-avatar bg-white text-primary rounded-circle d-flex align-items-center justify-content-center">
                        <i class="bi bi-robot fs-5"></i>
                      </div>
                      <div>
                        <h5 class="fw-bold mb-1">SmartBank AI Assistant</h5>
                        <small class="opacity-75">Online • Typically replies in seconds</small>
                      </div>
                    </div>
                    <div class="chat-actions">
                      <button class="btn btn-light btn-sm">
                        <i class="bi bi-three-dots"></i>
                      </button>
                    </div>
                  </div>

                  <!-- Chat Messages -->
                  <div class="chat-messages p-4" ref="chatMessages">
                    <div v-for="(message, index) in messages" :key="index"
                      :class="['message-group mb-4', message.type === 'user' ? 'user-message' : 'bot-message']">
                      <div class="message-bubble">
                        <div class="message-content">{{ message.content }}</div>
                        <div class="message-time small mt-1"
                          :class="message.type === 'user' ? 'user-message-time' : 'text-muted'">
                          {{ message.time }}
                        </div>
                      </div>
                    </div>

                    <div class="bot-message" v-if="isTyping">
                      <div class="message-bubble">
                        <div class="typing-indicator d-flex align-items-center gap-1">
                          <div class="dot"></div><div class="dot"></div><div class="dot"></div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Quick Suggestions -->
                  <div class="quick-suggestions px-4 pb-3">
                    <div class="suggestions-scroll">
                      <button v-for="suggestion in quickSuggestions" :key="suggestion"
                        class="btn btn-outline-primary btn-sm me-2 mb-2"
                        @click="sendQuickMessage(suggestion)">
                        {{ suggestion }}
                      </button>
                    </div>
                  </div>

                  <!-- Input -->
                  <div class="chat-input p-4 border-top">
                    <div class="input-group">
                      <input type="text" class="form-control border-0"
                        placeholder="Type your message..."
                        v-model="newMessage"
                        @keypress.enter="sendMessage"
                        ref="messageInput" />
                      <button class="btn btn-outline-secondary border-0"><i class="bi bi-paperclip"></i></button>
                      <button class="btn btn-primary-modern border-0"
                        @click="sendMessage"
                        :disabled="!newMessage.trim() || isTyping">
                        <i class="bi bi-send"></i>
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Side Info -->
              <div class="col-lg-4">
                <div class="modern-card p-4 h-100">
                  <div class="d-flex align-items-start gap-3 mb-4">
                    <div class="section-icon bg-info bg-opacity-10 text-info rounded-circle d-flex align-items-center justify-content-center">
                      <i class="bi bi-info-circle fs-5"></i>
                    </div>
                    <h5 class="fw-bold text-dark mb-0">Assistant Features</h5>
                  </div>

                  <div class="features-list">
                    <div class="feature-item p-3 border-bottom">
                      <div class="d-flex align-items-start gap-3">
                        <div class="feature-icon bg-success bg-opacity-10 text-success rounded-circle d-flex align-items-center justify-content-center">
                          <i class="bi bi-shield-check"></i>
                        </div>
                        <div>
                          <div class="fw-semibold text-dark mb-1">24/7 Support</div>
                          <small class="text-muted">Get help anytime with instant responses</small>
                        </div>
                      </div>
                    </div>
                    <div class="feature-item p-3 border-bottom">
                      <div class="d-flex align-items-start gap-3">
                        <div class="feature-icon bg-primary bg-opacity-10 text-primary rounded-circle d-flex align-items-center justify-content-center">
                          <i class="bi bi-currency-exchange"></i>
                        </div>
                        <div>
                          <div class="fw-semibold text-dark mb-1">Financial Advice</div>
                          <small class="text-muted">Personalized tips based on your profile</small>
                        </div>
                      </div>
                    </div>
                    <div class="feature-item p-3 border-bottom">
                      <div class="d-flex align-items-start gap-3">
                        <div class="feature-icon bg-warning bg-opacity-10 text-warning rounded-circle d-flex align-items-center justify-content-center">
                          <i class="bi bi-lightning"></i>
                        </div>
                        <div>
                          <div class="fw-semibold text-dark mb-1">Quick Actions</div>
                          <small class="text-muted">Perform banking tasks without leaving chat</small>
                        </div>
                      </div>
                    </div>
                    <div class="feature-item p-3">
                      <div class="d-flex align-items-start gap-3">
                        <div class="feature-icon bg-danger bg-opacity-10 text-danger rounded-circle d-flex align-items-center justify-content-center">
                          <i class="bi bi-graph-up"></i>
                        </div>
                        <div>
                          <div class="fw-semibold text-dark mb-1">AI Insights</div>
                          <small class="text-muted">Smart analysis of your financial health</small>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div class="common-questions mt-4">
                    <h6 class="fw-bold text-dark mb-3">Common Questions</h6>
                    <button v-for="q in commonQuestions" :key="q"
                      class="btn btn-outline-secondary w-100 text-start mb-2"
                      @click="sendQuickMessage(q)">
                      {{ q }}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </main>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import HeaderComponent from '@/components/HeaderComponent.vue';
import SidebarComponent from '@/components/SidebarComponent.vue';

export default {
  components: { HeaderComponent, SidebarComponent },
  data() {
    return {
      messages: [],
      userName: "",
      newMessage: "",
      isTyping: false,
      sessionId: null,
      API_URL: "http://localhost:8000/chatbot",
      quickSuggestions: [
        "Check account balance", "Loan application status",
        "Recent transactions", "Branch locations", "Credit card offers"
      ],
      commonQuestions: [
        "How do I apply for a loan?", "What is my current balance?",
        "Where is the nearest branch?",
        "What are your interest rates?"
      ]
    };
  },
  methods: {
    async initSession() {
      try {
        const token = localStorage.getItem("access_token");
        const res = await fetch(`${this.API_URL}/session`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
          },
          body: JSON.stringify({ userId: localStorage.getItem("user_id") }),
        });

        if (!res.ok) throw new Error("Session creation failed");

        const session = await res.json();
        this.sessionId = session.sessionId;
        await this.loadHistory();
      } catch (err) {
        console.error("Failed to init session:", err);
        // Show error message from backend
        const now = new Date();
        this.messages.push({
          type: 'bot',
          content: "Unable to start chat session.",
          timestamp: now,
          time: this.formatTimestamp(now)
        });
      }
    },

    async loadHistory() {
      if (!this.sessionId) return;
      try {
        const token = localStorage.getItem("access_token");
        const userId = localStorage.getItem("customerID");

        const res = await fetch(`${this.API_URL}/session/${this.sessionId}/history?userId=${userId}`, {
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
          }
        });

        if (res.status === 404) {
          // No messages yet → empty array
          this.messages = [];
          return;
        }

        const data = await res.json();
        this.messages = (data.messages || [])
          .map(m => ({
            type: m.sender === "USER" ? "user" : "bot",
            content: m.content,
            timestamp: m.timestamp ? new Date(m.timestamp + 'Z') : new Date()
          }))
          .sort((a, b) => a.timestamp - b.timestamp)
          .map(m => ({ ...m, time: this.formatTimestamp(m.timestamp) }));

        this.scrollToBottom();
      } catch (err) {
        console.error("Failed to load history:", err);
      }
    },

    formatTimestamp(ts) {
      const date = new Date(ts);
      return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    },

    async sendMessage() {
      if (!this.newMessage.trim() || this.isTyping || !this.sessionId) return;

      const text = this.newMessage;
      this.newMessage = "";

      const now = new Date();
      this.messages.push({ type: "user", content: text, timestamp: now, time: this.formatTimestamp(now) });
      this.scrollToBottom();

      this.isTyping = true;
      const token = localStorage.getItem("access_token");

      try {
        const res = await fetch(`${this.API_URL}/message`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
          },
          body: JSON.stringify({ sessionId: this.sessionId, sender: "USER", message: text })
        });

        if (!res.ok) throw new Error("Message sending failed");

        const botMessages = await res.json();
        const botArray = Array.isArray(botMessages) ? botMessages : [botMessages];

        botArray.forEach(m => {
          const ts = m.timestamp ? new Date(m.timestamp + 'Z') : new Date();
          this.messages.push({
            type: m.sender === "USER" ? "user" : "bot",
            content: m.content,
            timestamp: ts,
            time: this.formatTimestamp(ts)
          });
        });

        // Keep messages in order
        this.messages.sort((a, b) => a.timestamp - b.timestamp);
        this.messages.forEach(m => m.time = this.formatTimestamp(m.timestamp));
      } catch (err) {
        console.error("Failed to send message:", err);
        const errorTime = new Date();
        this.messages.push({
          type: 'bot',
          content: " Unable to send message.",
          timestamp: errorTime,
          time: this.formatTimestamp(errorTime)
        });
      } finally {
        this.isTyping = false;
        this.scrollToBottom();
      }
    },

    scrollToBottom() {
      this.$nextTick(() => {
        if (this.$refs.chatMessages) {
          this.$refs.chatMessages.scrollTop = this.$refs.chatMessages.scrollHeight;
        }
      });
    },

    sendQuickMessage(text) {
      this.newMessage = text;
      this.sendMessage();
    }
  },

  mounted() {
    this.initSession();
    this.$nextTick(() => this.$refs.messageInput?.focus());
    this.userName = localStorage.getItem('user_name') || 'Customer';
  }
};
</script>

<style scoped>
.feature-icon { width: 42px; height: 42px; }
.chat-header { display: flex; justify-content: space-between; align-items: center; }
.chatbot-avatar { width: 50px; height: 50px; }
.chat-messages { height: 400px; overflow-y: auto; background: #f8fafc; }
.message-group { display: flex; }
.user-message { justify-content: flex-end; }
.bot-message { justify-content: flex-start; }
.message-bubble { max-width: 70%; padding: 12px 16px; border-radius: 18px; position: relative; }
.user-message .message-bubble { background: var(--gradient-primary); color: white; border-bottom-right-radius: 4px; }
.bot-message .message-bubble { background: white; color: var(--text-dark); border: 1px solid var(--medium-gray); border-bottom-left-radius: 4px; }
.user-message-time { color: white !important; }
.typing-indicator { padding: 8px 0; }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--dark-gray); animation: typing 1.4s infinite ease-in-out; }
.dot:nth-child(1) { animation-delay: -0.32s; }
.dot:nth-child(2) { animation-delay: -0.16s; }
.quick-suggestions { border-top: 1px solid var(--medium-gray); }
.suggestions-scroll { display: flex; overflow-x: auto; padding-bottom: 4px; }
.chat-input { background: white; }
</style>
