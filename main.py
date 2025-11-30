from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from groq import Groq
from supabase import create_client, Client
from dotenv import load_dotenv
import os
import json

# --- AYARLAR ---
load_dotenv()

# Groq İstemcisi
client = Groq(
    api_key=os.environ.get("GROQ_API_KEY"),
)

# Supabase İstemcisi
supabase: Client = create_client(os.getenv("SUPABASE_PROJECT_URL"), os.getenv("SUPABASE_SECRET_KEY"))

app = FastAPI()

class PlayerMove(BaseModel):
    game_id: str
    message: str

@app.post("/chat")
async def chat_with_llama(move: PlayerMove):
    try:
        # 1. Kullanıcı Mesajını DB'ye Kaydet
        supabase.table("messages").insert({
            "game_id": move.game_id,
            "role": "user",
            "content": move.message
        }).execute()

        # 2. Geçmişi Çek (Context)
        history_response = supabase.table("messages")\
            .select("role, content")\
            .eq("game_id", move.game_id)\
            .order("created_at", desc=True)\
            .limit(10)\
            .execute()
        
        history_msgs = history_response.data[::-1]
        
        # Llama 3 için Mesaj Listesini Hazırla
        messages_payload = [
            {
                "role": "system", 
                "content": """
                Sen fantastik bir FRP oyununda 'Dungeon Master'sın.
                
                GÖREVİN:
                1. Oyuncunun hareketine göre hikayeyi devam ettir.
                2. SADECE geçerli bir JSON objesi döndür. Başka hiçbir şey yazma.
                
                JSON FORMATI:
                {
                    "content": "Hikaye anlatımı (kısa ve sürükleyici)...",
                    "metadata": {
                        "damage_taken": 0,
                        "sound_effect": "...",
                        "background": "..."
                    }
                }
                """
            }
        ]

        for msg in history_msgs:
            messages_payload.append({
                "role": msg['role'],
                "content": msg['content']
            })

        # Son mesajı ekle (Garanti olsun diye)
        messages_payload.append({"role": "user", "content": move.message})

        # 3. Groq (Llama 3) Gönder
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile", # Zeka küpü model
            messages=messages_payload,
            temperature=0.7, # Yaratıcılık ayarı
            max_tokens=1024,
            response_format={"type": "json_object"} # <--- JSON GARANTİSİ
        )
        
        # 4. Cevabı Al
        raw_content = completion.choices[0].message.content
        response_json = json.loads(raw_content)

        # 5. AI Cevabını DB'ye Kaydet
        supabase.table("messages").insert({
            "game_id": move.game_id,
            "role": "assistant",
            "content": response_json.get("content", ""),
            "metadata": response_json.get("metadata", {})
        }).execute()

        return response_json

    except Exception as e:
        return {"error": f"Groq Hatası: {str(e)}"}