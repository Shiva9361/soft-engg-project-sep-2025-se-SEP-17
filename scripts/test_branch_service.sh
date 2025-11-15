#!/bin/bash

# Exit on error
set -e

# --- Helper Functions ---
info() {
    echo "[INFO] $1"
}

success() {
    echo "[SUCCESS] $1"
}

fail() {
    echo "[FAIL] $1"
    exit 1
}

# --- Configuration ---
BASE_URL="http://localhost:8000"
NEW_USER_EMAIL="testuser@bank.com"
NEW_USER_PASSWORD="TestPassword@123!"
NEW_USER_USERNAME="testuser"

# --- 1. Login and Get Token ---
info "Attempting to log in as $NEW_USER_EMAIL..."
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"email\": \"$NEW_USER_EMAIL\", \"password\": \"$NEW_USER_PASSWORD\"}")

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token')

if [ -z "$ACCESS_TOKEN" ] || [ "$ACCESS_TOKEN" == "null" ]; then
    fail "Failed to get access token. Response: $LOGIN_RESPONSE"
fi
success "Successfully logged in and got access token."

# --- 2. Test getNearbyBranches ---
info "Testing getNearbyBranches endpoint..."
LATITUDE=34.0522
LONGITUDE=-118.2437
RADIUS_KM=10

NEARBY_BRANCHES_RESPONSE=$(curl -s -X GET "$BASE_URL/branches/nearby?latitude=$LATITUDE&longitude=$LONGITUDE&radius_km=$RADIUS_KM" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

# Check if the response is a valid JSON array and not empty
if echo "$NEARBY_BRANCHES_RESPONSE" | jq -e '.[0].branchId' > /dev/null; then
    success "Successfully retrieved nearby branches."
    FIRST_BRANCH_ID=$(echo "$NEARBY_BRANCHES_RESPONSE" | jq -r '.[0].branchId')
    info "First nearby branch ID: $FIRST_BRANCH_ID"
else
    fail "Failed to retrieve nearby branches or response is empty. Response: $NEARBY_BRANCHES_RESPONSE"
fi

# --- 3. Test getOptimalVisitTime ---
info "Testing getOptimalVisitTime endpoint for branch ID: $FIRST_BRANCH_ID..."
VISIT_DATE=$(date +%Y-%m-%d) # Today's date

OPTIMAL_TIME_RESPONSE=$(curl -s -X GET "$BASE_URL/branches/$FIRST_BRANCH_ID/optimal-time?visit_date=$VISIT_DATE" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

# Check if the response is a valid JSON object with expected fields
if echo "$OPTIMAL_TIME_RESPONSE" | jq -e '.start_time and .end_time and .predicted_wait_minutes' > /dev/null; then
    success "Successfully retrieved optimal visit time."
    info "Optimal visit time: $(echo "$OPTIMAL_TIME_RESPONSE" | jq -r '.start_time') - $(echo "$OPTIMAL_TIME_RESPONSE" | jq -r '.end_time'), Predicted wait: $(echo "$OPTIMAL_TIME_RESPONSE" | jq -r '.predicted_wait_minutes') minutes."
else
    fail "Failed to retrieve optimal visit time or response is invalid. Response: $OPTIMAL_TIME_RESPONSE"
fi

info "All Branch Service API tests passed!"
