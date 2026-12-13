import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

HTML_PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Big Data AI Insight — Tugas UAS</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, sans-serif;
      max-width: 800px;
      margin: 40px auto;
      padding: 0 16px;
      background: #f1f5f9;
      color: #0f172a;
    }
    .card {
      background: #ffffff;
      border: 1px solid #e2e8f0;
      border-radius: 14px;
      padding: 28px;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
    }
    h1 { margin: 0 0 6px; font-size: 1.5rem; }
    .subtitle { color: #64748b; margin: 0 0 20px; font-size: 0.95rem; }
    label { display: block; font-weight: 600; margin: 16px 0 8px; font-size: 0.95rem; }
    select, textarea {
      width: 100%;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      padding: 12px;
      font-size: 0.95rem;
      font-family: inherit;
      background: #fff;
    }
    textarea { min-height: 160px; resize: vertical; line-height: 1.5; }
    .btn-group {
      display: flex;
      gap: 10px;
      margin-top: 16px;
    }
    button {
      padding: 12px 18px;
      border-radius: 8px;
      font-size: 0.95rem;
      font-weight: 600;
      border: none;
      cursor: pointer;
    }
    .btn-primary {
      flex: 1;
      background: #2563eb;
      color: #ffffff;
    }
    .btn-primary:hover { background: #1d4ed8; }
    .btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
    .btn-secondary {
      background: #e2e8f0;
      color: #1e293b;
    }
    .btn-secondary:hover { background: #cbd5e1; }
    .result-box {
      margin-top: 24px;
      padding: 18px;
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-radius: 10px;
      white-space: pre-wrap;
      line-height: 1.6;
      display: none;
    }
    .footer {
      margin-top: 20px;
      text-align: center;
      font-size: 0.85rem;
      color: #64748b;
    }
  </style>
</head>
<body>
  <div class="card">
    <h1>Big Data AI Insight Analyzer</h1>
    <p class="subtitle">Tugas UAS Pengantar Big Data — Analisis Data Otomatis Memanfaatkan Model AI</p>

    <label for="taskType">Pilih Metode Analisis</label>
    <select id="taskType">
      <option value="Ringkasan & Insight Utama">Ringkasan &amp; Insight Utama</option>
      <option value="Analisis Sentimen Pelanggan">Analisis Sentimen Pelanggan</option>
      <option value="Deteksi Tren & Anomali Data">Deteksi Tren &amp; Anomali Data</option>
    </select>

    <label for="dataInput">Masukkan Data Mentah (Teks Ulasan, CSV, atau Catatan Transaksi)</label>
    <textarea id="dataInput" placeholder="Tempelkan kumpulan data teks atau CSV di sini..."></textarea>

    <div class="btn-group">
      <button type="button" class="btn-secondary" id="sampleBtn">Isi Contoh Data</button>
      <button type="button" class="btn-primary" id="submitBtn">Analisis Sekarang</button>
    </div>

    <div id="resultBox" class="result-box"></div>
  </div>

  <div class="footer">Deployed on Vercel • Powered by Python &amp; OpenRouter</div>

  <script>
    const sampleBtn = document.getElementById("sampleBtn");
    const submitBtn = document.getElementById("submitBtn");
    const dataInput = document.getElementById("dataInput");
    const taskType = document.getElementById("taskType");
    const resultBox = document.getElementById("resultBox");

    sampleBtn.addEventListener("click", () => {
      dataInput.value = `Bulan,Total_Transaksi,Rating_Rata2,Catatan_Pelanggan
Januari,420,4.5,"Pengiriman cepat, kemasan rapi"
Februari,480,4.6,"Banyak promo menarik, respon admin ramah"
Maret,390,3.8,"Pengiriman agak terlambat saat jam sibuk, stok sering kosong"
April,550,4.7,"Sistem baru lebih cepat, produk lengkap dan sesuai deskripsi"`;
    });

    submitBtn.addEventListener("click", async () => {
      submitBtn.disabled = true;
      submitBtn.textContent = "Sedang Menganalisis...";
      resultBox.style.display = "block";
      resultBox.textContent = "Memproses data dengan AI Model, mohon tunggu...";

      try {
        const res = await fetch("/api/analyze", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            dataInput: dataInput.value,
            taskType: taskType.value,
          }),
        });
        const data = await res.json();
        resultBox.textContent = data.error ? "Terjadi Kesalahan:\\n" + data.error : data.analysis;
      } catch (err) {
        resultBox.textContent = "Gagal terhubung ke server: " + err.message;
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Analisis Sekarang";
      }
    });
  </script>
</body>
</html>
"""

MODEL_NAME = "meta/muse-ember-1.1:free"


@app.route("/")
def home():
    return HTML_PAGE, 200, {"Content-Type": "text/html; charset=utf-8"}


@app.route("/api/analyze", methods=["POST"])
def analyze():
    body = request.get_json(silent=True) or {}
    data_input = (body.get("dataInput") or "").strip()
    task_type = body.get("taskType") or "Ringkasan & Insight Utama"

    if not data_input:
        return jsonify({"error": "Silakan masukkan data terlebih dahulu."}), 400

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        return jsonify({"error": "OPENROUTER_API_KEY belum diatur di Environment Variables Vercel."}), 500

    prompt = f"""Kamu adalah asisten analisis data untuk mata kuliah Pengantar Big Data.
Jenis Analisis: {task_type}.
Analisis data berikut dalam Bahasa Indonesia secara jelas dan terstruktur menggunakan poin-poin:
1. Ringkasan Data
2. Pola / Tren yang Ditemukan
3. Anomali atau Catatan Penting
4. Kesimpulan / Rekomendasi

DATA:
{data_input}"""

    try:
        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL_NAME,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
            },
            timeout=30,
        )
        result = resp.json()

        if not resp.ok:
            err_msg = (
                result.get("error", {}).get("message")
                if isinstance(result.get("error"), dict)
                else str(result.get("error") or "Gagal memanggil model AI di OpenRouter.")
            )
            return jsonify({"error": err_msg}), resp.status_code

        choices = result.get("choices") or []
        message = choices[0].get("message", {}) if choices else {}
        output_text = (message.get("content") or "").strip() or "Tidak ada hasil analisis."

        return jsonify({"analysis": output_text}), 200
    except Exception as e:
        return jsonify({"error": f"Kesalahan server Python: {str(e)}"}), 500