from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import os
import json
from dotenv import load_dotenv
from jsonschema import validate, ValidationError

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

app = Flask(__name__)
CORS(app)

if not GEMINI_API_KEY:
    raise ValueError("Missing GEMINI_API_KEY in environment variables")

genai.configure(api_key=GEMINI_API_KEY)

university_schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "country": {"type": "string"},
        "ranking": {"type": "string"},
        "tuition_fee": {"type": "string"},
        "scholarships": {"type": "array", "items": {"type": "string"}},
        "description": {"type": "string"}
    },
    "required": ["name", "country", "ranking", "tuition_fee", "scholarships", "description"]
}

@app.route("/ask", methods=["POST"])
def ask_ai():
    try:
        user_query = request.json.get("query", "")
        if not user_query:
            return jsonify({"error": "Query is required"}), 400

        # Use Gemini's structured output
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json"
            )
        )

        prompt = f"""
            You are EuroAssist.ai, an assistant helping students explore European public universities.
            Return a JSON object with details about a university that matches:
            {json.dumps(university_schema, indent=2)}
            User Query: "{user_query}"
        """

        response = model.generate_content(prompt)
        print(f"Response {response.candidates[0].content.parts[0].text}")
        # Directly parse JSON from response
        data = json.loads(response.candidates[0].content.parts[0].text)

        # Validate JSON
        # validate(instance=data, schema=university_schema)

        return jsonify(data)

    except ValidationError as e:
        return jsonify({"error": "JSON validation failed", "details": str(e)}), 500
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON from model"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
