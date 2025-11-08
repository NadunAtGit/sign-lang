"""
Add Initial Signs to Database
Run this ONCE to populate your database with signs
RAG will then recommend from these signs
"""

from rag_system.database.db_manager import SignLanguageDBManager


def add_asl_alphabet_signs(db):
    """Add A-Z alphabet signs"""
    print("\n📚 Adding ASL Alphabet Signs (A-Z)...")

    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for i, letter in enumerate(alphabet, 1):
        sign_data = {
            'sign_name': letter,
            'category': 'alphabet',
            'difficulty_level': 2 if letter in 'AEIOU' else 3,  # Vowels easier
            'hand_shape': f'{letter}_hand_shape',
            'movement_type': 'static',
            'body_part_involved': 'one_hand',
            'cognitive_load': 2,
            'motor_complexity': 2 if letter in 'ABCLO' else 3,
            'prerequisites': [],
            'description': f'ASL sign for letter {letter}',
            'video_path': f'data/media/signs/{letter}.mp4',
            'image_path': f'data/media/signs/{letter}.png'
        }

        sign_id = db.add_sign_to_knowledge_base(sign_data)
        print(f"  ✓ Added: {letter} (ID: {sign_id})")

    print(f"✅ Added {len(alphabet)} alphabet signs!")


def add_common_words(db):
    """Add common word signs"""
    print("\n📚 Adding Common Word Signs...")

    common_words = [
        # Greetings (Easy)
        {'name': 'hello', 'category': 'greetings', 'difficulty': 1,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 1, 'motor': 1,
         'description': 'Wave hand near face'},

        {'name': 'goodbye', 'category': 'greetings', 'difficulty': 1,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 1, 'motor': 1,
         'description': 'Wave hand away'},

        {'name': 'thank_you', 'category': 'common_words', 'difficulty': 2,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 2, 'motor': 2,
         'description': 'Hand touches chin and moves forward'},

        {'name': 'please', 'category': 'common_words', 'difficulty': 2,
         'movement': 'circular', 'hands': 'one_hand', 'cognitive': 2, 'motor': 2,
         'description': 'Flat hand circles on chest'},

        # Basic needs (Easy)
        {'name': 'help', 'category': 'basic_needs', 'difficulty': 2,
         'movement': 'dynamic', 'hands': 'two_hands', 'cognitive': 2, 'motor': 3,
         'description': 'Fist on palm, both lift upward'},

        {'name': 'eat', 'category': 'basic_needs', 'difficulty': 1,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 1, 'motor': 1,
         'description': 'Hand to mouth repeatedly'},

        {'name': 'drink', 'category': 'basic_needs', 'difficulty': 1,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 1, 'motor': 1,
         'description': 'C-hand to mouth like holding cup'},

        {'name': 'water', 'category': 'basic_needs', 'difficulty': 2,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 2, 'motor': 2,
         'description': 'W-hand taps chin twice'},

        # Yes/No (Very Easy)
        {'name': 'yes', 'category': 'common_words', 'difficulty': 1,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 1, 'motor': 1,
         'description': 'Fist nods up and down'},

        {'name': 'no', 'category': 'common_words', 'difficulty': 1,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 1, 'motor': 1,
         'description': 'Index and middle finger close like talking'},

        # Family (Medium)
        {'name': 'mother', 'category': 'family', 'difficulty': 2,
         'movement': 'static', 'hands': 'one_hand', 'cognitive': 2, 'motor': 2,
         'description': 'Thumb of open hand on chin'},

        {'name': 'father', 'category': 'family', 'difficulty': 2,
         'movement': 'static', 'hands': 'one_hand', 'cognitive': 2, 'motor': 2,
         'description': 'Thumb of open hand on forehead'},

        # Emotions (Medium)
        {'name': 'happy', 'category': 'emotions', 'difficulty': 2,
         'movement': 'dynamic', 'hands': 'one_hand', 'cognitive': 2, 'motor': 2,
         'description': 'Flat hand brushes up chest twice'},

        {'name': 'sad', 'category': 'emotions', 'difficulty': 2,
         'movement': 'dynamic', 'hands': 'two_hands', 'cognitive': 2, 'motor': 2,
         'description': 'Open hands move down face'},

        # More/Less (Easy)
        {'name': 'more', 'category': 'common_words', 'difficulty': 1,
         'movement': 'dynamic', 'hands': 'two_hands', 'cognitive': 1, 'motor': 2,
         'description': 'Fingertips tap together repeatedly'},

        {'name': 'finished', 'category': 'common_words', 'difficulty': 2,
         'movement': 'dynamic', 'hands': 'two_hands', 'cognitive': 2, 'motor': 3,
         'description': 'Open hands flip over and spread apart'},
    ]

    for word in common_words:
        sign_data = {
            'sign_name': word['name'],
            'category': word['category'],
            'difficulty_level': word['difficulty'],
            'hand_shape': f"{word['name']}_hand_shape",
            'movement_type': word['movement'],
            'body_part_involved': word['hands'],
            'cognitive_load': word['cognitive'],
            'motor_complexity': word['motor'],
            'prerequisites': [],
            'description': word['description'],
            'video_path': f"data/media/signs/{word['name']}.mp4",
            'image_path': f"data/media/signs/{word['name']}.png"
        }

        sign_id = db.add_sign_to_knowledge_base(sign_data)
        print(f"  ✓ Added: {word['name']} (ID: {sign_id}, Difficulty: {word['difficulty']})")

    print(f"✅ Added {len(common_words)} common word signs!")


