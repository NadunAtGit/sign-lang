"""
Complete RAG System Verification
Run this to make sure everything works before playing game
"""

import requests
import time
import sys
from dotenv import load_dotenv
load_dotenv()


class RAGVerifier:
    """Verify RAG system is working correctly"""

    def __init__(self, api_url="http://localhost:8000"):
        self.api_url = api_url
        self.passed = 0
        self.failed = 0

    def test(self, name, func):
        """Run a test"""
        print(f"\n{'=' * 70}")
        print(f"TEST: {name}")
        print(f"{'=' * 70}")
        try:
            result = func()
            if result:
                print(f"✅ PASSED: {name}")
                self.passed += 1
                return True
            else:
                print(f"❌ FAILED: {name}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"❌ ERROR: {e}")
            self.failed += 1
            return False

    def test_backend_connection(self):
        """Test 1: Backend is running"""
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            if response.status_code == 200:
                health = response.json()
                print(f"  Backend status: {health['status']}")
                print(f"  Database: {health['database']}")
                return health['database'] == 'connected'
            return False
        except:
            print("  Backend is not running!")
            print("  Start with: cd backend && python main.py")
            return False

    def test_database_has_signs(self):
        """Test 2: Database has signs for RAG to recommend"""
        try:
            from rag_system.database.db_manager import SignLanguageDBManager
            db = SignLanguageDBManager()

            with db.get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM signs")
                count = cursor.fetchone()[0]

                print(f"  Total signs in database: {count}")

                if count == 0:
                    print("  ❌ No signs! Run: python add_initial_signs.py")
                    return False

                # Show sign categories
                cursor = conn.execute("""
                    SELECT category, COUNT(*) 
                    FROM signs 
                    GROUP BY category
                """)
                categories = cursor.fetchall()

                print("  Signs by category:")
                for cat, cnt in categories:
                    print(f"    • {cat}: {cnt}")

                return count > 0
        except Exception as e:
            print(f"  Error checking database: {e}")
            return False

    def test_user_registration(self):
        """Test 3: Can register new user"""
        try:
            username = f"test_user_{int(time.time())}"

            response = requests.post(
                f"{self.api_url}/api/auth/register",
                json={
                    "username": username,
                    "email": f"{username}@test.com",
                    "password": "test123",
                    "age": 8,
                    "disability_type": "hearing_impairment"
                },
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                print(f"  Created user: {data['username']} (ID: {data['player_id']})")

                # Store for next tests
                self.token = data['access_token']
                self.player_id = data['player_id']
                self.username = username

                return True
            else:
                print(f"  Registration failed: {response.text}")
                return False
        except Exception as e:
            print(f"  Error: {e}")
            return False

    def test_rag_recommendation(self):
        """Test 4: RAG can recommend a sign"""
        try:
            print("  Calling RAG system...")
            print("  (This uses Groq LLM - may take 5-10 seconds)")

            response = requests.get(
                f"{self.api_url}/api/recommendations/{self.player_id}",
                params={"num_recommendations": 1},
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                recs = data.get('recommendations', [])

                if not recs:
                    print("  ❌ No recommendations returned!")
                    print("  Check:")
                    print("    1. Database has signs")
                    print("    2. RAG agent initialized on backend")
                    print("    3. Groq API key is valid")
                    return False

                rec = recs[0]
                print(f"\n  ✅ RAG Recommended:")
                print(f"    Sign: {rec['sign_name']}")
                print(f"    Category: {rec['category']}")
                print(f"    Difficulty: {rec['difficulty_level']}/5")
                print(f"    Type: {rec['recommendation_type']}")
                print(f"\n  Therapeutic Reasoning (from Groq LLM):")
                print(f"    {rec['therapeutic_reasoning']}")

                if rec.get('practice_tips'):
                    print(f"\n  Practice Tips:")
                    for tip in rec['practice_tips'][:2]:
                        print(f"    • {tip}")

                # Verify it's not hardcoded
                if 'demo' in rec['therapeutic_reasoning'].lower():
                    print("\n  ⚠️  WARNING: Looks like demo data, not real RAG!")
                    return False

                return True

            elif response.status_code == 503:
                print("  ❌ RAG agent not initialized on backend!")
                print("  Check backend logs for:")
                print("    - Groq API key errors")
                print("    - RAG initialization errors")
                return False
            else:
                print(f"  Failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return False

        except requests.exceptions.Timeout:
            print("  ❌ RAG request timed out!")
            print("  Groq LLM might be slow or API key invalid")
            return False
        except Exception as e:
            print(f"  Error: {e}")
            return False

    def test_session_flow(self):
        """Test 5: Complete session flow works"""
        try:
            # Start session
            print("  Starting session...")
            response = requests.post(
                f"{self.api_url}/api/session/start/{self.player_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )

            if response.status_code != 200:
                print(f"  Session start failed: {response.text}")
                return False

            session_data = response.json()
            print(f"  Session started")
            print(f"    Signs mastered: {session_data['statistics'].get('mastered_count', 0)}")

            # End session
            print("\n  Ending session...")
            response = requests.post(
                f"{self.api_url}/api/session/end/{self.player_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )

            if response.status_code == 200:
                print("  Session ended successfully")
                return True
            else:
                print(f"  Session end failed: {response.text}")
                return False

        except Exception as e:
            print(f"  Error: {e}")
            return False

    def test_multiple_recommendations(self):
        """Test 6: RAG gives different recommendations"""
        try:
            print("  Getting 3 recommendations...")

            response = requests.get(
                f"{self.api_url}/api/recommendations/{self.player_id}",
                params={"num_recommendations": 3},
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=30
            )

            if response.status_code == 200:
                recs = response.json()['recommendations']

                print(f"  Got {len(recs)} recommendations:")

                sign_names = []
                for i, rec in enumerate(recs, 1):
                    print(f"    {i}. {rec['sign_name']} (Difficulty: {rec['difficulty_level']})")
                    sign_names.append(rec['sign_name'])

                # Check they're different
                if len(set(sign_names)) != len(sign_names):
                    print("  ⚠️  WARNING: Duplicate recommendations!")
                    return False

                return True
            else:
                print(f"  Failed: {response.text}")
                return False

        except Exception as e:
            print(f"  Error: {e}")
            return False

    def cleanup(self):
        """Clean up test user"""
        try:
            from rag_system.database.db_manager import SignLanguageDBManager
            db = SignLanguageDBManager()

            with db.get_connection() as conn:
                conn.execute(
                    "DELETE FROM players WHERE username = ?",
                    (self.username,)
                )
            print(f"\n🧹 Cleaned up test user: {self.username}")
        except:
            pass

    def run_all_tests(self):
        """Run all verification tests"""
        print("\n" + "=" * 70)
        print("🔍 RAG SYSTEM VERIFICATION")
        print("=" * 70)
        print("\nThis will verify that your RAG system is ready for the game.")
        print("Please wait while tests run...\n")

        # Run tests in order
        tests = [
            ("Backend Connection", self.test_backend_connection),
            ("Database Has Signs", self.test_database_has_signs),
            ("User Registration", self.test_user_registration),
            ("RAG Recommendation (Core Test!)", self.test_rag_recommendation),
            ("Session Flow", self.test_session_flow),
            ("Multiple Recommendations", self.test_multiple_recommendations),
        ]

        for name, func in tests:
            passed = self.test(name, func)
            if not passed and name in ["Backend Connection", "Database Has Signs"]:
                print(f"\n❌ Critical test failed! Stopping verification.")
                break

        # Cleanup
        if hasattr(self, 'username'):
            self.cleanup()

        # Summary
        print("\n" + "=" * 70)
        print("VERIFICATION SUMMARY")
        print("=" * 70)
        print(f"\n✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")

        if self.failed == 0:
            print("\n🎉 ALL TESTS PASSED!")
            print("\n✅ Your RAG system is working perfectly!")
            print("\n🎮 You can now play the game:")
            print("   python pure_rag_game.py")
        else:
            print("\n⚠️  SOME TESTS FAILED")
            print("\nCommon fixes:")
            print("  1. Make sure backend is running: python backend/main.py")
            print("  2. Add signs to database: python add_initial_signs.py")
            print("  3. Check Groq API key in .env file")
            print("  4. Look at backend logs for errors")

        print("\n" + "=" * 70)

        return self.failed == 0


if __name__ == "__main__":
    print("\n" + "🔍 RAG SYSTEM VERIFIER 🔍".center(70))
    print("\nThis will test if your RAG system is ready for the game.\n")

    input("Press Enter to start verification...")

    verifier = RAGVerifier()
    success = verifier.run_all_tests()

    sys.exit(0 if success else 1)