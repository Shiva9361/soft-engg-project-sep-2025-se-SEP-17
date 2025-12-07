<template>
  <div class="min-vh-100 bg-light">
    <div class="container-fluid py-4">
      <div class="modern-card p-4">
        <HeaderComponent user-name="John Doe" user-role="Customer" />

        <div class="row g-4 mt-2">
          <SidebarComponent current-page="Branch Map" user-type="customer" />

          <main class="col-lg-9">
            <!-- Page Header -->
            <div class="page-header modern-card p-4 mb-4">
              <div class="row align-items-center">
                <div class="col-md-8">
                  <h2 class="fw-bold text-dark mb-2">
                    Branch Locator <span class="badge bg-success fs-6">Live Updates</span>
                  </h2>
                  <p class="text-muted mb-0">
                    Find nearby branches with real-time waiting times and AI suggestions
                  </p>
                </div>
                <div class="col-md-4 text-end">
                  <div class="stats-card bg-gradient-success text-white rounded-3 p-3 d-inline-block">
                    <small class="opacity-75">Nearest Branch</small>
                    <h4 class="fw-bold mb-0">{{ nearestDistance }} km</h4>
                  </div>
                </div>
              </div>
            </div>

            <div class="row g-4">
              <!-- Interactive Map -->
              <div class="col-lg-8">
                <div class="modern-card p-4 h-100">
                  <div class="d-flex justify-content-between align-items-center mb-4">
                    <h5 class="fw-bold text-dark mb-0">SmartBank Branches</h5>
                    <button class="btn btn-outline-primary btn-sm" @click="useMyLocation">
                      <i class="bi bi-geo-alt me-1"></i> Use My Location
                    </button>
                  </div>

                  <div id="map" class="map-container"></div>

                  <!-- Branch List -->
                  <div class="branch-details mt-4">
                    <h6 class="fw-bold text-dark mb-3">Branch Information</h6>
                    <div class="row g-3">
                      <div v-if="branches.length === 0" class="col-12">
                        <div class="info-card p-3 rounded-3 border text-center text-muted">
                          No branches found nearby.
                        </div>
                      </div>
                      <div class="col-md-6" v-for="branch in branches" :key="branch.branchId" v-else>
                        <div
                          class="info-card p-3 rounded-3 border cursor-pointer"
                          @click="selectBranch(branch)"
                          :class="{ 'border-primary': nearestBranch?.branchId === branch.branchId }"
                        >
                          <div class="fw-semibold text-dark">{{ branch.branchName }}</div>
                          <small class="text-muted">
                            {{ branch.branch_distance.toFixed(2) }} km away
                          </small>
                          <div v-if="branch.currentCrowd" class="text-muted">
                            Crowd: {{ branch.currentCrowd?.crowdLevel }}
                          </div>
                          <small class="text-primary">Click to view details</small>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- AI & Branch Details -->
              <div class="col-lg-4">
                <div class="modern-card p-4 h-100">

                  <!-- AI Suggestions -->
                  <div class="d-flex align-items-center gap-3 mb-4">
                    <h5 class="fw-bold text-dark mb-0">AI Suggestions</h5>
                  </div>

                  <div class="suggestions-list">
                    <div class="suggestion-item p-3 border-bottom" v-if="nearestBranch">
                      <strong>Nearest Branch:</strong>
                      <br />
                      {{ nearestBranch?.branchName || '...' }} — {{ nearestDistance }} km away
                    </div>

                    <div class="suggestion-item p-3 border-bottom" v-if="optimalTime">
                      <strong>Next Best Time:</strong>
                      <br />
                      {{ optimalTime }}
                    </div>

                    <div v-if="nearestBranch?.currentCrowd" class="suggestion-item p-3 border-bottom d-flex align-items-center gap-2">
                      <strong>Crowd Level:</strong>
                      <span class="d-flex align-items-center gap-1">
                        <span 
                          :style="{
                            display: 'inline-block',
                            width: '10px',
                            height: '10px',
                            borderRadius: '50%',
                            backgroundColor: crowdDotColor(nearestBranch.currentCrowd.crowdLevel)
                          }"
                        ></span>
                        <span>{{ nearestBranch.currentCrowd.crowdLevel }}</span>
                      </span>
                    </div>
                  </div>

                  <!-- SELECTED BRANCH DETAILS -->
                  <div v-if="branchDetails" class="modern-card p-3 mt-4">
                    <h5 class="fw-bold text-dark mb-2">
                      <i class="bi bi-bank2 text-primary me-2"></i>
                      {{ branchDetails.branchName }}
                    </h5>

                    <p class="text-muted mb-1">
                      <i class="bi bi-geo-alt-fill text-danger me-2"></i>
                      {{ branchDetails.address }}
                    </p>

                    <p class="text-muted mb-1">
                      <i class="bi bi-telephone-fill text-success me-2"></i>
                      {{ branchDetails.contactNumber || 'Not available' }}
                    </p>

                    <!-- Working hours per day (fixed) -->
                    <div class="text-muted mb-2" v-if="branchDetails.workingHours">
                      <i class="bi bi-clock-history text-warning me-2"></i>
                      Working Hours:
                      <ul class="mb-0">
                        <li v-for="(hours, day) in branchDetails.workingHours" :key="day">
                          {{ day }}: {{ hours }}
                        </li>
                      </ul>
                    </div>

                    <strong>Services:</strong>
                    <ul class="mt-2">
                      <li v-for="srv in branchDetails.services || []" :key="srv">{{ srv }}</li>
                    </ul>
                  </div>

                  <!-- Quick Actions -->
                  <div class="quick-actions mt-4">
                    <button class="btn btn-outline-primary w-100" :disabled="!branchDetails">
                      <i class="bi bi-calendar-check me-2"></i> Book Appointment
                    </button>
                    <button class="btn btn-outline-success w-100 mt-2"
                        :disabled="!branchDetails?.contactNumber">
                      <i class="bi bi-telephone me-2"></i>
                      Call {{ branchDetails?.contactNumber || '' }}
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
import HeaderComponent from '@/components/HeaderComponent.vue'
import SidebarComponent from '@/components/SidebarComponent.vue'
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'


delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
})

export default {
  name: 'BranchMap',
  components: { HeaderComponent, SidebarComponent },

  data() {
    return {
      branches: [],
      map: null,
      markers: [],
      userLat: 30.7,
      userLon: 76.76,
      nearestBranch: {},
      nearestDistance: '-',
      optimalTime: '-',
      branchDetails: null,
    }
  },

  mounted() {
    this.initMap()
  },

  methods: {
    haversineDistance(lat1, lon1, lat2, lon2) {
      const toRad = deg => (deg * Math.PI) / 180
      const R = 6371
      const dLat = toRad(lat2 - lat1)
      const dLon = toRad(lon2 - lon1)
      const a =
        Math.sin(dLat / 2) ** 2 +
        Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2
      return R * (2 * Math.asin(Math.sqrt(a)))
    },

    formatAMPM(timeStr) {
      if (!timeStr) return '-'
      const [hourStr, minuteStr] = timeStr.split(':')
      let hour = parseInt(hourStr)
      const minute = minuteStr
      const ampm = hour >= 12 ? 'PM' : 'AM'
      hour = hour % 12
      if (hour === 0) hour = 12
      return `${hour}:${minute} ${ampm}`
    },

    crowdDotColor(level) {
      if (!level) return '#6c757d'
      switch (level.toUpperCase()) {
        case 'LOW': return '#28a745'
        case 'MODERATE': return '#ffc107'
        case 'HIGH': return '#dc3545'
        default: return '#6c757d'
      }
    },

    initMap() {
      if (!L) return
      this.map = L.map('map').setView([this.userLat, this.userLon], 6)
      L.tileLayer(
        'https://maps.geoapify.com/v1/tile/osm-bright/{z}/{x}/{y}.png?apiKey=c6b87a73119f41c0a02210805a3f41af'
      ).addTo(this.map)

      this.fetchBranches()
    },

    async fetchBranches() {
      try {
        const token = localStorage.getItem('access_token')
        const res = await fetch(
          `http://127.0.0.1:8000/branches/nearby?lat=${this.userLat}&lon=${this.userLon}&radius=50`,
          { headers: { Authorization: `Bearer ${token}` } }
        )
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        this.branches = data.filter(b => b.latitude && b.longitude)

        this.markers.forEach(m => this.map.removeLayer(m))
        this.markers = []

        this.branches.forEach(branch => {
          branch.branch_distance = this.haversineDistance(
            this.userLat, this.userLon, branch.latitude, branch.longitude
          )
          const marker = L.marker([branch.latitude, branch.longitude])
          marker.addTo(this.map)
          this.markers.push(marker)
        })

        if (this.markers.length > 0) {
          const group = new L.featureGroup(this.markers)
          this.map.fitBounds(group.getBounds().pad(0.2))
        }

        const recommended = this.branches.find(b => b.isRecommended) || this.branches[0]
        if (recommended) this.selectBranch(recommended)

      } catch (e) {
        console.error('Error fetching branches:', e)
      }
    },

    async selectBranch(branch) {
      this.nearestBranch = branch
      this.nearestDistance = branch.branch_distance?.toFixed(2) || '-'
      const token = localStorage.getItem('access_token')

      try {
        const res = await fetch(`http://127.0.0.1:8000/branches/${branch.branchId}`, {
          headers: { Authorization: `Bearer ${token}` },
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        this.branchDetails = await res.json()
      } catch (e) {
        console.error('Branch details error:', e)
      }

      try {
        const res2 = await fetch(
          `http://127.0.0.1:8000/branches/${branch.branchId}/optimal-time`,
          { headers: { Authorization: `Bearer ${token}` } }
        )
        if (!res2.ok) throw new Error(`HTTP ${res2.status}`)
        const opt = await res2.json()

        if (opt.start_time && opt.end_time) {
          this.optimalTime =
            `${this.formatAMPM(opt.start_time)} – ${this.formatAMPM(opt.end_time)}, ` +
            `Wait: ${opt.predicted_wait_minutes} min`
        } else {
          this.optimalTime = 'Not available'
        }
      } catch (e) {
        console.error('Optimal time error:', e)
        this.optimalTime = 'Not available'
      }
    },

    useMyLocation() {
      navigator.geolocation?.getCurrentPosition(
        pos => {
          this.userLat = pos.coords.latitude
          this.userLon = pos.coords.longitude
          this.map.setView([this.userLat, this.userLon], 10)
          this.fetchBranches()
        },
        err => console.error('Geolocation error:', err)
      )
    },
  },
}
</script>

<style scoped>
.map-container {
  min-height: 400px;
  background: #cbd5e1;
}
.cursor-pointer {
  cursor: pointer;
}
.border-primary {
  border: 2px solid #0d6efd !important;
}
</style>
