# app/routes/idiom_routes.py

from flask import Blueprint, request, jsonify
from app.services import gemini_service
import uuid

idiom_bp = Blueprint("idiom", __name__)

@idiom_bp.route("/explain_idiom", methods=["POST"])
def explain_idiom_endpoint():
    """
    Handles POST requests from the Swift app to get an idiom explanation.
    Expected JSON:
    {
        "idiom": "break the ice",
        "language": "es"
    }
    """

    if not request.is_json:
        return jsonify({"error": "Missing JSON in request"}), 400

    data = request.get_json()

    idiom_text = data.get("idiom")
    language_code = data.get("language", "en")  # 👈 DEFAULT SAFE

    if not idiom_text:
        return jsonify({"error": "Missing 'idiom' field in request body"}), 400

    try:
        # 🔹 Llamada correcta al servicio con idioma
        explanation_text = gemini_service.get_idiom_explanation(
            idiom_text,
            language_code
        )

        # 🔹 RESPUESTA JSON SIEMPRE VÁLIDA
        return jsonify({
            "explanation": explanation_text
        }), 200

    except Exception as e:
        print("❌ AI service error:", e)

        # 🔹 RESPUESTA JSON AÚN EN ERROR
        return jsonify({
            "explanation": "",
            "error": "Internal server error while processing the request"
        }), 500

# 🆕 ENDPOINT PARA GENERAR PRÁCTICA
@idiom_bp.route("/practice/generate", methods=["POST"])
def generate_practice_endpoint():
    """
    Genera un escenario de práctica con un modismo.
    Expected JSON:
    {
        "source_language": "en",
        "target_language": "es",
        "target_culture": "Mexico"
    }
    """
    if not request.is_json:
        return jsonify({"error": "Missing JSON in request"}), 400

    data = request.get_json()

    source_lang = data.get("source_language")
    target_lang = data.get("target_language")
    target_culture = data.get("target_culture")

    if not all([source_lang, target_lang, target_culture]):
        return jsonify({
            "error": "Missing required fields: source_language, target_language, target_culture"
        }), 400

    try:
        # Generar ID único para esta práctica
        practice_id = str(uuid.uuid4())
        
        scenario_data = gemini_service.generate_practice_scenario(
            source_language=source_lang,
            target_language=target_lang,
            target_culture=target_culture,
            practice_id=practice_id
        )

        return jsonify({
            "practice_id": practice_id,
            "scenario": scenario_data["scenario"],
            "idiom": scenario_data["idiom"],
            "source_language": source_lang,
            "target_language": target_lang
        }), 200

    except Exception as e:
        print("❌ Error generating practice:", e)
        return jsonify({
            "error": "Internal server error while generating practice"
        }), 500


# 🆕 ENDPOINT PARA EVALUAR RESPUESTA
@idiom_bp.route("/practice/evaluate", methods=["POST"])
def evaluate_practice_endpoint():
    """
    Evalúa la respuesta del usuario.
    Expected JSON:
    {
        "practice_id": "uuid-here",
        "user_answer": "romper el hielo",
        "idiom": "break the ice",
        "source_language": "en",
        "target_language": "es"
    }
    """
    if not request.is_json:
        return jsonify({"error": "Missing JSON in request"}), 400

    data = request.get_json()

    practice_id = data.get("practice_id")
    user_answer = data.get("user_answer")
    idiom = data.get("idiom")
    source_lang = data.get("source_language")
    target_lang = data.get("target_language")

    if not all([practice_id, user_answer, idiom, source_lang, target_lang]):
        return jsonify({
            "error": "Missing required fields"
        }), 400

    try:
        evaluation = gemini_service.evaluate_practice_answer(
            idiom=idiom,
            user_answer=user_answer,
            source_language=source_lang,
            target_language=target_lang
        )

        return jsonify({
            "is_correct": evaluation["is_correct"],
            "feedback": evaluation["feedback"],
            "correct_answer": evaluation["correct_answer"],
            "score": evaluation["score"]
        }), 200

    except Exception as e:
        print("❌ Error evaluating practice:", e)
        return jsonify({
            "error": "Internal server error while evaluating answer"
        }), 500