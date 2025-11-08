"""
Quick setup script for Groq integration
Run this first to verify everything works
"""

import os
import sys


def check_packages():
    """Check if required packages are installed"""
    print("Checking required packages...")

    required = {
        'langchain': 'langchain',
        'langchain_groq': 'langchain-groq',
        'langchain_community': 'langchain-community',
        'langchain_chroma': 'langchain-chroma',
        'sentence_transformers': 'sentence-transformers',
        'chromadb': 'chromadb'
    }

    missing = []
    for module, package in required.items():
        try:
            __import__(module)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - NOT INSTALLED")
            missing.append(package)

    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("\nInstall with:")
        print(f"  pip install {' '.join(missing)}")
        return False

    print("  ✓ All packages installed")
    return True


def setup_api_key():
    """Setup Groq API key"""
    print("\n" + "=" * 60)
    print("GROQ API KEY SETUP")
    print("=" * 60)

    # Check if already set
    if os.environ.get("GROQ_API_KEY"):
        print("✓ GROQ_API_KEY already set in environment")
        return True

    # Try Google Colab
    try:
        from google.colab import userdata
        api_key = userdata.get("groq")
        os.environ["GROQ_API_KEY"] = api_key
        print("✓ Loaded from Google Colab secrets")
        return True
    except:
        pass

    # Manual input
    print("\n📝 Groq API Key Setup")
    print("\nGet your FREE API key from:")
    print("🔗 https://console.groq.com/keys")
    print("\nNo credit card required! Generous free tier!")

    print("\nOptions:")
    print("  1. Enter API key now")
    print("  2. Set GROQ_API_KEY environment variable")
    print("  3. Skip (for testing only)")

    choice = input("\nChoice (1/2/3): ").strip()

    if choice == "1":
        api_key = input("\nEnter your Groq API key: ").strip()
        if api_key:
            os.environ["GROQ_API_KEY"] = api_key

            # Save to .env file
            with open('.env', 'a') as f:
                f.write(f"\nGROQ_API_KEY={api_key}\n")
            print("✓ API key saved to .env file")
            return True
        else:
            print("✗ No API key provided")
            return False

    elif choice == "2":
        print("\nSet environment variable:")
        print("  Linux/Mac: export GROQ_API_KEY='your-key-here'")
        print("  Windows: set GROQ_API_KEY=your-key-here")
        return False

    else:
        print("⚠ Skipping API key setup")
        return False


def test_groq():
    """Test Groq API"""
    print("\n" + "=" * 60)
    print("TESTING GROQ API")
    print("=" * 60)

    if not os.environ.get("GROQ_API_KEY"):
        print("✗ GROQ_API_KEY not set")
        return False

    try:
        print("\nInitializing Groq LLM...")
        from langchain_groq import ChatGroq

        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            max_tokens=100
        )

        print("Sending test message...")
        response = llm.invoke("Say 'Hello from Groq!' and nothing else.")

        print("\n✅ Groq API is working!")
        print(f"Response: {response.content}")

        return True

    except Exception as e:
        print(f"\n✗ Groq test failed: {e}")

        if "authentication" in str(e).lower() or "api key" in str(e).lower():
            print("\n💡 This looks like an API key issue.")
            print("   Make sure your API key is correct.")

        return False


def test_embeddings():
    """Test embedding model"""
    print("\n" + "=" * 60)
    print("TESTING EMBEDDING MODEL")
    print("=" * 60)

    try:
        print("\nLoading embedding model...")
        from langchain_community.embeddings import HuggingFaceEmbeddings

        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        print("Generating test embedding...")
        test_text = "This is a test sentence for sign language therapy."
        embedding = embeddings.embed_query(test_text)

        print(f"\n✅ Embedding model working!")
        print(f"   Embedding dimension: {len(embedding)}")

        return True

    except Exception as e:
        print(f"\n✗ Embedding test failed: {e}")
        return False


def create_example_files():
    """Create example configuration files"""
    print("\n" + "=" * 60)
    print("CREATING EXAMPLE FILES")
    print("=" * 60)

    # Create .env.example
    env_example = """# Groq API Configuration
GROQ_API_KEY=your_groq_api_key_here

# Get free API key from: https://console.groq.com/keys
# No credit card required!

# Database
DATABASE_PATH=data/database/sign_learning.db

# Optional settings
DEBUG=True
LOG_LEVEL=INFO
"""

    with open('.env.example', 'w') as f:
        f.write(env_example)
    print("✓ Created .env.example")

    # Create test_groq_simple.py
    test_script = """'''Simple test script for Groq'''
import os
from langchain_groq import ChatGroq

# Set your API key
os.environ["GROQ_API_KEY"] = "your_key_here"

# Create LLM
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# Test it
response = llm.invoke("Say 'Hello!'")
print(response.content)
"""

    with open('test_groq_simple.py', 'w') as f:
        f.write(test_script)
    print("✓ Created test_groq_simple.py")


def main():
    """Main setup flow"""
    print("\n" + "🚀 GROQ SETUP FOR SIGN LANGUAGE RAG SYSTEM 🚀".center(60))

    # Step 1: Check packages
    print("\n" + "=" * 60)
    print("STEP 1: CHECKING PACKAGES")
    print("=" * 60)
    packages_ok = check_packages()

    if not packages_ok:
        print("\n❌ Please install missing packages first")
        print("\nRun:")
        print("  pip install langchain langchain-groq langchain-community")
        print("  pip install langchain-chroma sentence-transformers chromadb")
        sys.exit(1)

    # Step 2: Setup API key
    print("\n" + "=" * 60)
    print("STEP 2: API KEY SETUP")
    print("=" * 60)
    api_key_ok = setup_api_key()

    # Step 3: Test Groq
    if api_key_ok:
        groq_ok = test_groq()
    else:
        print("\n⚠️  Skipping Groq test (no API key)")
        groq_ok = False

    # Step 4: Test embeddings
    embeddings_ok = test_embeddings()

    # Step 5: Create example files
    create_example_files()

    # Summary
    print("\n" + "=" * 60)
    print("SETUP SUMMARY")
    print("=" * 60)
    print(f"  Packages:  {'✅' if packages_ok else '❌'}")
    print(f"  API Key:   {'✅' if api_key_ok else '⚠️'}")
    print(f"  Groq Test: {'✅' if groq_ok else '⚠️'}")
    print(f"  Embeddings: {'✅' if embeddings_ok else '❌'}")

    if packages_ok and groq_ok and embeddings_ok:
        print("\n✅ SETUP COMPLETE!")
        print("\n🎉 Your Groq integration is ready!")
        print("\n📝 Next steps:")
        print("   1. Run: python example_groq_usage.py")
        print("   2. Check the RAG recommendations")
        print("   3. Start building your game!")

        print("\n💡 Groq Models Available (all FREE!):")
        print("   • llama-3.3-70b-versatile  (Best quality)")
        print("   • llama-3.1-8b-instant     (Fastest)")
        print("   • mixtral-8x7b-32768       (Large context)")
        print("   • gemma2-9b-it             (Balanced)")
    else:
        print("\n⚠️  SETUP INCOMPLETE")
        print("\nTo fix:")
        if not api_key_ok:
            print("  • Get API key from: https://console.groq.com/keys")
            print("  • Set GROQ_API_KEY environment variable")
        if not groq_ok:
            print("  • Check your API key is correct")
            print("  • Verify internet connection")


if __name__ == "__main__":
    main()