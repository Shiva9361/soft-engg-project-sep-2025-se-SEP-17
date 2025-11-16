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

# --- 2. Test Cheque Validation (Valid Scenario) ---
info "Testing cheque validation with a valid cheque..."
VALID_CHEQUE_IMAGE="valid_cheque_base64_string" # Placeholder for a valid base64 image
VALID_ACCOUNT_NUMBER="1234567890"
VALID_AMOUNT=100.50

VALID_PAYLOAD=$(jq -n \
                  --arg img "$VALID_CHEQUE_IMAGE" \
                  --arg acc "$VALID_ACCOUNT_NUMBER" \
                  --argjson amt "$VALID_AMOUNT" \
                  '{cheque_image_base64: $img, account_number: $acc, amount: $amt}')

VALID_RESPONSE=$(curl -s -X POST "$BASE_URL/cheque/validate" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ACCESS_TOKEN" \
    -d "$VALID_PAYLOAD")

IS_VALID=$(echo "$VALID_RESPONSE" | jq -r '.is_valid')
MESSAGE=$(echo "$VALID_RESPONSE" | jq -r '.message')

if [ "$IS_VALID" == "true" ] && [[ "$MESSAGE" == *"Mock validation successful."* ]]; then
    success "Valid cheque validation test passed. Message: $MESSAGE"
else
    fail "Valid cheque validation test failed. Response: $VALID_RESPONSE"
fi

# --- 3. Test Cheque Validation (Invalid Scenario - 'invalid' keyword in image) ---
info "Testing cheque validation with an invalid cheque (keyword 'invalid')..."
INVALID_CHEQUE_IMAGE="this_is_an_invalid_cheque_base64_string" # Triggers mock invalid logic
INVALID_ACCOUNT_NUMBER="0987654321"
INVALID_AMOUNT=500.00

INVALID_PAYLOAD=$(jq -n \
                  --arg img "$INVALID_CHEQUE_IMAGE" \
                  --arg acc "$INVALID_ACCOUNT_NUMBER" \
                  --argjson amt "$INVALID_AMOUNT" \
                  '{cheque_image_base64: $img, account_number: $acc, amount: $amt}')

INVALID_RESPONSE=$(curl -s -X POST "$BASE_URL/cheque/validate" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ACCESS_TOKEN" \
    -d "$INVALID_PAYLOAD")

IS_VALID_INVALID=$(echo "$INVALID_RESPONSE" | jq -r '.is_valid')
MESSAGE_INVALID=$(echo "$INVALID_RESPONSE" | jq -r '.message')

if [ "$IS_VALID_INVALID" == "false" ] && [[ "$MESSAGE_INVALID" == *"Mock validation failed: Cheque image marked as 'invalid'."* ]]; then
    success "Invalid cheque validation test (keyword 'invalid') passed. Message: $MESSAGE_INVALID"
else
    fail "Invalid cheque validation test (keyword 'invalid') failed. Response: $INVALID_RESPONSE"
fi

# --- 4. Test Cheque Validation (Invalid Scenario - zero amount) ---
info "Testing cheque validation with an invalid cheque (zero amount)..."
ZERO_AMOUNT_CHEQUE_IMAGE="some_base64_string"
ZERO_AMOUNT_ACCOUNT_NUMBER="1122334455"
ZERO_AMOUNT=0.00

ZERO_AMOUNT_PAYLOAD=$(jq -n \
                  --arg img "$ZERO_AMOUNT_CHEQUE_IMAGE" \
                  --arg acc "$ZERO_AMOUNT_ACCOUNT_NUMBER" \
                  --argjson amt "$ZERO_AMOUNT" \
                  '{cheque_image_base64: $img, account_number: $acc, amount: $amt}')

ZERO_AMOUNT_RESPONSE=$(curl -s -X POST "$BASE_URL/cheque/validate" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ACCESS_TOKEN" \
    -d "$ZERO_AMOUNT_PAYLOAD")

IS_VALID_ZERO_AMOUNT=$(echo "$ZERO_AMOUNT_RESPONSE" | jq -r '.is_valid')
MESSAGE_ZERO_AMOUNT=$(echo "$ZERO_AMOUNT_RESPONSE" | jq -r '.message')

if [ "$IS_VALID_ZERO_AMOUNT" == "false" ] && [[ "$MESSAGE_ZERO_AMOUNT" == *"Mock validation failed: Amount must be positive."* ]]; then
    success "Invalid cheque validation test (zero amount) passed. Message: $MESSAGE_ZERO_AMOUNT"
else
    fail "Invalid cheque validation test (zero amount) failed. Response: $ZERO_AMOUNT_RESPONSE"
fi

# --- 5. Test Cheque Validation (Invalid Scenario - invalid account number) ---
info "Testing cheque validation with an invalid cheque (invalid account number)..."
INVALID_ACC_CHEQUE_IMAGE="some_base64_string"
INVALID_ACC_NUMBER="123" # Invalid length
INVALID_ACC_AMOUNT=200.00

INVALID_ACC_PAYLOAD=$(jq -n \
                  --arg img "$INVALID_ACC_CHEQUE_IMAGE" \
                  --arg acc "$INVALID_ACC_NUMBER" \
                  --argjson amt "$INVALID_ACC_AMOUNT" \
                  '{cheque_image_base64: $img, account_number: $acc, amount: $amt}')

INVALID_ACC_RESPONSE=$(curl -s -X POST "$BASE_URL/cheque/validate" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ACCESS_TOKEN" \
    -d "$INVALID_ACC_PAYLOAD")

IS_VALID_INVALID_ACC=$(echo "$INVALID_ACC_RESPONSE" | jq -r '.is_valid')
MESSAGE_INVALID_ACC=$(echo "$INVALID_ACC_RESPONSE" | jq -r '.message')

if [ "$IS_VALID_INVALID_ACC" == "false" ] && [[ "$MESSAGE_INVALID_ACC" == *"Mock validation failed: Account number must be a 10-digit number."* ]]; then
    success "Invalid cheque validation test (invalid account number) passed. Message: $MESSAGE_INVALID_ACC"
else
    fail "Invalid cheque validation test (invalid account number) failed. Response: $INVALID_ACC_RESPONSE"
fi


info "All Cheque Service API tests passed!"
