import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import Customerdashboard from '@/views/Customerdashboard.vue'
import Headerbar from '@/components/Headerbar.vue'
import Sidebar from '@/components/Sidebar.vue'
import Cheque from '@/views/Cheque.vue'
import LoanAssistance from '@/views/LoanAssistance.vue'
import PersonalizeTips from '@/views/PersonalizeTips.vue'
import BranchMap from '@/views/BranchMap.vue'
import ChatBot from '@/views/ChatBot.vue'
import Help from '@/views/Help.vue'
import TransferMoney from '@/views/TransferMoney.vue'

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView
  },
  {
    path: '/customerdashboard',
    name: 'customerdashboard',
    component: Customerdashboard
    // route level code-splitting
    // this generates a separate chunk (about.[hash].js) for this route
    // which is lazy-loaded when the route is visited.
    // component: function () {
    //   return import(/* webpackChunkName: "about" */ '../views/AboutView.vue')
    // }
  },
  {
    path:'/headerbar',
    name:'headerbar',
    component:Headerbar
  },
  {
    path:'/sidebar',
    name:'sidebar',
    component:Sidebar
  },
  {
    path:'/cheque',
    name:'cheque',
    component:Cheque
  },
  {
    path:'/loanassistance',
    name:'loanassistance',
    component:LoanAssistance
  },
  {
    path:'/personalizetips',
    name:'personalizetips',
    component:PersonalizeTips
  },
  {
    path:'/branchmap',
    name:'branchmap',
    component:BranchMap
  }
  ,
  {
    path:'/chatbot',
    name:'chatbot',
    component:ChatBot
  },
  {
    path:'/help',
    name:'help',
    component:Help
  },
  {
    path:'/transfermoney',
    name:'transfermoney',
    component:TransferMoney
  }
  
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router
