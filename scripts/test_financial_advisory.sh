#!/bin/bash

# Exit on error
set -e

# --- Helper Functions ---
info() {
    echo "[INFO] $1"
}

success() {
    echo "[SUCCESS] $1 "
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


# # --- 3. Get Personalized Tips ---
# info "Fetching personalized financial tips..."
# TIPS_RESPONSE=$(curl -s -X GET "$BASE_URL/financial-advisory/tips" \
#     -H "Authorization: Bearer $ACCESS_TOKEN")

# if ! echo "$TIPS_RESPONSE" | jq -e '.tips' > /dev/null; then
#     fail "Failed to get personalized tips. Response: $TIPS_RESPONSE"
# fi
# success "Successfully fetched personalized tips. $TIPS_RESPONSE"

# --- 4. Analyze Spending ---
info "Analyzing spending patterns..."
START_DATE=$(date -d "30 days ago" +%Y-%m-%d)
END_DATE=$(date +%Y-%m-%d)
SPENDING_ANALYSIS_RESPONSE=$(curl -s -X POST "$BASE_URL/financial-advisory/spending-analysis" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ACCESS_TOKEN" \
    -d "{ \"startDate\": \"$START_DATE\", \"endDate\": \"$END_DATE\"}")

if ! echo "$SPENDING_ANALYSIS_RESPONSE" | jq -e '.totalSpent' > /dev/null; then
    fail "Failed to analyze spending. Response: $SPENDING_ANALYSIS_RESPONSE"
fi
success "Successfully analyzed spending patterns. $SPENDING_ANALYSIS_RESPONSE"

# --- 5. Get Saving Suggestions ---
info "Fetching saving suggestions..."
SAVINGS_RESPONSE=$(curl -s -X GET "$BASE_URL/financial-advisory/savings" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

if ! echo "$SAVINGS_RESPONSE" | jq -e '.suggestions' > /dev/null; then
    fail "Failed to get saving suggestions. Response: $SAVINGS_RESPONSE"
fi
success "Successfully fetched saving suggestions. $SAVINGS_RESPONSE"

# --- 6. Get Investment Recommendations ---
info "Fetching investment recommendations..."
INVESTMENT_RESPONSE=$(curl -s -X GET "$BASE_URL/financial-advisory/investment-recommendations?riskProfile=moderate" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

if ! echo "$INVESTMENT_RESPONSE" | jq -e '.recommendations' > /dev/null; then
    fail "Failed to get investment recommendations. Response: $INVESTMENT_RESPONSE"
fi
success "Successfully fetched investment recommendations."

info "All financial advisory API tests passed! $INVESTMENT_RESPONSE"