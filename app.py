import secrets
import string
from urllib.parse import urlparse
from flask import Flask, request, jsonify, redirect, render_template
from db import get_db, init_db

app = Flask(__name__)

# Create database.sqlite and the urls table when the app starts
init_db()

def generate_short_code(length=6):
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))

def is_valid_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False

# 1. Serve the main webpage
@app.route("/")
def index():
    return render_template("index.html")

# 2. API endpoint to create a short link
@app.route("/api/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json() or {}
    long_url = data.get("long_url", "").strip()

    if not is_valid_url(long_url):
        return jsonify({"error": "Please enter a valid URL starting with http:// or https://"}), 400

    conn = get_db()
    # Keep generating until we get a code that isn't already in the database
    short_code = generate_short_code()
    while conn.execute("SELECT 1 FROM urls WHERE short_code = ?", (short_code,)).fetchone():
        short_code = generate_short_code()

    conn.execute(
        "INSERT INTO urls (short_code, long_url) VALUES (?, ?)",
        (short_code, long_url),
    )
    conn.commit()
    conn.close()

    short_url = f"{request.host_url}{short_code}"
    return jsonify({"short_url": short_url, "short_code": short_code})

# 3. Redirect short link to original URL and track clicks
@app.route("/<short_code>")
def redirect_to_url(short_code):
    conn = get_db()
    row = conn.execute(
        "SELECT long_url FROM urls WHERE short_code = ?", (short_code,)
    ).fetchone()

    if not row:
        conn.close()
        return "Short URL not found", 404

    conn.execute(
        "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (short_code,)
    )
    conn.commit()
    conn.close()

    return redirect(row["long_url"], code=302)

if __name__ == "__main__":
    app.run(debug=True)