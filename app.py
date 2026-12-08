import os
import secrets
import string
from urllib.parse import urlparse
import requests
from flask import Flask, request, jsonify, redirect, render_template

app = Flask(__name__)

REDIS_URL = os.environ.get("UPSTASH_REDIS_REST_URL") or os.environ.get("KV_REST_API_URL")
REDIS_TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN") or os.environ.get("KV_REST_API_TOKEN")
LOCAL_FALLBACK = {}

ALPHABET = string.ascii_letters + string.digits

def generate_code(length=6):
    return "".join(secrets.choice(ALPHABET) for _ in range(length))

def is_valid_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False

def redis_cmd(*args):
    if not REDIS_URL or not REDIS_TOKEN:
        return None
    res = requests.post(
        REDIS_URL,
        headers={"Authorization": f"Bearer {REDIS_TOKEN}"},
        json=list(args),
        timeout=5,
    )
    res.raise_for_status()
    return res.json().get("result")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json() or {}
    long_url = data.get("long_url", "").strip()

    if not long_url:
        return jsonify({"error": "Please enter a URL."}), 400
    if not long_url.startswith(("http://", "https://")):
        long_url = "https://" + long_url
    if not is_valid_url(long_url):
        return jsonify({"error": "Please enter a valid web address."}), 400

    code = None
    for _ in range(10):
        candidate = generate_code(6)
        if REDIS_URL and REDIS_TOKEN:
            existing = redis_cmd("GET", f"url:{candidate}")
            if not existing:
                redis_cmd("SET", f"url:{candidate}", long_url)
                redis_cmd("SET", f"clicks:{candidate}", 0)
                code = candidate
                break
        else:
            if candidate not in LOCAL_FALLBACK:
                LOCAL_FALLBACK[candidate] = {"long_url": long_url, "clicks": 0}
                code = candidate
                break

    if not code:
        return jsonify({"error": "Could not generate a unique code. Try again."}), 500

    base_url = "https://short-it-peach.vercel.app"
    short_url = f"{base_url}/s/{code}"
    return jsonify({"short_url": short_url, "short_code": code, "long_url": long_url, "clicks": 0})

@app.route("/s/<code>")
def redirect_to_url(code):
    if REDIS_URL and REDIS_TOKEN:
        long_url = redis_cmd("GET", f"url:{code}")
        if not long_url:
            return "Short URL not found", 404
        redis_cmd("INCR", f"clicks:{code}")
        return redirect(long_url, code=302)

    item = LOCAL_FALLBACK.get(code)
    if not item:
        return "Short URL not found", 404
    item["clicks"] += 1
    return redirect(item["long_url"], code=302)

if __name__ == "__main__":
    app.run(debug=True)