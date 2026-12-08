import base64
import zlib
from urllib.parse import urlparse
from flask import Flask, redirect, render_template

app = Flask(__name__)

def is_valid_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False

def decode_url(token):
    padding = "=" * (-len(token) % 4)
    raw_bytes = base64.urlsafe_b64decode(token + padding)
    try:
        return zlib.decompress(raw_bytes).decode("utf-8")
    except Exception:
        return raw_bytes.decode("utf-8")

@app.route("/")
def index():
    return render_template("index.html")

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