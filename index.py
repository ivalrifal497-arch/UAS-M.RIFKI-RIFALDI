import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(BASE_DIR, "..", "templates", "index.html")


@app.route("/")
def home():
    try:
        with open(HTML_PATH, "r", encoding="utf-8") as f:
            return f.read(), 200, {"Content-Type": "text/html; charset=utf-8"}
    except Exception as e:
        return f"Gagal memuat halaman: {str(e)}", 500


@app.route("/api/analyze", methods=["POST"])
def analyze():
    body = request.get_json(silent=True) or {}
    data_input = (body.get("dataInput") or "").strip()
    task_type = body.get("taskType") or "Ringkasan & Insight Utama"

    if not data_input:
        return jsonify({"error": "Silakan masukkan data terlebih dahulu."}), 400

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "GEMINI_API_KEY belum diatur di Environment Variables Vercel."}), 500

    prompt = f"""Kamu adalah asisten analisis data untuk mata kuliah Pengantar Big Data.
Jenis Analisis: {task_type}.
Analisis data berikut dalam Bahasa Indonesia secara jelas dan terstruktur menggunakan poin-poin:
1. Ringkasan Data
2. Pola / Tren yang Ditemukan
3. Anomali atau Catatan Penting
4. Kesimpulan / Rekomendasi

DATA:
{data_input}"""

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )

    try:
        resp = requests.post(
            url,
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        result = resp.json()

        if not resp.ok:
            err_msg = result.get("error", {}).get("message", "Gagal memanggil AI model.")
            return jsonify({"error": err_msg}), resp.status_code

        candidates = result.get("candidates") or []
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        output_text = parts[0].get("text", "Tidak ada hasil analisis.") if parts else "Tidak ada hasil analisis."

        return jsonify({"analysis": output_text}), 200
    except Exception as e:
        return jsonify({"error": f"Kesalahan server Python: {str(e)}"}), 500