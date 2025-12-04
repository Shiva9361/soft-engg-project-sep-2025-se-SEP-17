import subprocess
import json
import time
import os

BASE_URL = "http://127.0.0.1:8000"

def run_curl(command):
    print(f"Running: {command}")
    # Add -i to include headers (and status code) in output, but parsing JSON becomes harder.
    # Instead, use -w "%{http_code}" to get status code at the end.
    # But for simplicity, let's just rely on what we have and maybe print raw output if JSON fails.
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return None
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        print(f"Output (Non-JSON): {result.stdout}")
        return result.stdout

def get_base64_image():
    if os.path.exists("cheque_base64.txt"):
        with open("cheque_base64.txt", "r") as f:
            return f.read().strip()
    # Fallback if file doesn't exist (shouldn't happen if previous steps worked)
    return "placeholder_base64"

def main():
    print("--- Starting Cheque Workflow Verification ---")
    
    # 1. Login as Customer
    print("\n1. Logging in as Customer...")
    login_payload = json.dumps({"email": "david.miller10@bank.com", "password": "testpass123!"})
    cmd = f"curl -X POST {BASE_URL}/users/auth/login -H \"Content-Type: application/json\" -d {json.dumps(login_payload)}"
    # Note: On Windows cmd, inner quotes for JSON need escaping. Using python to send request might be easier but user asked for curl.
    # Let's try to construct the curl command carefully for Windows.
    # Actually, using python requests is much safer for cross-platform compatibility in this environment. 
    # But the user EXPLICITLY asked for "using curl".
    # I will use python to execute curl, but I'll format the curl command to be Windows friendly (escaping quotes).
    
    # Windows quoting is tricky. I'll use a slightly different approach: write payload to file and use -d @file
    with open("login_customer.json", "w") as f:
        f.write(login_payload)
    
    cmd_login_cust = f"curl -s -X POST {BASE_URL}/auth/login -H \"Content-Type: application/json\" -d @login_customer.json"
    print(f"Executing: {cmd_login_cust}")
    cust_auth = run_curl(cmd_login_cust)
    print(f"Raw Login Response: {cust_auth}")
    
    if not cust_auth or "access_token" not in cust_auth:
        print("Failed to login as customer")
        return

    cust_token = cust_auth["access_token"]
    print("Customer logged in.")

    # 2. Submit Cheque Request
    print("\n2. Submitting Cheque Request...")
    base64_img = get_base64_image()
    cheque_payload = json.dumps({
        "amount": 5000.00,
        "account_number": "123456789",
        "cheque_image_base64": base64_img
    })
    with open("cheque_request.json", "w") as f:
        f.write(cheque_payload)

    cmd_submit = f"curl -s -X POST {BASE_URL}/cheque/submit -H \"Authorization: Bearer {cust_token}\" -H \"Content-Type: application/json\" -d @cheque_request.json"
    submit_resp = run_curl(cmd_submit)
    print("Submission response:", submit_resp)

    # 3. Login as Employee
    print("\n3. Logging in as Employee...")
    login_emp_payload = json.dumps({"email": "elizabeth.wise5@bank.com", "password": "testpass123!"})
    with open("login_employee.json", "w") as f:
        f.write(login_emp_payload)
    
    cmd_login_emp = f"curl -s -X POST {BASE_URL}/auth/login -H \"Content-Type: application/json\" -d @login_employee.json"
    emp_auth = run_curl(cmd_login_emp)
    
    if not emp_auth or "access_token" not in emp_auth:
        print("Failed to login as employee")
        return

    emp_token = emp_auth["access_token"]
    print("Employee logged in.")

    # 4. List Pending Requests
    print("\n4. Listing Pending Requests...")
    cmd_list = f"curl -s -X GET {BASE_URL}/cheque/requests -H \"Authorization: Bearer {emp_token}\""
    list_resp = run_curl(cmd_list)
    
    target_request_id = None
    if isinstance(list_resp, list):
        print(f"Found {len(list_resp)} pending requests.")
        if len(list_resp) > 0:
            # Find the one we just created (assuming it's the last one or matching amount)
            target_request_id = list_resp[-1]['id']
            print(f"Targeting Request ID: {target_request_id}")
    else:
        print("Failed to list requests or unexpected format:", list_resp)

    # 5. Approve Request
    if target_request_id:
        print(f"\n5. Approving Request {target_request_id}...")
        cmd_approve = f"curl -s -X PUT {BASE_URL}/cheque/requests/{target_request_id}/approve -H \"Authorization: Bearer {emp_token}\""
        approve_resp = run_curl(cmd_approve)
        print("Approval response:", approve_resp)
        
        # Verify status
        if approve_resp and approve_resp.get("status") == "APPROVED":
            print("\nSUCCESS: Cheque request approved successfully!")
        else:
            print("\nFAILURE: Cheque request not approved.")
    else:
        print("\nFAILURE: Could not find request to approve.")

if __name__ == "__main__":
    main()
