<template>
  <div class="customer-dashboard">
    <Headerbar />
    <div class="d-flex">
      <Sidebar />

      <main class="main flex-grow-1">
        <!-- Hero -->
        <section class="support-hero">
          <div>
            <h4 class="fw-semibold mb-1 text-white">Need Help?</h4>
            <p class="text-light small mb-0">
              Get quick support for your banking needs. We’re always here for you.
            </p>
          </div>
          <i class="bi bi-headset fs-2 text-white"></i>
        </section>

        <!-- Contact Options -->
        <section class="contact-options row g-4 mb-4">
          <div v-for="(option, i) in contactOptions" :key="i" class="col-md-4">
            <div class="card text-center border-0 shadow-sm py-4">
              <i :class="option.icon" class="fs-2 mb-3"></i>
              <h6 class="fw-semibold">{{ option.title }}</h6>
              <p class="text-muted small">{{ option.desc }}</p>
              <a :href="option.link" class="btn btn-outline-primary btn-sm">{{ option.action }}</a>
            </div>
          </div>
        </section>

        <!-- FAQ Section -->
        <section class="faq card border-0 shadow-sm p-4 mb-4">
          <h6 class="fw-semibold mb-3">Frequently Asked Questions</h6>
          <div class="accordion" id="faqAccordion">
            <div class="accordion-item border-0 mb-2" v-for="(faq, i) in faqs" :key="i">
              <h2 class="accordion-header" :id="'heading' + i">
                <button
                  class="accordion-button collapsed small"
                  type="button"
                  data-bs-toggle="collapse"
                  :data-bs-target="'#collapse' + i"
                >
                  <i class="bi bi-question-circle text-primary me-2"></i>{{ faq.question }}
                </button>
              </h2>
              <div
                :id="'collapse' + i"
                class="accordion-collapse collapse"
                :aria-labelledby="'heading' + i"
                data-bs-parent="#faqAccordion"
              >
                <div class="accordion-body text-muted small">{{ faq.answer }}</div>
              </div>
            </div>
          </div>
        </section>

        <!-- Submit Ticket -->
        <section class="card border-0 shadow-sm p-4">
          <h6 class="fw-semibold mb-3">Send Us a Message</h6>
          <form @submit.prevent="submitTicket">
            <div class="row g-3">
              <div class="col-md-6">
                <input v-model="ticket.name" type="text" placeholder="Full Name" class="form-control" required />
              </div>
              <div class="col-md-6">
                <input v-model="ticket.email" type="email" placeholder="Email Address" class="form-control" required />
              </div>
              <div class="col-12">
                <textarea
                  v-model="ticket.message"
                  rows="3"
                  placeholder="Describe your issue..."
                  class="form-control"
                  required
                ></textarea>
              </div>
              <div class="col-12 text-end">
                <button type="submit" class="btn btn-primary btn-sm">Submit</button>
              </div>
            </div>
          </form>
        </section>
      </main>
    </div>
  </div>
</template>

<script setup>
import Headerbar from '@/components/Headerbar.vue'
import Sidebar from '@/components/Sidebar.vue'
import { ref } from 'vue'

const contactOptions = [
  {
    icon: 'bi bi-chat-dots text-primary',
    title: 'Live Chat',
    desc: 'Chat instantly with our support assistant.',
    link: '/chat',
    action: 'Start Chat',
  },
  {
    icon: 'bi bi-telephone text-success',
    title: 'Call Support',
    desc: 'Call us anytime at our toll-free number.',
    link: 'tel:18001234567',
    action: 'Call Now',
  },
  {
    icon: 'bi bi-envelope text-danger',
    title: 'Email Us',
    desc: 'Drop us a message, and we’ll respond within 24 hrs.',
    link: 'mailto:support@smartbank.com',
    action: 'Send Email',
  },
]

const faqs = [
  {
    question: 'How can I reset my online banking password?',
    answer: 'Go to the login page and select “Forgot Password” to reset it instantly.',
  },
  {
    question: 'How do I report a lost card?',
    answer: 'Use mobile banking or call us 24×7 to block and replace your card immediately.',
  },
  {
    question: 'Can I apply for a loan online?',
    answer: 'Yes, visit our Loan Assistance page to apply and track your application.',
  },
]

const ticket = ref({ name: '', email: '', message: '' })

function submitTicket() {
  alert(`✅ Thank you, ${ticket.value.name}! Our support team will contact you soon.`)
  ticket.value = { name: '', email: '', message: '' }
}
</script>

<style scoped>
@import "https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css";
@import "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css";

.customer-dashboard {
  background-color: #f6f8fc;
  min-height: 100vh;
}

.main {
  margin-top: 70px;
  margin-left: 230px;
  padding: 2rem 2.5rem;
  min-height: calc(100vh - 70px);
  overflow-y: auto;
}

.support-hero {
  background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
  border-radius: 10px;
  padding: 1.5rem 2rem;
  margin-bottom: 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.accordion-button {
  background: #f8fafc;
  border-radius: 6px;
}

.accordion-button:not(.collapsed) {
  background: #e0e7ff;
  color: #1e3a8a;
}

textarea.form-control {
  resize: none;
}

.main::-webkit-scrollbar {
  width: 8px;
}
.main::-webkit-scrollbar-thumb {
  background-color: #cbd5e1;
  border-radius: 10px;
}
</style>
