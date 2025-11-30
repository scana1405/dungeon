import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
print(f"🔑 Kullanılan API Key (İlk 5 hane): {api_key[:5]}...")

genai.configure(api_key=api_key)

# En güvenli, en temel model
model = genai.GenerativeModel('gemini-2.0-flash-lite')

try:
    print("📡 Google'a istek gönderiliyor...")
    response = model.generate_content("Bana sadece 'Çalışıyor' yaz.")
    print(f"✅ CEVAP GELDİ: {response.text}")
except Exception as e:
    print(f"❌ HATA OLUŞTU:\n{e}")