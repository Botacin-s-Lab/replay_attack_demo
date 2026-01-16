"""
SECURE SERVER - Demonstrates Replay Attack Prevention
This server implements timestamp and nonce-based protection.
"""
from flask import Flask, request, jsonify
import secrets
import time
import hashlib

app = Flask(__name__)

# Store user credentials
users = {
    "alice": "password123",
    "bob": "secret456"
}

# Active tokens with metadata
active_tokens = {}

# Account balances
balances = {
    "alice": 1000.0,
    "bob": 500.0
}

# Transaction log
transactions = []

# Used nonces to prevent replay (with cleanup)
used_nonces = {}
NONCE_EXPIRY = 300  # 5 minutes

# Token expiry time
TOKEN_EXPIRY = 600  # 10 minutes


def cleanup_old_nonces():
    """Remove expired nonces"""
    current_time = time.time()
    expired = [nonce for nonce, timestamp in used_nonces.items() 
               if current_time - timestamp > NONCE_EXPIRY]
    for nonce in expired:
        del used_nonces[nonce]


@app.route('/login', methods=['POST'])
def login():
    """Login endpoint - generates a token with expiry"""
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if username in users and users[username] == password:
        # Generate a token with metadata
        token = secrets.token_hex(16)
        active_tokens[token] = {
            "username": username,
            "created_at": time.time()
        }
        
        print(f"[SECURE SERVER] User '{username}' logged in. Token: {token}")
        return jsonify({
            "success": True,
            "token": token,
            "message": f"Welcome {username}!",
            "expires_in": TOKEN_EXPIRY
        })
    
    return jsonify({"success": False, "message": "Invalid credentials"}), 401


def verify_token(token):
    """Verify token is valid and not expired"""
    if not token or token not in active_tokens:
        return None, "Invalid token"
    
    token_data = active_tokens[token]
    token_age = time.time() - token_data["created_at"]
    
    if token_age > TOKEN_EXPIRY:
        del active_tokens[token]
        return None, "Token expired"
    
    return token_data["username"], None


@app.route('/balance', methods=['GET'])
def get_balance():
    """Get account balance - requires authentication"""
    token = request.headers.get('Authorization')
    username, error = verify_token(token)
    
    if error:
        return jsonify({"success": False, "message": error}), 401
    
    balance = balances.get(username, 0)
    print(f"[SECURE SERVER] Balance check by '{username}': ${balance}")
    
    return jsonify({
        "success": True,
        "username": username,
        "balance": balance
    })


@app.route('/transfer', methods=['POST'])
def transfer():
    """Transfer money - PROTECTED against replay attacks using nonce and timestamp"""
    token = request.headers.get('Authorization')
    username, error = verify_token(token)
    
    if error:
        return jsonify({"success": False, "message": error}), 401
    
    data = request.json
    to_user = data.get('to')
    amount = data.get('amount', 0)
    nonce = data.get('nonce')
    timestamp = data.get('timestamp', 0)
    
    # SECURITY CHECK 1: Require nonce
    if not nonce:
        return jsonify({"success": False, "message": "Nonce required"}), 400
    
    # SECURITY CHECK 2: Check if nonce was already used
    cleanup_old_nonces()
    if nonce in used_nonces:
        print(f"[SECURE SERVER] 🛡️  REPLAY ATTACK BLOCKED: Duplicate nonce detected!")
        return jsonify({
            "success": False,
            "message": "Replay attack detected: Nonce already used"
        }), 400
    
    # SECURITY CHECK 3: Verify timestamp is recent (within 60 seconds)
    current_time = time.time()
    time_diff = abs(current_time - timestamp)
    
    if time_diff > 60:
        print(f"[SECURE SERVER] 🛡️  REPLAY ATTACK BLOCKED: Timestamp too old ({time_diff:.1f}s)")
        return jsonify({
            "success": False,
            "message": f"Replay attack detected: Request timestamp too old ({time_diff:.1f}s)"
        }), 400
    
    # Validate transfer
    if to_user not in users:
        return jsonify({"success": False, "message": "Recipient not found"}), 400
    
    if amount <= 0:
        return jsonify({"success": False, "message": "Invalid amount"}), 400
    
    if balances[username] < amount:
        return jsonify({"success": False, "message": "Insufficient funds"}), 400
    
    # Mark nonce as used BEFORE executing transfer
    used_nonces[nonce] = current_time
    
    # Execute transfer
    balances[username] -= amount
    balances[to_user] += amount
    
    transaction = {
        "from": username,
        "to": to_user,
        "amount": amount,
        "timestamp": current_time,
        "nonce": nonce
    }
    transactions.append(transaction)
    
    print(f"[SECURE SERVER] ✅ LEGITIMATE TRANSFER: {username} -> {to_user}: ${amount}")
    print(f"[SECURE SERVER] New balance for {username}: ${balances[username]}")
    
    return jsonify({
        "success": True,
        "message": f"Transferred ${amount} to {to_user}",
        "new_balance": balances[username]
    })


@app.route('/transactions', methods=['GET'])
def get_transactions():
    """Get all transactions"""
    token = request.headers.get('Authorization')
    username, error = verify_token(token)
    
    if error:
        return jsonify({"success": False, "message": error}), 401
    
    return jsonify({
        "success": True,
        "transactions": transactions
    })


@app.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint"""
    token = request.headers.get('Authorization')
    
    if token in active_tokens:
        username = active_tokens[token]["username"]
        del active_tokens[token]
        print(f"[SECURE SERVER] User '{username}' logged out")
        return jsonify({"success": True, "message": "Logged out successfully"})
    
    return jsonify({"success": False, "message": "Invalid token"}), 401


def run_server(port=5001):
    """Run the secure server"""
    print(f"\n{'='*60}")
    print("SECURE SERVER STARTING (Replay Protection Enabled)")
    print(f"{'='*60}")
    print(f"Listening on http://localhost:{port}")
    print("🛡️  Protection: Timestamp validation + Nonce tracking")
    print(f"{'='*60}\n")
    
    app.run(port=port, debug=False, use_reloader=False)


if __name__ == '__main__':
    run_server()
