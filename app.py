from flask import Flask, request, jsonify, send_from_directory
import os
import base64
from dotenv import load_dotenv
import traceback
import requests

load_dotenv()

app = Flask(__name__, static_folder='static', static_url_path='/static')

# For now, using Stability AI (you'll need a Stability AI API key)
# Get free key at: https://platform.stability.ai/
STABILITY_API_KEY = os.environ.get('STABILITY_API_KEY') or os.environ.get('GOOGLE_API_KEY')

if not STABILITY_API_KEY:
    raise RuntimeError('Set STABILITY_API_KEY in .env file')

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json() or {}
    prompt = data.get('prompt', '').strip()
    if not prompt:
        return jsonify(error='prompt required'), 400

    try:
        # Enhance prompt for more natural results
        enhanced_prompt = f"{prompt}, highly detailed, photorealistic, natural lighting, 8k uhd, high quality, sharp focus"
        
        # Negative prompt to avoid common artifacts
        negative_prompt = "cartoon, anime, illustration, painting, drawing, art, sketch, ugly, blurry, low quality, distorted, deformed, disfigured, bad anatomy, watermark, text, signature"
        
        # Call Stability AI API with optimized parameters
        response = requests.post(
            "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image",
            headers={
                "Authorization": f"Bearer {STABILITY_API_KEY}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            json={
                "text_prompts": [
                    {"text": enhanced_prompt, "weight": 1},
                    {"text": negative_prompt, "weight": -1}
                ],
                "cfg_scale": 8,  # Higher = more prompt adherence
                "height": 1024,
                "width": 1024,
                "samples": 1,
                "steps": 50,  # More steps = better quality (30-50 recommended)
                "sampler": "K_DPMPP_2M",  # Good quality sampler
                "style_preset": "photographic"  # For natural/realistic style
            },
            timeout=90
        )
        
        if response.status_code != 200:
            error_msg = response.json().get('message', response.text)
            return jsonify(error=f"API Error: {error_msg}"), response.status_code
        
        response_data = response.json()
        
        # Extract base64 image
        if response_data.get('artifacts') and len(response_data['artifacts']) > 0:
            b64_image = response_data['artifacts'][0]['base64']
            data_url = f"data:image/png;base64,{b64_image}"
            return jsonify(image=data_url)
        
        return jsonify(error="No image generated"), 500
        
    except requests.exceptions.Timeout:
        return jsonify(error="Request timed out. Try again."), 500
    except Exception as e:
        traceback.print_exc()
        return jsonify(error=f"Image generation failed: {str(e)}"), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)