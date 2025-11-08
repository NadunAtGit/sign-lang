"""
Configuration for Groq LLM Integration
"""

import os
from typing import Optional


class GroqConfig:
    """Configuration for Groq API"""

    # Available Groq models (all FREE!)
    MODELS = {
        'llama-3.3-70b-versatile': {
            'name': 'Llama 3.3 70B',
            'description': 'Most capable, best for complex reasoning',
            'context_window': 8192,
            'recommended_for': 'therapeutic reasoning and complex analysis'
        },
        'llama-3.1-8b-instant': {
            'name': 'Llama 3.1 8B',
            'description': 'Faster, smaller model',
            'context_window': 8192,
            'recommended_for': 'quick responses and simple tasks'
        },
        'mixtral-8x7b-32768': {
            'name': 'Mixtral 8x7B',
            'description': 'Large context window',
            'context_window': 32768,
            'recommended_for': 'processing long documents'
        },
        'gemma2-9b-it': {
            'name': 'Gemma 2 9B',
            'description': 'Google\'s model',
            'context_window': 8192,
            'recommended_for': 'balanced performance'
        }
    }

    # Default model
    DEFAULT_MODEL = 'llama-3.3-70b-versatile'

    # Temperature settings
    TEMPERATURE = {
        'deterministic': 0.0,  # For consistent responses
        'balanced': 0.3,  # Recommended for therapy
        'creative': 0.7,  # For creative content
        'very_creative': 1.0  # Maximum creativity
    }

    @staticmethod
    def get_api_key() -> Optional[str]:
        """Get Groq API key from environment"""
        return os.environ.get('GROQ_API_KEY')

    @staticmethod
    def set_api_key(api_key: str):
        """Set Groq API key in environment"""
        os.environ['GROQ_API_KEY'] = api_key

    @staticmethod
    def validate_api_key() -> bool:
        """Check if API key is set"""
        return bool(GroqConfig.get_api_key())

    @staticmethod
    def get_model_info(model_name: str) -> dict:
        """Get information about a model"""
        return GroqConfig.MODELS.get(model_name, {})

    @staticmethod
    def list_available_models() -> list:
        """List all available models"""
        return list(GroqConfig.MODELS.keys())


# Example usage configuration
GROQ_SETTINGS = {
    'model': GroqConfig.DEFAULT_MODEL,
    'temperature': GroqConfig.TEMPERATURE['balanced'],
    'max_tokens': 500,  # Maximum tokens in response
    'top_p': 0.9,  # Nucleus sampling
}


def setup_groq_from_colab():
    """
    Setup function for Google Colab environment
    Usage:
        from google.colab import userdata
        api_key = userdata.get("groq")
        setup_groq_from_colab(api_key)
    """
    try:
        from google.colab import userdata
        api_key = userdata.get("groq")
        GroqConfig.set_api_key(api_key)
        print("✓ Groq API key loaded from Colab secrets")
        return True
    except ImportError:
        print("⚠ Not in Colab environment")
        return False
    except Exception as e:
        print(f"✗ Failed to load Groq API key: {e}")
        return False


def setup_groq_from_env_file(env_file: str = '.env'):
    """
    Setup from .env file
    """
    try:
        with open(env_file, 'r') as f:
            for line in f:
                if line.startswith('GROQ_API_KEY='):
                    api_key = line.split('=', 1)[1].strip()
                    GroqConfig.set_api_key(api_key)
                    print("✓ Groq API key loaded from .env file")
                    return True
        print("⚠ GROQ_API_KEY not found in .env file")
        return False
    except FileNotFoundError:
        print(f"⚠ {env_file} file not found")
        return False


def test_groq_connection():
    """Test Groq API connection"""
    if not GroqConfig.validate_api_key():
        print("✗ Groq API key not set!")
        print("\nTo set up:")
        print("  Option 1 (Colab): Use userdata.get('groq')")
        print("  Option 2 (Local): Set GROQ_API_KEY environment variable")
        print("  Option 3 (Code): GroqConfig.set_api_key('your-key')")
        return False

    try:
        from langchain_groq import ChatGroq

        llm = ChatGroq(
            model=GroqConfig.DEFAULT_MODEL,
            temperature=0
        )

        response = llm.invoke("Say 'Groq is working!' if you can read this.")
        print(f"✓ Groq connection successful!")
        print(f"Response: {response.content}")
        return True

    except Exception as e:
        print(f"✗ Groq connection failed: {e}")
        return False


if __name__ == "__main__":
    print("Groq Configuration")
    print("=" * 60)

    print("\nAvailable Models:")
    for model_id, info in GroqConfig.MODELS.items():
        print(f"  • {info['name']}")
        print(f"    ID: {model_id}")
        print(f"    {info['description']}")
        print(f"    Context: {info['context_window']} tokens")
        print()

    print("\nTesting connection...")
    test_groq_connection()