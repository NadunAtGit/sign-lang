"""
Diagnose and Fix RAG Timeout Issues
Run this to find out why RAG is timing out
"""

import os
import sys
from dotenv import load_dotenv

# Load .env file manually
load_dotenv(dotenv_path=".env")


def check_groq_api_key():
    """Check if Groq API key is set"""
    print("\n" + "=" * 70)
    print("1. CHECKING GROQ API KEY")
    print("=" * 70)

    # Check environment variable
    groq_key = os.getenv("GROQ_API_KEY")

    if groq_key:
        print(f"✅ GROQ_API_KEY is set")
        print(f"   Length: {len(groq_key)} characters")
        print(f"   Starts with: {groq_key[:10]}...")
        return True
    else:
        print("❌ GROQ_API_KEY is NOT set!")
        print("\nHow to fix:")
        print("  1. Get free API key from: https://console.groq.com/keys")
        print("  2. Set it in backend/.env:")
        print("     GROQ_API_KEY=your_key_here")
        print("  3. Or set environment variable:")
        print("     export GROQ_API_KEY='your_key_here'")
        return False


def test_groq_direct():
    """Test Groq API directly"""
    print("\n" + "=" * 70)
    print("2. TESTING GROQ API DIRECTLY")
    print("=" * 70)

    try:
        from langchain_groq import ChatGroq

        print("Initializing Groq LLM...")
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            timeout=10
        )

        print("Sending test message to Groq...")
        print("(This should take 2-5 seconds)")

        response = llm.invoke("Say 'Groq is working!' in exactly 3 words.")

        print(f"\n✅ Groq API is working!")
        print(f"Response: {response.content}")
        return True

    except ImportError:
        print("❌ langchain_groq not installed!")
        print("   Run: pip install langchain-groq")
        return False
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Groq API test failed!")
        print(f"Error: {error_msg}")

        if "authentication" in error_msg.lower() or "api key" in error_msg.lower():
            print("\n💡 This is an API key issue!")
            print("   Your key might be:")
            print("   • Invalid")
            print("   • Expired")
            print("   • Not set correctly")
            print("\n   Get a new key from: https://console.groq.com/keys")
        elif "timeout" in error_msg.lower():
            print("\n💡 Groq API is timing out!")
            print("   • Check your internet connection")
            print("   • Groq might be experiencing issues")
        elif "rate limit" in error_msg.lower():
            print("\n💡 Rate limit exceeded!")
            print("   • Wait a few minutes")
            print("   • Groq free tier has limits")

        return False


def test_rag_agent_init():
    """Test if RAG agent initializes"""
    print("\n" + "=" * 70)
    print("3. TESTING RAG AGENT INITIALIZATION")
    print("=" * 70)

    try:
        from rag_system.database.db_manager import SignLanguageDBManager
        from rag_system.recommendation.therapist_agent import TherapistRAGAgent

        print("Loading database manager...")
        db = SignLanguageDBManager()

        print("Loading RAG agent...")
        print("(This loads embeddings and vector store)")

        rag = TherapistRAGAgent(
            db_manager=db,
            knowledge_base_path="rag_system/knowledge_base"
        )

        print("\n✅ RAG agent initialized successfully!")
        return True, rag, db

    except Exception as e:
        print(f"❌ RAG agent initialization failed!")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False, None, None


def test_rag_recommendation(rag, db):
    """Test RAG recommendation with timeout handling"""
    print("\n" + "=" * 70)
    print("4. TESTING RAG RECOMMENDATION")
    print("=" * 70)

    try:
        # Create test player
        print("Creating test player...")
        player_id = db.create_player(
            username=f"test_diag_{os.getpid()}",
            age=8,
            disability_type="hearing_impairment"
        )
        print(f"Created player ID: {player_id}")

        # Try to get recommendation with timeout
        print("\nGetting recommendation from RAG...")
        print("(Using Groq LLM - should take 5-15 seconds)")

        import signal

        class TimeoutException(Exception):
            pass

        def timeout_handler(signum, frame):
            raise TimeoutException()

        # Set timeout (30 seconds)
        if sys.platform != 'win32':
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(30)

        try:
            recommendations = rag.recommend_next_signs(player_id, num_recommendations=1)

            if sys.platform != 'win32':
                signal.alarm(0)  # Cancel alarm

            if recommendations:
                rec = recommendations[0]
                print(f"\n✅ RAG recommendation successful!")
                print(f"   Sign: {rec['sign_name']}")
                print(f"   Reasoning: {rec['therapeutic_reasoning'][:100]}...")

                # Cleanup
                with db.get_connection() as conn:
                    conn.execute("DELETE FROM players WHERE player_id = ?", (player_id,))

                return True
            else:
                print("❌ No recommendations returned")
                return False

        except TimeoutException:
            print("❌ RAG timed out after 30 seconds!")
            print("   This means Groq API is hanging")
            return False

    except Exception as e:
        print(f"❌ RAG recommendation failed!")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def suggest_fixes():
    """Suggest fixes based on test results"""
    print("\n" + "=" * 70)
    print("🔧 SUGGESTED FIXES")
    print("=" * 70)

    print("\n1. Update backend/main.py to add timeout:")
    print("""
# In backend/main.py, find the RAG agent initialization:

rag_agent = TherapistRAGAgent(
    db_manager=db_manager,
    knowledge_base_path="rag_system/knowledge_base"
)

# Add timeout parameter to Groq in therapist_agent.py:

self.llm = ChatGroq(
    model=llm_model,
    temperature=0.3,
    max_tokens=500,
    timeout=15  # Add this line!
)
""")

    print("\n2. Check your .env file has valid Groq API key:")
    print("   backend/.env should contain:")
    print("   GROQ_API_KEY=gsk_...")

    print("\n3. Restart backend after fixing:")
    print("   cd backend")
    print("   python main.py")

    print("\n4. Try with faster Groq model:")
    print("   In backend/main.py or config:")
    print("   Use: llama-3.1-8b-instant (faster)")
    print("   Instead of: llama-3.3-70b-versatile")


