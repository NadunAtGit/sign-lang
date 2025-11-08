from typing import Dict, List, Optional
import json
import os
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain.prompts import PromptTemplate
from langchain.schema import Document
import numpy as np
import asyncio
from dotenv import load_dotenv
load_dotenv()


class TherapistRAGAgent:
    """
    RAG-based agent that acts as a professional speech therapist,
    recommending personalized sign language learning paths.
    Uses Groq LLM (free API) instead of OpenAI.
    """

    def __init__(self, db_manager, knowledge_base_path: str,
                 groq_api_key: str = None, llm_model: str = "llama-3.1-8b-instant"):
        self.db = db_manager
        self.knowledge_base_path = knowledge_base_path

        # Set API key
        if groq_api_key:
            os.environ["GROQ_API_KEY"] = groq_api_key

        # Initialize embeddings
        print("Loading embedding model...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # Initialize vector store for therapy knowledge
        self.vector_store_path = os.path.join(knowledge_base_path, "chroma_db")

        # Initialize or load vector store
        if not os.path.exists(self.vector_store_path):
            print("Creating new vector store...")
            self._initialize_vector_store()
        else:
            print("Loading existing vector store...")

        self.vector_store = Chroma(
            persist_directory=self.vector_store_path,
            embedding_function=self.embeddings
        )

        # Initialize Groq LLM
        print(f"Initializing Groq LLM: {llm_model}...")
        self.llm = ChatGroq(
            model=llm_model,
            temperature=0.3,
            max_tokens=500,
            timeout=10,  # 10 second timeout
            max_retries=1
        )

        # Load therapy knowledge bases
        self.therapy_guidelines = self._load_json("therapy_guidelines.json")
        self.sign_sequences = self._load_json("sign_sequences.json")
        self.developmental_milestones = self._load_json("developmental_milestones.json")
        self.error_patterns = self._load_json("error_patterns.json")

        print("✓ RAG Agent initialized successfully!")

    def _initialize_vector_store(self):
        """Initialize vector store with therapy knowledge"""
        documents = []

        # Load and create documents from therapy guidelines
        try:
            guidelines = self._load_json("therapy_guidelines.json")
            for guideline in guidelines.get('guidelines', []):
                content = f"""
                Title: {guideline['title']}
                Description: {guideline['description']}
                Principles: {', '.join(guideline['principles'])}
                Ages: {guideline['applicable_ages']}
                Disability Types: {', '.join(guideline['disability_types'])}
                Evidence: {guideline['evidence_base']}
                """
                documents.append(Document(
                    page_content=content,
                    metadata={'type': 'guideline', 'id': guideline['id']}
                ))
        except Exception as e:
            print(f"Warning: Could not load therapy_guidelines.json: {e}")

        # Create vector store
        if documents:
            os.makedirs(self.vector_store_path, exist_ok=True)
            Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory=self.vector_store_path
            )
            print(f"✓ Created vector store with {len(documents)} documents")
        else:
            print("⚠ No documents to add to vector store")

    def _load_json(self, filename: str) -> Dict:
        """Load knowledge base JSON file"""
        filepath = os.path.join(self.knowledge_base_path, filename)
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠ Warning: {filename} not found, using empty knowledge base")
            return {}
        except json.JSONDecodeError as e:
            print(f"⚠ Warning: Error parsing {filename}: {e}")
            return {}

    def recommend_next_signs(self, player_id: int, num_recommendations: int = 3) -> List[Dict]:
        """
        Main recommendation function - acts as a professional therapist
        Returns: List of recommended signs with therapeutic reasoning
        """
        # 1. Get comprehensive player context
        context = self.db.get_context_for_recommendation(player_id)

        # 2. Analyze learning patterns
        learning_analysis = self._analyze_learning_patterns(context)

        # 3. Get candidate signs
        candidate_signs = self._get_candidate_signs(context)

        if not candidate_signs:
            print("⚠ No candidate signs available")
            return []

        # 4. Score candidates using therapeutic criteria
        scored_signs = self._score_signs_therapeutically(
            candidate_signs, context, learning_analysis
        )

        # 5. Use RAG to generate therapeutic reasoning
        recommendations = []
        for sign in scored_signs[:num_recommendations]:
            reasoning = self._generate_therapeutic_reasoning(
                sign, context, learning_analysis
            )

            recommendations.append({
                'sign_id': sign['sign_id'],
                'sign_name': sign['sign_name'],
                'difficulty_level': sign['difficulty_level'],
                'category': sign['category'],
                'recommendation_type': sign['rec_type'],
                'priority_score': sign['score'],
                'therapeutic_reasoning': reasoning,
                'expected_outcomes': sign['expected_outcomes'],
                'practice_tips': sign['practice_tips']
            })

            # Save recommendation to database
            self.db.save_recommendation(
                player_id, sign['sign_id'], sign['rec_type'],
                reasoning, sign['score']
            )

        return recommendations

    def _analyze_learning_patterns(self, context: Dict) -> Dict:
        """Analyze player's learning patterns like a therapist would"""
        stats = context['statistics']
        recent_progress = context['recent_progress']
        struggling = context['struggling_signs']

        analysis = {
            'learning_velocity': 'steady',
            'consistency': 'moderate',
            'strength_areas': [],
            'challenge_areas': [],
            'emotional_state': 'engaged',
            'recommended_difficulty': 2,
            'needs_review': False,
            'needs_challenge': False,
            'optimal_session_length': 15
        }

        # Analyze learning velocity
        if stats.get('mastered_count', 0) > 0:
            total_attempts = stats.get('total_attempts', 1)
            velocity = stats['mastered_count'] / max(total_attempts / 10, 1)
            if velocity > 0.5:
                analysis['learning_velocity'] = 'fast'
            elif velocity < 0.2:
                analysis['learning_velocity'] = 'slow'

        # Analyze consistency
        if len(recent_progress) >= 5:
            recent_accuracy = [p.get('accuracy_rate', 0) for p in recent_progress[:5]]
            if recent_accuracy:
                consistency = 1 - np.std(recent_accuracy)
                if consistency > 0.8:
                    analysis['consistency'] = 'high'
                elif consistency < 0.5:
                    analysis['consistency'] = 'low'

        # Identify strength areas
        strength_categories = {}
        for prog in recent_progress:
            if prog.get('mastery_level', 0) >= 4:
                cat = prog.get('category', 'unknown')
                strength_categories[cat] = strength_categories.get(cat, 0) + 1
        analysis['strength_areas'] = list(strength_categories.keys())

        # Identify challenge areas
        if struggling:
            challenge_categories = [s.get('category', 'unknown') for s in struggling]
            analysis['challenge_areas'] = list(set(challenge_categories))

        # Detect if review is needed
        if len(struggling) >= 3:
            analysis['needs_review'] = True
            analysis['recommended_difficulty'] = 1

        # Detect if player needs challenge
        avg_accuracy = stats.get('avg_accuracy', 0)
        if avg_accuracy and avg_accuracy > 0.85 and len(struggling) == 0:
            analysis['needs_challenge'] = True
            age = context['profile'].get('age', 8)
            analysis['recommended_difficulty'] = min(age // 2, 5)

        return analysis

    def _get_candidate_signs(self, context: Dict) -> List[Dict]:
        """Get candidate signs for recommendation"""
        player_id = context['profile']['player_id']
        analysis = self._analyze_learning_patterns(context)

        difficulty_min = max(1, analysis['recommended_difficulty'] - 1)
        difficulty_max = min(5, analysis['recommended_difficulty'] + 1)

        candidates_df = self.db.get_available_signs(
            player_id, (difficulty_min, difficulty_max)
        )

        if candidates_df.empty:
            return []

        return candidates_df.to_dict('records')

    def _score_signs_therapeutically(self, candidates: List[Dict],
                                     context: Dict, analysis: Dict) -> List[Dict]:
        """Score signs using therapeutic criteria"""
        scored_signs = []

        for sign in candidates:
            score = 0
            rec_type = "next_lesson"
            expected_outcomes = []
            practice_tips = []

            # 1. Difficulty appropriateness (25 points)
            diff_delta = abs(sign.get('difficulty_level', 3) - analysis['recommended_difficulty'])
            score += max(0, 25 - diff_delta * 5)

            # 2. Sequential learning (20 points)
            prerequisites = json.loads(sign.get('prerequisites', '[]'))
            if prerequisites:
                mastered_ids = [s['sign_id'] for s in context['mastered_signs']]
                prereq_met = all(p in mastered_ids for p in prerequisites)
                if prereq_met:
                    score += 20
                    expected_outcomes.append("Builds on existing knowledge")
                else:
                    score -= 10
            else:
                score += 15

            # 3. Category variety (15 points)
            recent_categories = [p.get('category', '') for p in context['recent_progress'][:5]]
            if sign.get('category') not in recent_categories:
                score += 15
                expected_outcomes.append("Introduces variety")

            # 4. Motor skill development (20 points)
            motor_complexity = sign.get('motor_complexity', 3)
            if analysis['learning_velocity'] == 'fast' and motor_complexity >= 4:
                score += 20
                rec_type = "challenge"
                expected_outcomes.append("Develops advanced motor skills")
            elif analysis['learning_velocity'] == 'slow' and motor_complexity <= 2:
                score += 20
                expected_outcomes.append("Reinforces basic motor patterns")
            else:
                score += 10

            # 5. Cognitive load balance (10 points)
            cognitive_load = sign.get('cognitive_load', 3)
            if analysis['emotional_state'] == 'frustrated' and cognitive_load <= 2:
                score += 10
                practice_tips.append("Focus on one movement at a time")
            elif analysis['emotional_state'] == 'confident' and cognitive_load >= 4:
                score += 10

            # 6. Age appropriateness (5 points)
            age = context['profile'].get('age', 8)
            category = sign.get('category', '')
            if 5 <= age <= 8 and category in ['alphabet', 'numbers', 'common_words']:
                score += 5
            elif 9 <= age <= 12 and category in ['emotions', 'actions', 'common_words']:
                score += 5

            # 7. Review vs new learning
            if analysis['needs_review']:
                struggling_categories = analysis['challenge_areas']
                if category in struggling_categories:
                    rec_type = "review"
                    score += 15
                    expected_outcomes.append("Reinforces challenging concepts")

            if analysis['needs_challenge']:
                if sign.get('difficulty_level', 1) >= 4:
                    rec_type = "challenge"
                    score += 15

            scored_signs.append({
                **sign,
                'score': score,
                'rec_type': rec_type,
                'expected_outcomes': expected_outcomes,
                'practice_tips': practice_tips
            })

        scored_signs.sort(key=lambda x: x['score'], reverse=True)
        return scored_signs

    import asyncio
    import json
    from langchain_groq import ChatGroq

    def _generate_therapeutic_reasoning(self, sign: dict, context: dict, analysis: dict) -> str:
        """Generate therapeutic reasoning for a recommended sign (with hang protection)."""

        async def _call_llm_async(prompt: str):
            llm = ChatGroq(
                model="llama-3.1-8b-instant",
                temperature=0.3,
                max_tokens=150,
            )
            return await llm.ainvoke(prompt)

        # Build the main prompt
        prompt_template = """You are a professional speech therapist specializing in sign language for children with disabilities.

    Child Profile:
    - Age: {age}
    - Disability: {disability}
    - Learning Style: {learning_style}
    - Progress: {mastered_count} signs mastered, {avg_accuracy:.0%} accuracy
    - Learning Velocity: {learning_velocity}
    - Emotional State: {emotional_state}

    Recommended Sign:
    - Name: {sign_name}
    - Category: {category}
    - Difficulty: {difficulty_level}/5
    - Motor Complexity: {motor_complexity}/5

    Recent Performance:
    {recent_performance}

    Provide 2-3 sentences explaining *why* this sign is a good next step for therapy:
    1. Fit with current development
    2. Skills it reinforces
    3. Why appropriate given recent progress

    Reasoning:"""

        # Create recent performance summary
        recent_perf = "\n".join([
            f"- {p.get('sign_name', 'Unknown')}: {p.get('accuracy_rate', 0):.0%} accuracy, mastery {p.get('mastery_level', 0)}"
            for p in context.get('recent_progress', [])[:3]
        ]) or "No recent practice history"

        # ✅ Safely handle avg_accuracy (avoid NoneType errors)
        avg_acc = context.get('statistics', {}).get('avg_accuracy')
        try:
            avg_acc = float(avg_acc)
        except (TypeError, ValueError):
            avg_acc = 0.0

        # Fill in prompt fields
        prompt = prompt_template.format(
            age=context.get('profile', {}).get('age', 'unknown'),
            disability=context.get('profile', {}).get('disability_type', 'general'),
            learning_style=context.get('profile', {}).get('learning_style', 'visual'),
            mastered_count=context.get('statistics', {}).get('mastered_count', 0),
            avg_accuracy=avg_acc,
            learning_velocity=analysis.get('learning_velocity', 'steady'),
            emotional_state=analysis.get('emotional_state', 'neutral'),
            sign_name=sign.get('sign_name', 'Unknown'),
            category=sign.get('category', 'general'),
            difficulty_level=sign.get('difficulty_level', 3),
            motor_complexity=sign.get('motor_complexity', 3),
            recent_performance=recent_perf
        )

        # Ensure prompt is not too long
        prompt = prompt.strip()[:3000]

        # Call the model safely with timeout
        print(f"🧠 Generating reasoning for '{sign.get('sign_name')}'...")
        try:
            reasoning_future = asyncio.run(asyncio.wait_for(_call_llm_async(prompt), timeout=8))
            reasoning = reasoning_future.content.strip() if hasattr(reasoning_future, "content") else str(
                reasoning_future)
            print("✅ Therapeutic reasoning generated.")
        except asyncio.TimeoutError:
            print("⚠ Timeout: LLM call took too long.")
            reasoning = (
                f"This sign is chosen to maintain steady progress and improve motor coordination. "
                f"It aligns with the child’s learning velocity and emotional readiness."
            )
        except Exception as e:
            print(f"⚠ LLM generation failed: {e}")
            reasoning = (
                f"This sign is recommended based on current learning data. "
                f"Practicing {sign.get('category', 'this sign')} helps strengthen consistency and confidence."
            )

        return reasoning

    def generate_practice_feedback(self, session_data: Dict, context: Dict) -> Dict:
        """Generate therapeutic feedback after a practice session"""
        accuracy = session_data.get('accuracy', 0)
        errors = json.loads(session_data.get('errors_made', '[]'))

        feedback = {
            'encouragement': '',
            'specific_tips': [],
            'next_steps': ''
        }

        # Encouragement based on performance
        if accuracy >= 0.9:
            feedback['encouragement'] = "Excellent work! You're mastering this sign beautifully."
        elif accuracy >= 0.7:
            feedback['encouragement'] = "Great job! You're making solid progress."
        elif accuracy >= 0.5:
            feedback['encouragement'] = "Good effort! Keep practicing, you're improving."
        else:
            feedback['encouragement'] = "That's okay! Learning takes time. Let's try together."

        # Error-specific tips from knowledge base
        if self.error_patterns and 'common_errors' in self.error_patterns:
            for error in errors:
                for category in self.error_patterns['common_errors'].values():
                    if isinstance(category, list):
                        for error_info in category:
                            if error_info.get('error_id', '').split('_')[1] in error:
                                feedback['specific_tips'].append(error_info.get('correction_strategy', ''))
                                break

        # Next steps recommendation
        mastery = context.get('mastery_level', 0)
        if mastery >= 4:
            feedback['next_steps'] = "You've mastered this sign! Ready for a new challenge?"
        elif mastery >= 2:
            feedback['next_steps'] = "Practice a few more times to build confidence."
        else:
            feedback['next_steps'] = "Let's break this down into smaller steps."

        return feedback