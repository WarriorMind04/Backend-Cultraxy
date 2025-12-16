from app.services.gemini_service import get_idiom_explanation

try:
    print("🧪 Testing Gemini API...")
    result = get_idiom_explanation("Camaron que se duerme se lo lleva la corriente")
    print("✅ Success!")
    print("=" * 50)
    print(result)
    print("=" * 50)
except Exception as e:
    print(f"❌ Error: {e}")