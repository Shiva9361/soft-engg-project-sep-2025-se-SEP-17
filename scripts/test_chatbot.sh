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

# --- 3. Create Chat Session ---
info "Creating a new chat session..."
SESSION_RESPONSE=$(curl -s -X POST "$BASE_URL/chatbot/session" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

SESSION_ID=$(echo "$SESSION_RESPONSE" | jq -r '.sessionId')

if [ -z "$SESSION_ID" ] || [ "$SESSION_ID" == "null" ]; then
    fail "Failed to create chat session. Response: $SESSION_RESPONSE"
fi
success "Chat session created with ID: $SESSION_ID"

# --- 4. Send a Message ---
info "Sending a message to the chat session..."
MESSAGE="Hello, I would like to how the bny bank stock is doing ."
SEND_MESSAGE_RESPONSE=$(curl -s -X POST "$BASE_URL/chatbot/message" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ACCESS_TOKEN" \
    -d "{\"sessionId\": \"$SESSION_ID\", \"message\": \"$MESSAGE\"}")

BOT_RESPONSE=$(echo "$SEND_MESSAGE_RESPONSE" | jq -r '.content')

if [ -z "$BOT_RESPONSE" ] || [ "$BOT_RESPONSE" == "null" ]; then
    fail "Failed to send message or get a bot response. Response: $SEND_MESSAGE_RESPONSE"
fi
success "Got a response from the bot: $BOT_RESPONSE"

# --- 5. Get Chat History ---
info "Fetching chat history..."
HISTORY_RESPONSE=$(curl -s -X GET "$BASE_URL/chatbot/session/$SESSION_ID/history" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

MESSAGE_COUNT=$(echo "$HISTORY_RESPONSE" | jq '.total')

if [ -z "$MESSAGE_COUNT" ] || [ "$MESSAGE_COUNT" -lt 2 ]; then
    fail "Failed to get chat history or history is incomplete. Response: $HISTORY_RESPONSE"
fi
success "Chat history retrieved with $MESSAGE_COUNT messages."

# --- 6. End Chat Session ---
info "Ending the chat session..."
END_SESSION_RESPONSE=$(curl -s -X POST "$BASE_URL/chatbot/session/$SESSION_ID/end" \
    -H "Authorization: Bearer $ACCESS_TOKEN")

IS_ACTIVE=$(echo "$END_SESSION_RESPONSE" | jq '.isActive')

if [ "$IS_ACTIVE" == "true" ]; then
    fail "Failed to end the chat session. Response: $END_SESSION_RESPONSE"
fi
success "Chat session ended successfully."

info "All chatbot API tests passed!"
