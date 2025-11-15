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
TEST_BRANCH_ID=1
TEST_LAT=34.052235
TEST_LON=-118.243683
TEST_RADIUS=5000 # 5 km

# --- User created so do not uncomment ---
# info "Creating a new user..."
# CREATE_USER_RESPONSE=$(curl -s -X POST "$BASE_URL/users" \
#     -H "Content-Type: application/json" \
#     -d "{\"username\": \"$NEW_USER_USERNAME\", \"email\": \"$NEW_USER_EMAIL\", \"password\": \"$NEW_USER_PASSWORD\"}")

# # Check if user creation was successful (adjust based on your API's response)
# if echo "$CREATE_USER_RESPONSE" | jq -e '.userId' > /dev/null; then
#     success "Successfully created new user with email: $NEW_USER_EMAIL"
# else
#     # Handle case where user might already exist
#     if echo "$CREATE_USER_RESPONSE" | grep -q "User with this email already exists"; then
#         info "User already exists, proceeding with login."
#     else
#         fail "Failed to create new user. Response: $CREATE_USER_RESPONSE"
#     fi
# fi


# --- 2. Login and Get Token ---
info "Attempting to log in as $NEW_USER_EMAIL..."
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"email\": \"$NEW_USER_EMAIL\", \"password\": \"$NEW_USER_PASSWORD\"}")

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token')

if [ -z "$ACCESS_TOKEN" ] || [ "$ACCESS_TOKEN" == "null" ]; then
    fail "Failed to get access token. Response: $LOGIN_RESPONSE"
fi
success "Successfully logged in and got access token."

# # --- Get User ID ---
# info "Fetching user ID..."
# USER_INFO_RESPONSE=$(curl -s -X GET "$BASE_URL/users/me" \
#     -H "Authorization: Bearer $ACCESS_TOKEN")

# USER_ID=$(echo "$USER_INFO_RESPONSE" | jq -r '.userId')

# if [ -z "$USER_ID" ] || [ "$USER_ID" == "null" ]; then
#     fail "Failed to get user ID. Response: $USER_INFO_RESPONSE"
# fi
# success "Successfully fetched user ID: $USER_ID"

# --- 3. Get Branch Details ---
# info "Fetching branch details for branch ID $TEST_BRANCH_ID..."
# BRANCH_DETAILS_RESPONSE=$(curl -s -X GET "$BASE_URL/branchs/$TEST_BRANCH_ID" \
#     -H "Authorization: Bearer $ACCESS_TOKEN")

# if ! echo "$BRANCH_DETAILS_RESPONSE" | jq -e '.branchId' > /dev/null; then
#     fail "Failed to get branch details. Response: $BRANCH_DETAILS_RESPONSE"
# fi
# success "Successfully fetched branch details."

# --- 4. Get Nearby Branches ---
info "Fetching nearby branches for lat=$TEST_LAT, lon=$TEST_LON, radius=$TEST_RADIUS..."
NEARBY_BRANCHES_RESPONSE=$(curl -s -X GET "$BASE_URL/branchs/nearby?lat=$TEST_LAT&lon=$TEST_LON&radius=$TEST_RADIUS" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

if ! echo "$NEARBY_BRANCHES_RESPONSE" | jq -e '.[0].branchId' > /dev/null; then
    info "No nearby branches found or failed to parse response. This might be expected if no branches are seeded in the area."
else
    success "Successfully fetched nearby branches."
fi

# --- 5. Predict Crowd Level ---
info "Predicting crowd level for branch ID $TEST_BRANCH_ID..."
PREDICT_CROWD_RESPONSE=$(curl -s -X GET "$BASE_URL/branchs/$TEST_BRANCH_ID/crowd-level" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

if ! echo "$PREDICT_CROWD_RESPONSE" | jq -e '.crowdLevel' > /dev/null; then
    fail "Failed to predict crowd level. Response: $PREDICT_CROWD_RESPONSE"
fi
success "Successfully predicted crowd level."

# --- 6. Get Optimal Visit Time ---
info "Getting optimal visit time for branch ID $TEST_BRANCH_ID..."
OPTIMAL_TIME_RESPONSE=$(curl -s -X GET "$BASE_URL/branchs/$TEST_BRANCH_ID/optimal-time?date=$(date +%Y-%m-%d)" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

if ! echo "$OPTIMAL_TIME_RESPONSE" | jq -e '.startTime' > /dev/null; then
    fail "Failed to get optimal visit time. Response: $OPTIMAL_TIME_RESPONSE"
fi
success "Successfully retrieved optimal visit time."

info "All branch service API tests passed!"
