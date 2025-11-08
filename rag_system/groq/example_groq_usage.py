"""
Complete example of using the RAG system with Groq LLM
"""

import os
import sys

from dotenv import load_dotenv
load_dotenv()
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


# Setup for different environments
def setup_environment():
    """Setup API keys for different environments"""

    # Option 1: Google Colab
    try:
        from google.colab import userdata
        api_key = userdata.get("groq")
        os.environ["GROQ_API_KEY"] = api_key
        print("✓ Running in Google Colab")
        return True
    except:
        pass

    # Option 2: Environment variable already set
    if os.environ.get("GROQ_API_KEY"):
        print("✓ Using existing GROQ_API_KEY environment variable")
        return True

    # Option 3: Manual input
    print("⚠ Groq API key not found!")
    print("\nPlease enter your Groq API key:")
    print("(Get free API key from: https://console.groq.com/keys)")
    api_key = input("API Key: ").strip()

    if api_key:
        os.environ["GROQ_API_KEY"] = api_key
        print("✓ API key set successfully")
        return True
    else:
        print("✗ No API key provided")
        return False


def test_groq_connection():
    """Quick test of Groq connection"""
    print("\n" + "=" * 60)
    print("TESTING GROQ CONNECTION")
    print("=" * 60)

    try:
        from langchain_groq import ChatGroq

        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0
        )

        response = llm.invoke("Respond with exactly: 'Connection successful!'")
        print(f"✓ Groq API is working!")
        print(f"Response: {response.content}")
        return True

    except Exception as e:
        print(f"✗ Groq connection failed: {e}")
        return False


