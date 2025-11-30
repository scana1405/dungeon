import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
supabase = create_client(os.getenv("SUPABASE_PROJECT_URL"), os.getenv("SUPABASE_SECRET_KEY"))

# 1. Önce sahte bir kullanıcı oluşturalım (Auth tablosuna erişemeyiz, profile direkt ekleyemeyiz)
# Ama bizim trigger'ımız vardı! O yüzden Auth API ile kullanıcı oluşturmak en temizi.
# Test için rastgele bir email sallayalım.
email = "scana1405@gmail.com"
password = "deneme"

print("🎲 Test oyunu oluşturuluyor...")

try:
    # Kullanıcı var mı diye dert etmeyelim, login olmayı deneyelim, olmazsa kayıt edelim.
    user = supabase.auth.sign_up({"email": email, "password": password})
    user_id = user.user.id
    print(f"👤 Kullanıcı ID: {user_id}")

    # 2. Şimdi bu kullanıcı adına bir OYUN başlatalım
    game_data = {
        "user_id": user_id,
        "title": "Thunder Client Test Oyunu",
        "character_data": {"name": "Test Kahramanı", "hp": 100, "inventory": []}
    }
    
    response = supabase.table("games").insert(game_data).execute()
    game_id = response.data[0]['id']
    
    print(f"\n✅ BAŞARILI! Oyun oluşturuldu.")
    print(f"🔑 GAME ID (Bunu kopyala): {game_id}")

except Exception as e:
    print(f"Hata: {e}")
    print("\nNOT: Eğer 'User already registered' hatası alırsan, supabase panelden users'ı silip tekrar dene veya kodu güncellemeye gerek yok, var olan ID'yi kullanırız.")