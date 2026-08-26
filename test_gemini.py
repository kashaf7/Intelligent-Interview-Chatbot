from dotenv import load_dotenv
from google import genai
import os


# ==========================================
# LOAD .ENV
# ==========================================

load_dotenv()


# ==========================================
# LOAD API KEY
# ==========================================

api_key = os.getenv("GEMINI_API_KEY")


# ==========================================
# CHECK API KEY
# ==========================================

if not api_key:

    print("❌ Gemini API key not found.")

    print(
        "Make sure your .env contains:"
    )

    print(
        "GEMINI_API_KEY=your_key_here"
    )

    exit()


print("✅ Gemini API key loaded successfully.")


# ==========================================
# CREATE GEMINI CLIENT
# ==========================================

try:

    client = genai.Client(
        api_key=api_key
    )

    print("✅ Gemini client created.")

except Exception as e:

    print("❌ Failed to create Gemini client.")

    print("Error type:", type(e).__name__)

    print("Error:", repr(e))

    exit()


# ==========================================
# SEND TEST REQUEST
# ==========================================

try:

    print("\nSending request to Gemini...")

    response = client.models.generate_content(

        model="gemini-3.5-flash-lite",

        contents=(
            "Say hello in one short sentence."
        )
    )


    print("\n" + "=" * 50)

    print("✅ GEMINI API IS WORKING!")

    print("=" * 50)

    print("\n🤖 Gemini Response:")

    print(response.text)


except Exception as e:

    print("\n" + "=" * 50)

    print("❌ GEMINI API REQUEST FAILED")

    print("=" * 50)

    print("\nError type:")

    print(type(e).__name__)

    print("\nError details:")

    print(repr(e))

    print(
        "\n⚠️ Do NOT share your Gemini API key."
    )