def add_numbers(db):
    """Add number signs 0-20"""
    print("\n📚 Adding Number Signs (0-20)...")

    for num in range(21):
        difficulty = 1 if num <= 5 else (2 if num <= 10 else 3)

        sign_data = {
            'sign_name': str(num),
            'category': 'numbers',
            'difficulty_level': difficulty,
            'hand_shape': f'number_{num}',
            'movement_type': 'static',
            'body_part_involved': 'one_hand' if num <= 5 else 'two_hands',
            'cognitive_load': difficulty,
            'motor_complexity': difficulty,
            'prerequisites': [] if num == 0 else [],  # Could add sequential prerequisites
            'description': f'ASL sign for number {num}',
            'video_path': f'data/media/signs/num_{num}.mp4',
            'image_path': f'data/media/signs/num_{num}.png'
        }

        sign_id = db.add_sign_to_knowledge_base(sign_data)
        print(f"  ✓ Added: {num} (ID: {sign_id})")

    print(f"✅ Added 21 number signs!")


def verify_signs_added(db):
    """Verify signs were added to database"""
    print("\n🔍 Verifying signs in database...")

    with db.get_connection() as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM signs")
        total_signs = cursor.fetchone()[0]

        cursor = conn.execute("""
            SELECT category, COUNT(*) as count 
            FROM signs 
            GROUP BY category 
            ORDER BY count DESC
        """)
        categories = cursor.fetchall()

    print(f"\n✅ Total signs in database: {total_signs}")
    print("\n📊 Signs by category:")
    for cat, count in categories:
        print(f"  • {cat}: {count} signs")

    return total_signs > 0


def main():
    """Main function to populate database"""
    print("\n" + "=" * 70)
    print("🎯 ADDING SIGNS TO DATABASE FOR RAG SYSTEM")
    print("=" * 70)
    print("\nThis will add signs to your database so RAG can recommend them.")
    print("Run this ONCE to populate your database.\n")

    # Initialize database
    print("📡 Connecting to database...")
    db = SignLanguageDBManager()

    if not db.connection_verified:
        print("❌ Database connection failed!")
        return

    print("✅ Database connected!")

    # Check if signs already exist
    with db.get_connection() as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM signs")
        existing_count = cursor.fetchone()[0]

    if existing_count > 0:
        print(f"\n⚠️  Database already has {existing_count} signs!")
        response = input("Do you want to add more signs? (y/n): ")
        if response.lower() != 'y':
            print("Cancelled.")
            return

    # Ask what to add
    print("\n" + "=" * 70)
    print("What signs do you want to add?")
    print("=" * 70)
    print("\n1. ASL Alphabet (A-Z) - 26 signs")
    print("2. Common Words (hello, thank you, help, etc.) - 16 signs")
    print("3. Numbers (0-20) - 21 signs")
    print("4. All of the above - 63 signs")
    print("5. Cancel")

    choice = input("\nChoice: ").strip()

    if choice == "1":
        add_asl_alphabet_signs(db)
    elif choice == "2":
        add_common_words(db)
    elif choice == "3":
        add_numbers(db)
    elif choice == "4":
        add_asl_alphabet_signs(db)
        add_common_words(db)
        add_numbers(db)
    else:
        print("Cancelled.")
        return

    # Verify
    if verify_signs_added(db):
        print("\n" + "=" * 70)
        print("✅ SUCCESS! SIGNS ADDED TO DATABASE")
        print("=" * 70)
        print("\n🎮 You can now play the game!")
        print("   RAG will recommend signs from your database.")
        print("\n📝 Next steps:")
        print("   1. Make sure backend is running: python backend/main.py")
        print("   2. Run the game: python pure_rag_game.py")
        print("\n" + "=" * 70)
    else:
        print("\n❌ No signs were added!")


if __name__ == "__main__":
    main()