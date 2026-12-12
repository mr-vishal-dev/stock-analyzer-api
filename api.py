from flask import Flask,request,jsonify
from google import genai
from flask_cors import CORS
from dotenv import load_dotenv
import os
import json
app=Flask(__name__)
CORS(app)
load_dotenv()

api_key=os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")

client=genai.Client(api_key=api_key)
@app.route("/")
def home():
    return "stock analyzer flask api is running"

@app.route("/stockanalysis",methods=["POST"])
def analysis():
    try:
        data=request.get_json()

        if not data or not isinstance(data,dict):
            return jsonify({
                "success":False,
                "message":"invalid json"
            }),400
        
        stock_name=data.get("stock_name")

        if not isinstance(stock_name,str) or not stock_name.strip():
            return jsonify({
                "success":False,
                "message":"enter stock name"
            })


        prompt = f"""
        You are a professional stock market analysis assistant.

        Analyze the following company: {stock_name.strip()}

        Your task is to provide a structured stock analysis and
        investment recommendation.

        Return ONLY a valid JSON object. Do not include Markdown,
        code fences, or explanations outside the JSON.

        Use this exact JSON structure:

        {{
            "stock_name": "{stock_name.strip()}",
            "recommendation": "BUY / HOLD / SELL",
            "company_overview": "Brief company description",
            "market_outlook": "Positive / Neutral / Negative",
            "fundamental_analysis": {{
                "business_performance": "Analysis",
                "growth_opportunities": [
                    "Opportunity 1",
                    "Opportunity 2"
                ],
                "risk_factors": [
                    "Risk 1",
                    "Risk 2"
                ]
            }},
            "technical_analysis": {{
                "trend": "Bullish / Bearish / Sideways / Unknown",
                "momentum": "Strong / Moderate / Weak / Unknown"
            }},
            "risk_level": "Low / Medium / High / Unknown",
            "investment_suitability": "Suitable / Not Suitable / Requires Further Analysis",
            "reason_for_recommendation": "Explain why this recommendation was made",
            "key_observations": [
                "Observation 1",
                "Observation 2"
            ],
            "data_limitations": [
                "Mention unavailable or unverified information"
            ],
            "disclaimer": "This is educational information, not financial advice."
        }}

        Important rules:

        1. Do not invent stock prices, financial figures, RSI,
           company news or market data.
        2. Do not claim to have analyzed technical indicators
           without receiving actual technical data.
        3. If reliable data is unavailable, use Unknown or
           Requires Further Analysis.
        4. Base recommendations only on verified information.
        5. Return valid JSON with double quotes.
        """

        response=client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )
        jsondata=json.loads(response.text)
        return jsonify({
            "success":True,
            "stock_name":stock_name,
            "message":jsondata
        }),200
    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to generate stock analysis"
        }),500

if __name__ == "__main__":
    app.run(debug=True)