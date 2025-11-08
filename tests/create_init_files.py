"""
Create all necessary __init__.py files for the project
Run this once to set up package imports
"""

import os


def create_init_files():
    """Create __init__.py files in all package directories"""

    # Define all packages and their __init__.py content
    packages = {
        'rag_system': '''"""
RAG System for Sign Language Learning Game
Provides personalized therapeutic recommendations
"""

__version__ = '1.0.0'
''',

        'rag_system/database': '''"""
Database management for sign language learning
"""

from .db_manager import SignLanguageDBManager

__all__ = ['SignLanguageDBManager']
''',

        'rag_system/embeddings': '''"""
Embedding generation and vector storage
"""

__all__ = []
''',

        'rag_system/retrieval': '''"""
Information retrieval for RAG system
"""

__all__ = []
''',

        'rag_system/recommendation': '''"""
RAG-based recommendation engine
"""

# Uncomment when therapist_agent.py is added
# from .therapist_agent import TherapistRAGAgent
# __all__ = ['TherapistRAGAgent']

__all__ = []
''',

        'sign_detector': '''"""
Sign language detection using OpenCV, MediaPipe, and CNN
"""

# Import your detector classes here when ready
# from .detector import SignLanguageDetector
# from .mediapipe_handler import MediaPipeHandler

__all__ = []
''',

        'integration': '''"""
Integration layer connecting detector with RAG system
"""

# Uncomment when session_manager.py is added
# from .session_manager import GameSessionManager
# __all__ = ['GameSessionManager']

__all__ = []
''',

        'game_engine': '''"""
Game engine for sign language learning
"""

__all__ = []
''',

        'game_engine/ui': '''"""
User interface components
"""

__all__ = []
''',

        'tests': '''"""
Test suite for sign language learning game
"""

__all__ = []
''',
    }

    print("Creating __init__.py files...")
    print("-" * 60)

    created = []
    skipped = []

    for package_path, content in packages.items():
        # Create directory if it doesn't exist
        os.makedirs(package_path, exist_ok=True)

        init_file = os.path.join(package_path, '__init__.py')

        if os.path.exists(init_file):
            # Check if it's empty
            with open(init_file, 'r') as f:
                existing_content = f.read().strip()

            if not existing_content:
                # Replace empty file with content
                with open(init_file, 'w') as f:
                    f.write(content)
                created.append(init_file)
                print(f"✓ Updated (was empty): {init_file}")
            else:
                skipped.append(init_file)
                print(f"○ Skipped (has content): {init_file}")
        else:
            # Create new file
            with open(init_file, 'w') as f:
                f.write(content)
            created.append(init_file)
            print(f"✓ Created: {init_file}")

    print("-" * 60)
    print(f"\n✅ Created/Updated: {len(created)} files")
    print(f"○  Skipped: {len(skipped)} files (already had content)")

    return created, skipped


def verify_imports():
    """Verify that packages can be imported"""
    print("\n" + "=" * 60)
    print("VERIFYING PACKAGE IMPORTS")
    print("=" * 60)

    test_imports = [
        ('rag_system', 'RAG System base package'),
        ('rag_system.database', 'Database module'),
        ('rag_system.database.db_manager', 'SignLanguageDBManager'),
    ]

    success = []
    failed = []

    for module_path, description in test_imports:
        try:
            __import__(module_path)
            print(f"✓ {description}: {module_path}")
            success.append(module_path)
        except ImportError as e:
            print(f"✗ {description}: {module_path}")
            print(f"  Error: {str(e)}")
            failed.append(module_path)

    print("-" * 60)
    if failed:
        print(f"⚠️  {len(failed)} imports failed")
        return False
    else:
        print(f"✅ All {len(success)} imports successful!")
        return True


def main():
    print("\n" + "📦 CREATING PACKAGE __INIT__.PY FILES 📦".center(60))
    print()

    # Create __init__.py files
    created, skipped = create_init_files()

    # Verify imports
    imports_ok = verify_imports()

    # Final summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    if imports_ok:
        print("✅ All packages are properly initialized!")
        print("\n📝 You can now import:")
        print("   from rag_system.database.db_manager import SignLanguageDBManager")
        print("   from rag_system.database import SignLanguageDBManager")
    else:
        print("⚠️  Some packages couldn't be imported")
        print("   Check the error messages above")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()