"""
VULNERABLE SERVER - For Educational Purposes Only
This server demonstrates a replay attack vulnerability.
"""
from flask import Flask, request, jsonify
import secrets
import threading
import time

app = Flask(__name__)

# Store user credentials and session tokens
users = {
    "alice": "password123",
    "bob": "secret456"
}

# Active tokens (VULNERABLE: No expiration, no nonce)
active_tokens = {}

# Account balances for demonstration
balances = {
    "alice": 1000.0,
    "bob": 500.0
}

# Transaction log
transactions = []


@app.route('/login', methods=['POST'])
def login():
    """Login endpoint - generates a simple token"""
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if username in users and users[username] == password:
        # Generate a simple token
        token = secrets.token_hex(16)
        active_tokens[token] = username
        
        print(f"[SERVER] User '{username}' logged in. Token: {token}")
        return jsonify({
            "success": True,
            "token": token,
            "message": f"Welcome {username}!"
        })
    
    return jsonify({"success": False, "message": "Invalid credentials"}), 401


@app.route('/balance', methods=['GET'])
def get_balance():
    """Get account balance - requires authentication"""
    token = request.headers.get('Authorization')
    
    if not token or token not in active_tokens:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
    
    username = active_tokens[token]
    balance = balances.get(username, 0)
    
    print(f"[SERVER] Balance check by '{username}': ${balance}")
    return jsonify({
        "success": True,
        "username": username,
        "balance": balance
    })


@app.route('/transfer', methods=['POST'])
def transfer():
    """Transfer money - VULNERABLE to replay attacks"""
    token = request.headers.get('Authorization')
    
    if not token or token not in active_tokens:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
    
    username = active_tokens[token]
    data = request.json
    
    to_user = data.get('to')
    amount = data.get('amount', 0)
    
    # Validate transfer
    if to_user not in users:
        return jsonify({"success": False, "message": "Recipient not found"}), 400
    
    if amount <= 0:
        return jsonify({"success": False, "message": "Invalid amount"}), 400
    
    if balances[username] < amount:
        return jsonify({"success": False, "message": "Insufficient funds"}), 400
    
    # Execute transfer
    balances[username] -= amount
    balances[to_user] += amount
    
    transaction = {
        "from": username,
        "to": to_user,
        "amount": amount,
        "timestamp": time.time()
    }
    transactions.append(transaction)
    
    print(f"[SERVER] ⚠️  TRANSFER: {username} -> {to_user}: ${amount}")
    print(f"[SERVER] New balance for {username}: ${balances[username]}")
    
    return jsonify({
        "success": True,
        "message": f"Transferred ${amount} to {to_user}",
        "new_balance": balances[username]
    })


@app.route('/transactions', methods=['GET'])
def get_transactions():
    """Get all transactions"""
    token = request.headers.get('Authorization')
    
    if not token or token not in active_tokens:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
    
    return jsonify({
        "success": True,
        "transactions": transactions
    })


@app.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint"""
    token = request.headers.get('Authorization')
    
    if token in active_tokens:
        username = active_tokens[token]
        del active_tokens[token]
        print(f"[SERVER] User '{username}' logged out")
        return jsonify({"success": True, "message": "Logged out successfully"})
    
    return jsonify({"success": False, "message": "Invalid token"}), 401


def run_server(port=5000):
    """Run the vulnerable server"""
    print(f"\n{'='*60}")
    print("VULNERABLE SERVER STARTING (Educational Demo)")
    print(f"{'='*60}")
    print(f"Listening on http://localhost:{port}")
    print("⚠️  WARNING: This server is intentionally vulnerable!")
    print(f"{'='*60}\n")
    
    app.run(port=port, debug=False, use_reloader=False)


if __name__ == '__main__':
    run_server()
