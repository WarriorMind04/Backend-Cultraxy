from google import genai
from google.genai import types
from dotenv import load_dotenv
import os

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
            model="models/gemini-2.5-flash",
            config=config,
            contents=prompt
        )

        if not response or not response.text:
            raise ValueError("Empty response from Gemini")

        return response.text
        
    except Exception as e:
        print(f"❌ Error calling Gemini API: {e}")
        raise Exception(f"Failed to get idiom explanation: {str(e)}")