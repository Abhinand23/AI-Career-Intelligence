"""
Verification script for testing live communication with the Google Gemini API.
Phase 6, Step 6.2 Verification.
"""

import sys
from google.genai.errors import APIError
from app.services.gemini_service import get_gemini_client, is_gemini_configured


def test_gemini_live_communication():
    print("=" * 60)
    print("Testing Gemini API Communication")
    print("=" * 60)

    # 1. Verify that the API key is configured in backend/.env
    if not is_gemini_configured():
        print("❌ Error: GEMINI_API_KEY is not set in backend/.env.")
        print("Please paste your Gemini API key from Google AI Studio into backend/.env:")
        print("GEMINI_API_KEY=your_actual_key_here")
        sys.exit(1)

    print("✓ GEMINI_API_KEY detected in backend/.env (securely loaded).")

    # 2. Initialize the Google GenAI Client
    try:
        client = get_gemini_client()
        print("✓ Google GenAI client initialized successfully.")
    except Exception as e:
        print(f"❌ Failed to initialize Gemini client: {e}")
        sys.exit(1)

    # 3. Send test prompt to Gemini
    prompt = "Reply with exactly: Gemini connection successful."
    print(f'Sending prompt to Gemini: "{prompt}"...')

    # Fast and currently supported Gemini models on Google AI Studio
    candidate_models = [
        "gemini-3.1-flash-lite",
        "gemini-3.5-flash",
        "gemini-3.8-flash",
    ]

    response_text = None
    used_model = None

    for model_name in candidate_models:
        try:
            print(f"Attempting connection with model '{model_name}'...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            if response and response.text:
                response_text = response.text.strip()
                used_model = model_name
                break
        except APIError as api_err:
            status_code = getattr(api_err, "code", None)
            err_message = str(api_err)

            # Check for invalid key
            if status_code in (400, 403) and ("API_KEY_INVALID" in err_message or "PERMISSION_DENIED" in err_message):
                print("❌ API Key Error: The provided GEMINI_API_KEY appears to be invalid or expired.")
                print("Please check your key at https://aistudio.google.com/ and update backend/.env.")
                sys.exit(1)

            # Check for quota exhausted
            if status_code == 429 or "RESOURCE_EXHAUSTED" in err_message:
                print("❌ Quota Limit Error: Gemini API rate limit or quota exceeded.")
                print("Please wait a moment or check your quota in Google AI Studio.")
                sys.exit(1)

            # Check for temporary service unavailability
            if status_code == 503 or "UNAVAILABLE" in err_message:
                print(f"Model '{model_name}' is temporarily experiencing high server demand (503). Trying fallback model...")
                continue

            # Check for model not found / retired
            if status_code == 404 or "NOT_FOUND" in err_message:
                print(f"Model '{model_name}' not available, trying fallback model...")
                continue

            # Other API error
            print(f"❌ Gemini API returned an error ({status_code}): {api_err.message if hasattr(api_err, 'message') else 'Error'}")
            sys.exit(1)
        except Exception as err:
            print(f"❌ Network or connection error: {type(err).__name__}")
            print("Please check your internet connection and try again.")
            sys.exit(1)

    if not response_text:
        print("❌ Could not receive a valid response from any tested Gemini model.")
        sys.exit(1)

    print("=" * 60)
    print(f"✓ Model used: {used_model}")
    print("Response from Gemini:")
    print("--------------------------------------------------")
    print(response_text)
    print("--------------------------------------------------")
    print("✓ GEMINI API COMMUNICATION TEST PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    test_gemini_live_communication()