def create_fixed_therapist_agent():
    """Create a fixed version of therapist_agent.py"""
    print("\n" + "=" * 70)
    print("5. CREATING FIXED therapist_agent.py")
    print("=" * 70)

    fixed_content = '''# Add these changes to your therapist_agent.py

# In __init__ method, change LLM initialization to:

self.llm = ChatGroq(
    model=llm_model,
    temperature=0.3,
    max_tokens=500,
    timeout=15,  # Add timeout
    max_retries=2  # Add retries
)

# In _generate_therapeutic_reasoning method, add error handling:

def _generate_therapeutic_reasoning(self, sign: Dict, context: Dict, 
                                   analysis: Dict) -> str:
    """Use Groq LLM to generate human-like therapeutic reasoning"""

    # ... existing code ...

    # Generate reasoning using LLM with timeout
    try:
        import signal

        # Try to get response
        response = self.llm.invoke(prompt)
        reasoning = response.content.strip()

    except Exception as e:
        print(f"⚠ LLM generation failed: {e}")
        # Fallback reasoning without LLM
        reasoning = f"This sign is recommended because it matches your current skill level. "
        reasoning += f"Practicing {sign.get('category', 'this type of sign')} will help develop "
        reasoning += f"your {sign.get('movement_type', 'signing')} movements."

    return reasoning
'''

    print(fixed_content)

    # Write to file
    with open('THERAPIST_AGENT_FIX.txt', 'w') as f:
        f.write(fixed_content)

    print("\n✅ Saved fix to: THERAPIST_AGENT_FIX.txt")
    print("   Apply these changes to: rag_system/recommendation/therapist_agent.py")


def main():
    """Run all diagnostics"""
    print("\n" + "🔧 RAG TIMEOUT DIAGNOSTIC TOOL 🔧".center(70))
    print("\nThis will diagnose why RAG is timing out.\n")

    results = {}

    # Test 1: Check Groq API key
    results['groq_key'] = check_groq_api_key()

    if not results['groq_key']:
        print("\n❌ CRITICAL: Groq API key not set!")
        print("   Cannot proceed without API key.")
        print("\n   Get key from: https://console.groq.com/keys")
        return

    # Test 2: Test Groq directly
    results['groq_api'] = test_groq_direct()

    if not results['groq_api']:
        print("\n❌ CRITICAL: Groq API not working!")
        print("   Fix this before testing RAG.")
        suggest_fixes()
        return

    # Test 3: Test RAG agent
    rag_ok, rag, db = test_rag_agent_init()
    results['rag_init'] = rag_ok

    if not rag_ok:
        print("\n❌ CRITICAL: RAG agent won't initialize!")
        suggest_fixes()
        return

    # Test 4: Test RAG recommendation
    results['rag_rec'] = test_rag_recommendation(rag, db)

    # Summary
    print("\n" + "=" * 70)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 70)

    print("\nResults:")
    print(f"  Groq API Key: {'✅' if results['groq_key'] else '❌'}")
    print(f"  Groq API Test: {'✅' if results['groq_api'] else '❌'}")
    print(f"  RAG Init: {'✅' if results['rag_init'] else '❌'}")
    print(f"  RAG Recommendation: {'✅' if results.get('rag_rec') else '❌'}")

    if all(results.values()):
        print("\n✅ ALL TESTS PASSED!")
        print("   RAG should work now. Try running the game.")
    else:
        print("\n⚠️  SOME TESTS FAILED")
        suggest_fixes()
        create_fixed_therapist_agent()

        print("\n📝 Quick Fix Steps:")
        print("  1. Add timeout to therapist_agent.py (see THERAPIST_AGENT_FIX.txt)")
        print("  2. Restart backend: python backend/main.py")
        print("  3. Run verification again: python verify_rag_system.py")


if __name__ == "__main__":
    main()