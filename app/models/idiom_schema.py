from pydantic import BaseModel

# Data model for the incoming request from Swift
class IdiomRequest(BaseModel):
    idiom: str

# Data model for the outgoing response to Swift
class IdiomResponse(BaseModel):
    explanation: str

# 🆕 Nuevos modelos para la práctica
class PracticeRequest(BaseModel):
    source_language: str  # Idioma del modismo original (ej: "en")
    target_language: str  # Idioma al que se muda (ej: "es")
    target_culture: str   # País/cultura destino (ej: "Spain", "Mexico", "Argentina")

class PracticeScenario(BaseModel):
    scenario: str         # La situación contextualizada
    idiom: str           # El modismo en el idioma original
    source_language: str
    target_language: str
    practice_id: str     # ID único para validar la respuesta después

class PracticeAnswerRequest(BaseModel):
    practice_id: str
    user_answer: str
    idiom: str           # El modismo original
    source_language: str
    target_language: str

class PracticeEvaluation(BaseModel):
    is_correct: bool
    feedback: str
    correct_answer: str
    score: int           # 0-100