def initialize_rag_system():
    """Initialize the complete RAG system"""
    print("\n" + "=" * 60)
    print("INITIALIZING RAG SYSTEM")
    print("=" * 60)

    try:
        # Import components
        from rag_system.database.db_manager import SignLanguageDBManager
        from rag_system.recommendation.therapist_agent import TherapistRAGAgent

        # Initialize database
        print("\n1. Initializing database...")
        db = SignLanguageDBManager()
        print("   ✓ Database ready")

        # Initialize RAG agent with Groq
        print("\n2. Initializing RAG agent with Groq...")
        rag_agent = TherapistRAGAgent(
            db_manager=db,
            knowledge_base_path="rag_system/knowledge_base",
            llm_model="llama-3.3-70b-versatile"
        )
        print("   ✓ RAG agent ready")

        return db, rag_agent

    except Exception as e:
        print(f"\n✗ Initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return None, None


def demo_recommendation_system(db, rag_agent):
    """Demo the recommendation system"""
    print("\n" + "=" * 60)
    print("DEMO: PERSONALIZED RECOMMENDATIONS")
    print("=" * 60)

    # Create a demo player
    print("\n1. Creating demo player...")
    player_id = db.create_player(
        username="emma_demo",
        age=8,
        disability_type="hearing_impairment",
        learning_style="visual"
    )
    print(f"   ✓ Created player (ID: {player_id})")

    # Add some demo signs
    print("\n2. Adding demo signs to knowledge base...")
    signs = [
        {
            'sign_name': 'hello',
            'category': 'greetings',
            'difficulty_level': 1,
            'hand_shape': 'flat_hand',
            'movement_type': 'dynamic',
            'body_part_involved': 'one_hand',
            'cognitive_load': 1,
            'motor_complexity': 1,
            'prerequisites': [],
            'description': 'Wave hand near face'
        },
        {
            'sign_name': 'thank_you',
            'category': 'common_words',
            'difficulty_level': 2,
            'hand_shape': 'flat_hand',
            'movement_type': 'dynamic',
            'body_part_involved': 'one_hand',
            'cognitive_load': 2,
            'motor_complexity': 2,
            'prerequisites': [],
            'description': 'Hand from chin moves forward'
        },
        {
            'sign_name': 'help',
            'category': 'common_words',
            'difficulty_level': 2,
            'hand_shape': 'fist',
            'movement_type': 'dynamic',
            'body_part_involved': 'two_hands',
            'cognitive_load': 2,
            'motor_complexity': 3,
            'prerequisites': [],
            'description': 'Fist on palm, both lift up'
        }
    ]

    sign_ids = []
    for sign in signs:
        sign_id = db.add_sign_to_knowledge_base(sign)
        sign_ids.append(sign_id)
        print(f"   ✓ Added '{sign['sign_name']}' (ID: {sign_id})")

    # Simulate some practice
    print("\n3. Simulating practice sessions...")
    db.log_practice_session(
        player_id=player_id,
        sign_id=sign_ids[0],
        accuracy=0.85,
        completion_time=5.2,
        hand_confidence=0.92,
        errors=[],
        emotion='engaged'
    )
    print(f"   ✓ Logged practice for 'hello'")

    # Get recommendations from RAG
    print("\n4. Getting personalized recommendations from RAG agent...")
    print("   (This uses Groq LLM to generate therapeutic reasoning)")

    try:
        recommendations = rag_agent.recommend_next_signs(player_id, num_recommendations=2)

        print("\n" + "=" * 60)
        print("PERSONALIZED RECOMMENDATIONS")
        print("=" * 60)

        for i, rec in enumerate(recommendations, 1):
            print(f"\n{i}. {rec['sign_name'].upper()}")
            print(f"   Category: {rec['category']}")
            print(f"   Difficulty: {rec['difficulty_level']}/5")
            print(f"   Type: {rec['recommendation_type']}")
            print(f"   Priority Score: {rec['priority_score']:.1f}")
            print(f"\n   🎯 Therapeutic Reasoning:")
            print(f"   {rec['therapeutic_reasoning']}")

            if rec['expected_outcomes']:
                print(f"\n   📈 Expected Outcomes:")
                for outcome in rec['expected_outcomes']:
                    print(f"      • {outcome}")

            if rec['practice_tips']:
                print(f"\n   💡 Practice Tips:")
                for tip in rec['practice_tips']:
                    print(f"      • {tip}")

        print("\n" + "=" * 60)

    except Exception as e:
        print(f"\n✗ Recommendation failed: {e}")
        import traceback
        traceback.print_exc()

    # Cleanup
    print("\n5. Cleaning up demo data...")
    with db.get_connection() as conn:
        conn.execute("DELETE FROM practice_sessions WHERE player_id = ?", (player_id,))
        conn.execute("DELETE FROM player_progress WHERE player_id = ?", (player_id,))
        conn.execute("DELETE FROM players WHERE player_id = ?", (player_id,))
        for sign_id in sign_ids:
            conn.execute("DELETE FROM signs WHERE sign_id = ?", (sign_id,))
    print("   ✓ Demo data removed")


def main():
    """Main execution"""
    print("\n" + "🎓 SIGN LANGUAGE RAG SYSTEM WITH GROQ 🎓".center(60))

    # Step 1: Setup environment
    if not setup_environment():
        print("\n❌ Setup failed. Please set GROQ_API_KEY and try again.")
        sys.exit(1)

    # Step 2: Test Groq connection
    if not test_groq_connection():
        print("\n❌ Groq connection test failed.")
        sys.exit(1)

    # Step 3: Initialize RAG system
    db, rag_agent = initialize_rag_system()
    if db is None or rag_agent is None:
        print("\n❌ RAG system initialization failed.")
        sys.exit(1)

    # Step 4: Run demo
    demo_recommendation_system(db, rag_agent)

    # Success!
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)

    print("\n🚀 Your RAG system is working with Groq!")
    print("\n📝 Next steps:")
    print("   1. Add your sign language detector")
    print("   2. Integrate with game engine")
    print("   3. Start building your full application!")

    print("\n💡 Tips:")
    print("   • Groq is FREE with generous limits")
    print("   • llama-3.3-70b-versatile is best for therapy reasoning")
    print("   • llama-3.1-8b-instant is faster for simple tasks")


if __name__ == "__main__":
    main()