"""
Example API client for testing
"""

import requests
import json

class APIClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.token = None

    def register(self, username, email, password, age, disability_type):
        """Register new user"""
        response = requests.post(
            f"{self.base_url}/api/auth/register",
            json={
                "username": username,
                "email": email,
                "password": password,
                "age": age,
                "disability_type": disability_type
            }
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data['access_token']
            return data
        else:
            raise Exception(f"Registration failed: {response.text}")

    def login(self, username, password):
        """Login user"""
        response = requests.post(
            f"{self.base_url}/api/auth/login",
            json={"username": username, "password": password}
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data['access_token']
            return data
        else:
            raise Exception(f"Login failed: {response.text}")

    def get_headers(self):
        """Get auth headers"""
        if not self.token:
            raise Exception("Not authenticated. Please login first.")
        return {"Authorization": f"Bearer {self.token}"}

    def get_dashboard(self, player_id):
        """Get player dashboard"""
        response = requests.get(
            f"{self.base_url}/api/player/{player_id}/dashboard",
            headers=self.get_headers()
        )
        return response.json()

    def start_session(self, player_id):
        """Start game session"""
        response = requests.post(
            f"{self.base_url}/api/session/start/{player_id}",
            headers=self.get_headers()
        )
        return response.json()

    def get_recommendations(self, player_id, num=3):
        """Get RAG recommendations"""
        response = requests.get(
            f"{self.base_url}/api/recommendations/{player_id}",
            params={"num_recommendations": num},
            headers=self.get_headers()
        )
        return response.json()

# Example usage
if __name__ == "__main__":
    client = APIClient()

    # Register
    print("Registering user...")
    user = client.register(
        username="test_user",
        email="test@example.com",
        password="password123",
        age=8,
        disability_type="hearing_impairment"
    )
    print(f"Registered! Player ID: {user['player_id']}")

    # Get dashboard
    print("\nGetting dashboard...")
    dashboard = client.get_dashboard(user['player_id'])
    print(f"Signs mastered: {dashboard['signs_mastered']}")

    # Start session
    print("\nStarting session...")
    session = client.start_session(user['player_id'])
    print(f"Recommended signs: {len(session['recommended_signs'])}")

    # Get recommendations
    print("\nGetting RAG recommendations...")
    recs = client.get_recommendations(user['player_id'])
    for i, rec in enumerate(recs['recommendations'], 1):
        print(f"\n{i}. {rec['sign_name']}")
        print(f"   Reasoning: {rec['therapeutic_reasoning']}")
