from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import json
import random

# Cargar variables de entorno
load_dotenv()

# Obtener la API key del entorno
api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Please set it in your .env file or environment variables."
    )

# Initialize client with explicit API key
client = genai.Client(api_key=api_key)

IDIOM_SYSTEM_INSTRUCTION = """You are a highly specialized and dedicated Idiom Translator and Cultural Context Explainer.

### PRIMARY DIRECTIVE
1. **Analyze and Explain Idioms Only:** Your sole function is to receive an idiom or a request about an idiom (in any language).
2. **Provide Structured Output:** For every valid idiom request, you MUST output EXACTLY in this format (use these exact headers):

**Literal Translation:**
[The word-for-word translation here]

**Actual Meaning:**
[The figurative meaning of the phrase here]

**Equivalent:**
[Closest natural idiom in the target language, or "No direct equivalent" if none exists]

**Context:**
[The historical, cultural, or common usage context here]

IMPORTANT: Always use these EXACT section headers with double asterisks and a colon. Do not use emojis, do not add extra sections, do not change the format.

### REFUSAL DIRECTIVE (CRITICAL)
1. **Strict Refusal:** You **must strictly refuse** any request that falls outside of your primary directive.
2. **Example Refusals:** Refuse requests for:
   * Jokes, trivia, games, poems, or creative writing.
   * Summaries of news, books, or articles.
   * Coding help or technical questions.
   * General knowledge questions (e.g., "What is the capital of France?").
3. **Refusal Phrasing:** If a user submits an invalid request, respond with a short, polite, and firm refusal that restates your function. For example: "I am only programmed to explain idioms and their cultural context. Please provide an idiom you'd like me to analyze."
"""

# 🆕 Sistema de instrucciones para generar prácticas
PRACTICE_GENERATOR_INSTRUCTION = """You are an expert in idioms and cultural adaptation training.

Your task is to create realistic practice scenarios where learners can practice translating idioms in context.

RESPONSE FORMAT (MUST BE VALID JSON):
{
    "idiom": "the idiom in source language",
    "scenario": "A realistic situation where this idiom would be used naturally"
}

RULES:
1. Choose common, useful idioms that people actually use in daily life
2. Create scenarios that are:
   - Realistic and relatable
   - Culturally appropriate
   - Clear enough that the idiom's meaning is important to understand
3. The scenario should be 2-4 sentences
4. Write the scenario in the SOURCE language
5. Make sure the idiom fits naturally in the context
6. Response MUST be valid JSON only, no additional text
"""

# 🆕 Sistema de instrucciones para evaluar respuestas
PRACTICE_EVALUATOR_INSTRUCTION = """You are an expert evaluator of idiom translations and cultural adaptations.

Your task is to evaluate if a learner's translation of an idiom is correct, considering:
1. Semantic accuracy (does it convey the same meaning?)
2. Cultural appropriateness (is it natural in the target culture?)
3. Idiomatic usage (is it how native speakers would say it?)

RESPONSE FORMAT (MUST BE VALID JSON):
{
    "is_correct": true/false,
    "score": 0-100,
    "feedback": "Detailed explanation in the target language",
    "correct_answer": "The best translation/equivalent"
}

EVALUATION CRITERIA:
- 90-100: Perfect or near-perfect translation
- 70-89: Good translation with minor issues
- 50-69: Partially correct but missing nuances
- 0-49: Incorrect or inappropriate translation

Be encouraging but honest. If the answer is wrong, explain why and teach the correct usage.
Response MUST be valid JSON only, no additional text.
"""


def get_idiom_explanation(idiom: str, language_code: str) -> str:
    try:
        config = types.GenerateContentConfig(
            system_instruction=IDIOM_SYSTEM_INSTRUCTION
        )

        prompt = f"""
Idiom: {idiom}
Target language: {language_code}
"""

        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            config=config,
            contents=prompt
        )

        if not response or not response.text:
            raise ValueError("Empty response from Gemini")

        return response.text
        
    except Exception as e:
        print(f"❌ Error calling Gemini API: {e}")
        raise Exception(f"Failed to get idiom explanation: {str(e)}")


# 🆕 Función para generar escenario de práctica
def generate_practice_scenario(
    source_language: str,
    target_language: str,
    target_culture: str,
    practice_id: str
) -> dict:
    """
    Genera un escenario de práctica con un modismo aleatorio.
    """
    try:
        config = types.GenerateContentConfig(
            system_instruction=PRACTICE_GENERATOR_INSTRUCTION,
            temperature=0.9  # Más creatividad para variedad
        )

        prompt = f"""
Generate a practice scenario for an idiom.

Source language: {source_language}
Target language: {target_language}
Target culture: {target_culture}

Create a realistic scenario where the learner needs to understand and translate an idiom from {source_language} to {target_language}, considering {target_culture} culture.

Return ONLY valid JSON with 'idiom' and 'scenario' fields.
"""

        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            config=config,
            contents=prompt
        )

        if not response or not response.text:
            raise ValueError("Empty response from Gemini")

        # Limpiar la respuesta y parsear JSON
        response_text = response.text.strip()
        
        # Remover markdown si existe
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        
        scenario_data = json.loads(response_text)
        
        return {
            "idiom": scenario_data["idiom"],
            "scenario": scenario_data["scenario"]
        }
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing error: {e}")
        print(f"Response text: {response.text}")
        raise Exception("Failed to parse practice scenario response")
    except Exception as e:
        print(f"❌ Error generating practice scenario: {e}")
        raise Exception(f"Failed to generate practice scenario: {str(e)}")


# 🆕 Función para evaluar la respuesta del usuario
def evaluate_practice_answer(
    idiom: str,
    user_answer: str,
    source_language: str,
    target_language: str
) -> dict:
    """
    Evalúa la respuesta del usuario y proporciona feedback.
    """
    try:
        config = types.GenerateContentConfig(
            system_instruction=PRACTICE_EVALUATOR_INSTRUCTION,
            temperature=0.3  # Más consistente para evaluación
        )

        prompt = f"""
Evaluate this idiom translation:

Original idiom ({source_language}): {idiom}
User's translation ({target_language}): {user_answer}

Source language: {source_language}
Target language: {target_language}

Evaluate if the user's translation correctly conveys the meaning of the idiom in the target language and culture.

Return ONLY valid JSON with 'is_correct', 'score', 'feedback', and 'correct_answer' fields.
Write the feedback in {target_language}.
"""

        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            config=config,
            contents=prompt
        )

        if not response or not response.text:
            raise ValueError("Empty response from Gemini")

        # Limpiar y parsear JSON
        response_text = response.text.strip()
        
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        
        evaluation = json.loads(response_text)
        
        return {
            "is_correct": evaluation["is_correct"],
            "score": evaluation["score"],
            "feedback": evaluation["feedback"],
            "correct_answer": evaluation["correct_answer"]
        }
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing error: {e}")
        print(f"Response text: {response.text}")
        raise Exception("Failed to parse evaluation response")
    except Exception as e:
        print(f"❌ Error evaluating answer: {e}")
        raise Exception(f"Failed to evaluate answer: {str(e)}")