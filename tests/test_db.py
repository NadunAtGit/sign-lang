"""
Simple Database Connection Test
Fixed version that handles all path issues
"""

import os
import sys


def test_connection():
    """Test database connection with proper error handling"""

    print("\n" + "=" * 60)
    print("SIGN LANGUAGE DATABASE CONNECTION TEST")
    print("=" * 60 + "\n")

    # Step 1: Check current directory
    print("1. Checking current directory...")
    current_dir = os.getcwd()
    print(f"   Current directory: {current_dir}")

    # Step 2: Ensure data directory exists
    print("\n2. Creating data directories...")
    db_path = "../data/database/sign_learning.db"
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    print(f"   ✓ Directory created/verified: {os.path.dirname(db_path)}")

    # Step 3: Try to import the database manager
    print("\n3. Importing database manager...")
    try:
        from rag_system.database.db_manager import SignLanguageDBManager
        print("   ✓ Import successful!")
    except ImportError as e:
        print(f"   ✗ Import failed: {e}")
        print("\n   Troubleshooting:")
        print("   - Make sure you're in the project root directory")
        print("   - Run: python create_init_files.py")
        print("   - Check that rag_system/database/db_manager.py exists")
        return False

    # Step 4: Initialize database
    print("\n4. Initializing database...")
    try:
        db = SignLanguageDBManager(db_path=db_path)
        print("   ✓ Database manager initialized!")
    except Exception as e:
        print(f"   ✗ Initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Step 5: Verify connection
    print("\n5. Verifying connection...")
    if db.connection_verified:
        print("   ✓ Connection verified!")
    else:
        print("   ✗ Connection verification failed")
        return False

    # Step 6: Test basic operations
    print("\n6. Testing basic operations...")
    try:
        with db.get_connection() as conn:
            # Get list of tables
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )
            tables = [row[0] for row in cursor.fetchall()]

            print(f"   ✓ Found {len(tables)} tables:")
            for table in tables:
                cursor = conn.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"      • {table}: {count} records")
    except Exception as e:
        print(f"   ✗ Query failed: {e}")
        return False

    # Step 7: Test CRUD operations
    print("\n7. Testing CRUD operations...")
    try:
        # Create a test player
        test_id = db.create_player(
            username="test_user_" + str(os.getpid()),
            age=8,
            disability_type="test",
            learning_style="visual"
        )
        print(f"   ✓ Created test player (ID: {test_id})")

        # Read the player
        player = db.get_player_profile(test_id)
        if player:
            print(f"   ✓ Retrieved player: {player['username']}")
        else:
            print("   ✗ Failed to retrieve player")
            return False

        # Clean up
        with db.get_connection() as conn:
            conn.execute("DELETE FROM players WHERE player_id = ?", (test_id,))
        print("   ✓ Cleaned up test data")

    except Exception as e:
        print(f"   ✗ CRUD operations failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Success!
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)

    print("\n📊 Database Status:")
    db.print_database_info()

    print("\n✨ Next Steps:")
    print("   1. Add signs: db.add_sign_to_knowledge_base(...)")
    print("   2. Create players: db.create_player(...)")
    print("   3. Log sessions: db.log_practice_session(...)")
    print("   4. Get recommendations: rag_agent.recommend_next_signs(...)")

    return True


if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)