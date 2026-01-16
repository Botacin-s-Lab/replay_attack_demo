"""
LEGITIMATE CLIENT
Demonstrates normal authentication and operations.
"""
import requests
import time
import secrets
from typing import Optional


class BankClient:
    """Client for interacting with the banking server"""
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.username: Optional[str] = None
    
    def login(self, username: str, password: str) -> bool:
        """Login to the server"""
        try:
            response = requests.post(
                f"{self.base_url}/login",
                json={"username": username, "password": password},
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    self.token = data.get("token")
                    self.username = username
                    print(f"✅ Logged in as {username}")
                    print(f"   Token: {self.token}")
                    return True
            
            print(f"❌ Login failed: {response.json().get('message', 'Unknown error')}")
            return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def get_balance(self) -> Optional[float]:
        """Get account balance"""
        if not self.token:
            print("❌ Not logged in")
            return None
        
        try:
            response = requests.get(
                f"{self.base_url}/balance",
                headers={"Authorization": self.token},
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    balance = data.get("balance")
                    print(f"💰 Balance: ${balance}")
                    return balance
            
            print(f"❌ Failed: {response.json().get('message', 'Unknown error')}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error: {e}")
            return None
    
    def transfer(self, to_user: str, amount: float, use_security: bool = False) -> bool:
        """Transfer money to another user"""
        if not self.token:
            print("❌ Not logged in")
            return False
        
        try:
            payload = {
                "to": to_user,
                "amount": amount
            }
            
            # Add security features for secure server
            if use_security:
                payload["nonce"] = secrets.token_hex(16)
                payload["timestamp"] = time.time()
            
            response = requests.post(
                f"{self.base_url}/transfer",
                json=payload,
                headers={"Authorization": self.token},
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    print(f"✅ Transferred ${amount} to {to_user}")
                    print(f"   New balance: ${data.get('new_balance')}")
                    return True
            
            print(f"❌ Transfer failed: {response.json().get('message', 'Unknown error')}")
            return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def get_transactions(self) -> list:
        """Get transaction history"""
        if not self.token:
            print("❌ Not logged in")
            return []
        
        try:
            response = requests.get(
                f"{self.base_url}/transactions",
                headers={"Authorization": self.token},
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    return data.get("transactions", [])
            
            return []
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error: {e}")
            return []
    
    def logout(self) -> bool:
        """Logout from the server"""
        if not self.token:
            return True
        
        try:
            response = requests.post(
                f"{self.base_url}/logout",
                headers={"Authorization": self.token},
                timeout=5
            )
            
            self.token = None
            self.username = None
            
            if response.status_code == 200:
                print("✅ Logged out")
                return True
            
            return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error: {e}")
            return False


def demo_legitimate_usage(port: int = 5000):
    """Demonstrate legitimate client usage"""
    print("\n" + "="*60)
    print("LEGITIMATE CLIENT DEMO")
    print("="*60)
    
    client = BankClient(f"http://localhost:{port}")
    
    # Login as Alice
    print("\n[1] Alice logs in...")
    if not client.login("alice", "password123"):
        return
    
    time.sleep(1)
    
    # Check balance
    print("\n[2] Alice checks her balance...")
    client.get_balance()
    
    time.sleep(1)
    
    # Make a transfer
    print("\n[3] Alice transfers $100 to Bob...")
    client.transfer("bob", 100, False)
    
    time.sleep(1)
    
    # Check balance again
    print("\n[4] Alice checks her balance again...")
    client.get_balance()
    
    time.sleep(1)
    
    # Logout
    print("\n[5] Alice logs out...")
    client.logout()
    
    print("\n" + "="*60)
    print("Demo complete!")
    print("="*60 + "\n")


if __name__ == '__main__':
    demo_legitimate_usage(port=5000)
