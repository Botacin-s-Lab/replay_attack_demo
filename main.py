"""
REPLAY ATTACK DEMONSTRATION - Educational Security Demo
For CSCE Software Security Class

This interactive demo shows:
1. How replay attacks work on vulnerable systems
2. How to prevent replay attacks using timestamps and nonces
"""
import sys
import threading
import time
import os


def print_menu():
    """Display the main menu"""
    print("\n" + "="*70)
    print(" "*15 + "REPLAY ATTACK DEMONSTRATION")
    print(" "*10 + "(For Educational Purposes Only)")
    print("="*70)
    print("\nAvailable Demonstrations:")
    print("\n1. Vulnerable Server Demo")
    print("   → Shows a server vulnerable to replay attacks")
    print("   → Demonstrates successful replay attack exploitation")
    print("\n2. Secure Server Demo")
    print("   → Shows replay attack prevention using timestamps & nonces")
    print("   → Demonstrates how attacks are blocked")
    print("\n3. Side-by-Side Comparison")
    print("   → Run both vulnerable and secure servers")
    print("   → Compare the difference in security")
    print("\n4. Exit")
    print("\n" + "="*70)


def run_vulnerable_demo():
    """Run the vulnerable server demonstration"""
    print("\n" + "🔴 "*25)
    print("VULNERABLE SERVER DEMONSTRATION")
    print("🔴 "*25)
    
    print("\nStarting vulnerable server on port 5000...")
    print("This server does NOT validate timestamps or nonces.")
    
    # Import and run server in a thread
    import server
    server_thread = threading.Thread(target=server.run_server, daemon=True)
    server_thread.start()
    
    time.sleep(2)  # Wait for server to start
    
    print("\n" + "-"*70)
    print("STEP 1: Legitimate Client Usage")
    print("-"*70)
    
    from client import demo_legitimate_usage
    demo_legitimate_usage(port=5000)
    
    time.sleep(2)
    
    print("\n" + "-"*70)
    print("STEP 2: Replay Attack")
    print("-"*70)
    
    from attacker import demo_replay_attack
    demo_replay_attack(port=5000)
    
    input("\nPress Enter to return to main menu...")


def run_secure_demo():
    """Run the secure server demonstration"""
    print("\n" + "🛡️  "*25)
    print("SECURE SERVER DEMONSTRATION")
    print("🛡️  "*25)
    
    print("\nStarting secure server on port 5001...")
    print("This server validates timestamps and tracks nonces.")
    
    # Import and run secure server in a thread
    import server_secure
    server_thread = threading.Thread(target=lambda: server_secure.run_server(5001), daemon=True)
    server_thread.start()
    
    time.sleep(2)  # Wait for server to start
    
    print("\n" + "-"*70)
    print("STEP 1: Legitimate Client Usage (with security features)")
    print("-"*70)
    
    from client import BankClient
    import secrets
    
    client = BankClient("http://localhost:5001")
    
    print("\n[1] Alice logs in...")
    if client.login("alice", "password123"):
        time.sleep(1)
        
        print("\n[2] Alice checks her balance...")
        client.get_balance()
        time.sleep(1)
        
        print("\n[3] Alice makes a SECURE transfer with nonce & timestamp...")
        client.transfer("bob", 100, use_security=True)
        time.sleep(1)
        
        print("\n[4] Alice checks her balance again...")
        client.get_balance()
        time.sleep(1)
    
    print("\n" + "-"*70)
    print("STEP 2: Attempting Replay Attack on Secure Server")
    print("-"*70)
    
    from attacker import ReplayAttacker
    
    attacker = ReplayAttacker("http://localhost:5001")
    
    print("\n[Attack Phase 1] Capturing traffic...")
    if attacker.capture_traffic("alice", "password123"):
        time.sleep(1)
        
        print("\n[Attack Phase 2] Attempting replay (without nonce/timestamp)...")
        attacker.replay_attack("bob", 50)
        
        time.sleep(1)
        
        print("\n[Attack Phase 3] Attempting multiple replays...")
        attacker.multiple_replay_attacks("bob", 50, count=2)
    
    print("\n" + "="*70)
    print("RESULT: Secure server successfully blocked replay attacks! 🛡️")
    print("="*70)
    
    input("\nPress Enter to return to main menu...")


def run_comparison_demo():
    """Run both servers side by side"""
    print("\n" + "⚖️  "*25)
    print("SIDE-BY-SIDE COMPARISON")
    print("⚖️  "*25)
    
    print("\nStarting both servers...")
    print("• Vulnerable Server: http://localhost:5000")
    print("• Secure Server: http://localhost:5001")
    
    # Start both servers
    import server
    import server_secure
    
    vuln_thread = threading.Thread(target=server.run_server, daemon=True)
    secure_thread = threading.Thread(target=lambda: server_secure.run_server(5001), daemon=True)
    
    vuln_thread.start()
    secure_thread.start()
    
    time.sleep(2)
    
    print("\n" + "="*70)
    print("Both servers are now running!")
    print("\nYou can manually test them using the client or attacker scripts:")
    print("\n  # Test vulnerable server:")
    print("  $ python client.py")
    print("  $ python attacker.py")
    print("\n  # Test secure server (modify port to 5001 in scripts)")
    print("\nPress Ctrl+C when done.")
    print("="*70)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nShutting down servers...")


def main():
    """Main entry point"""
    while True:
        print_menu()
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            run_vulnerable_demo()
        elif choice == "2":
            run_secure_demo()
        elif choice == "3":
            run_comparison_demo()
        elif choice == "4":
            print("\n" + "="*70)
            print("Thank you for exploring replay attack security!")
            print("Remember: Always validate timestamps and use nonces")
            print("to prevent replay attacks in production systems.")
            print("="*70 + "\n")
            sys.exit(0)
        else:
            print("\n❌ Invalid choice. Please select 1-4.")
            time.sleep(1)


if __name__ == "__main__":
    main()
