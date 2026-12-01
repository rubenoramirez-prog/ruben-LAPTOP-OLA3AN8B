import os
import requests
from app.ports.ia_service import IAServicePort
from typing import List, Dict

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"


class GeminiAdapter(IAServicePort):
    """Adaptador de salida: llama a Gemini API via HTTP directo."""

    def __init__(self):
        self.api_key = GEMINI_API_KEY

    def _has_credentials(self) -> bool:
        return bool(self.api_key)

    def generate_reply(self, conversation_history: List[Dict[str, str]], system_prompt: str) -> str:
        if not self._has_credentials():
            print("[WARN Gemini] GEMINI_API_KEY no configurada. Usando respuesta de fallback.")
            return "Gracias por escribir a Sintonía Zen. ¿En qué te puedo ayudar? Puedes escribir *MENU* para ver nuestros servicios de masajes."

        try:
            parts = []
            if system_prompt:
                parts.append({"text": system_prompt})
            for msg in conversation_history:
                role = "user" if msg["role"] == "user" else "model"
                parts.append({"text": f"{role}: {msg['content']}"})

            payload = {
                "contents": parts,
            }

            url = f"{GEMINI_ENDPOINT}?key={self.api_key}"
            headers = {"Content-Type": "application/json"}
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()

            data = response.json()
            if data.get("candidates") and len(data["candidates"]) > 0:
                text = data["candidates"][0].get("content", {}).get("parts", [{}])[0].get("text", "")
                return text.strip() if text else ""
            return ""
        except Exception as e:
            print(f"[ERROR Gemini] Fallo al generar respuesta: {e}")
            return "Disculpa, en este momento no puedo procesar tu consulta. ¿Te gustaría hablar con el menú de servicios escribiendo *MENU*?"

    def detect_booking_intent(self, message: str) -> bool:
        """Detecta intención de agendar mediante palabras clave."""
        keywords = ["agendar", "reservar", "cita", "apuntar", "quiero un masaje", "quiero agendar", "reservar cita"]
        return any(k in message.lower() for k in keywords)