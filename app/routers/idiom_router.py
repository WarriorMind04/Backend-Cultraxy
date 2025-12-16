# app/routes/idiom_routes.py

from flask import Blueprint, request, jsonify
from app.services import gemini_service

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
