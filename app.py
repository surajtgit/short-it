import base64
import zlib
from urllib.parse import urlparse
from flask import Flask, request, jsonify, redirect, render_template

app = Flask(__name__)

def is_valid_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False

def encode_url(long_url):
    compressed = zlib.compress(long_url.encode("utf-8"), level=9)
    return base64.urlsafe_b64encode(compressed).decode("ascii").rstrip("=")

def decode_url(token):
    padding = "=" * (-len(token) % 4)
    compressed = base64.urlsafe_b64decode(token + padding)
    return zlib.decompress(compressed).decode("utf-8")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json() or {}
    long_url = data.get("long_url", "").strip()

    if not is_valid_url(long_url):
        return jsonify({"error": "Please enter a valid URL starting with http:// or https://"}), 400

    token = encode_url(long_url)
    short_url = f"{request.host_url}s/{token}"
    return jsonify({"short_url": short_url, "short_code": token, "long_url": long_url})

# @app.route("/s/<token>")
# def redirect_to_url(token):
#     try:
#         long_url = decode_url(token)
#         if not is_valid_url(long_url):
#             return "Invalid destination URL", 400
#         return redirect(long_url, code=302)
#     except Exception as e:
#         return f"Decode error: {str(e)}", 400

@app.route("/s/<token>")
@app.route("/<token>")
def redirect_to_url(token):
    try:
        long_url = decode_url(token)
        if not is_valid_url(long_url):
            return "Invalid destination URL", 400
        return redirect(long_url, code=302)
    except Exception:
        return "Short URL not found", 404
    
if __name__ == "__main__":
    app.run(debug=True)