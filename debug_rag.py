"""
Debug exactly where RAG is hanging
"""

from rag_system.database.db_manager import SignLanguageDBManager
from rag_system.recommendation.therapist_agent import TherapistRAGAgent
import time


def test_step_by_step():
    """Test RAG recommendation step by step"""

    print("\n" + "=" * 70)
    print("DEBUGGING RAG HANG - STEP BY STEP")
    print("=" * 70)

    # Initialize
    print("\n1. Initializing database...")
    db = SignLanguageDBManager()
    print("   ✓ Database ready")

    print("\n2. Initializing RAG agent...")
    rag = TherapistRAGAgent(
        db_manager=db,
        knowledge_base_path="rag_system/knowledge_base"
    )
    print("   ✓ RAG agent ready")

    # Create test player
    print("\n3. Creating test player...")
    player_id = db.create_player(
        username=f"debug_test_{int(time.time())}",
        age=8,
        disability_type="hearing_impairment"
    )
    print(f"   ✓ Player ID: {player_id}")

    # Step through recommendation process
    print("\n4. Getting player context...")
    try:
        context = db.get_context_for_recommendation(player_id)
        print(f"   ✓ Context retrieved")
        print(f"     - Mastered signs: {len(context['mastered_signs'])}")
        print(f"     - Recent progress: {len(context['recent_progress'])}")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        return

    print("\n5. Analyzing learning patterns...")
    try:
        analysis = rag._analyze_learning_patterns(context)
        print(f"   ✓ Analysis complete")
        print(f"     - Learning velocity: {analysis['learning_velocity']}")
        print(f"     - Recommended difficulty: {analysis['recommended_difficulty']}")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        return

    print("\n6. Getting candidate signs...")
    try:
        candidates = rag._get_candidate_signs(context)
        print(f"   ✓ Found {len(candidates)} candidate signs")
        if candidates:
            print(f"     First 3: {[c['sign_name'] for c in candidates[:3]]}")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        return

    if not candidates:
        print("\n   ❌ NO CANDIDATE SIGNS!")
        print("      Database might not have signs")
        return

    print("\n7. Scoring signs...")
    try:
        scored = rag._score_signs_therapeutically(candidates, context, analysis)
        print(f"   ✓ Scored {len(scored)} signs")
        print(f"     Top sign: {scored[0]['sign_name']} (score: {scored[0]['score']})")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        return

    print("\n8. Generating therapeutic reasoning with Groq LLM...")
    print("   (This is where it might hang!)")
    print("   Calling Groq API now...")

    start_time = time.time()
    try:
        reasoning = rag._generate_therapeutic_reasoning(
            scored[0], context, analysis
        )
        elapsed = time.time() - start_time

        print(f"   ✓ LLM call completed in {elapsed:.1f} seconds")
        print(f"   Reasoning: {reasoning[:100]}...")
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"   ✗ LLM call failed after {elapsed:.1f} seconds")
        print(f"   Error: {e}")
        return

    print("\n9. Complete recommendation...")
    try:
        recommendations = rag.recommend_next_signs(player_id, num_recommendations=1)
        print(f"   ✓ Got {len(recommendations)} recommendations")

        if recommendations:
            rec = recommendations[0]
            print(f"\n   RECOMMENDED: {rec['sign_name']}")
            print(f"   Reasoning: {rec['therapeutic_reasoning']}")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return

    # Cleanup
    with db.get_connection() as conn:
        conn.execute("DELETE FROM players WHERE player_id = ?", (player_id,))

    print("\n" + "=" * 70)
    print("✅ DEBUG COMPLETE - RAG IS WORKING!")
    print("=" * 70)


def test_llm_directly():
    """Test LLM call with simple prompt"""
    print("\n" + "=" * 70)
    print("TESTING LLM CALL DIRECTLY")
    print("=" * 70)

    from langchain_groq import ChatGroq

    print("\nInitializing Groq LLM...")
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.3,
        max_tokens=200,
        timeout=10
    )

    print("Sending simple test prompt...")
    test_prompt = "You are a therapist. Why should a child learn sign language? Answer in 2 sentences."

    start = time.time()
    try:
        response = llm.invoke(test_prompt)
        elapsed = time.time() - start

        print(f"\n✅ LLM responded in {elapsed:.1f} seconds")
        print(f"Response: {response.content}")
        return True
    except Exception as e:
        elapsed = time.time() - start
        print(f"\n❌ LLM failed after {elapsed:.1f} seconds")
        print(f"Error: {e}")
        return False


def test_with_full_prompt():
    """Test with actual therapeutic prompt"""
    print("\n" + "=" * 70)
    print("TESTING WITH FULL THERAPEUTIC PROMPT")
    print("=" * 70)

    from langchain_groq import ChatGroq

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.3,
        max_tokens=150,  # Shorter!
        timeout=10
    )

    # Simplified version of actual prompt
    prompt = """You are a therapist. A child (age 8, hearing impaired) should practice sign 'A'.

Why is this good for them? Answer in 2 short sentences."""

    print("Sending therapeutic prompt...")
    print(f"Prompt length: {len(prompt)} characters")

    start = time.time()
    try:
        response = llm.invoke(prompt)
        elapsed = time.time() - start

        print(f"\n✅ LLM responded in {elapsed:.1f} seconds")
        print(f"Response: {response.content}")
        return True
    except Exception as e:
        elapsed = time.time() - start
        print(f"\n❌ LLM failed after {elapsed:.1f} seconds")
        print(f"Error: {e}")
        return False


if __name__ == "__main__":
    print("\n🔍 RAG HANG DEBUGGER 🔍")
    print("\nThis will find exactly where RAG hangs.")
    print("\nRunning tests...")

    # Test 1: Simple LLM call
    print("\n" + "TEST 1: Simple LLM Call".center(70, "="))
    llm_works = test_llm_directly()

    if not llm_works:
        print("\n❌ LLM itself is not working!")
        print("   Your Groq API key might have issues")
        print("   Or Groq service might be down")
        exit(1)

    # Test 2: Full therapeutic prompt
    print("\n" + "TEST 2: Full Therapeutic Prompt".center(70, "="))
    full_prompt_works = test_with_full_prompt()

    if not full_prompt_works:
        print("\n⚠️  Full prompt fails but simple prompt works")
        print("   Issue: Prompt might be too long or complex")

    # Test 3: Full RAG flow
    print("\n" + "TEST 3: Full RAG Flow".center(70, "="))
    test_step_by_step()