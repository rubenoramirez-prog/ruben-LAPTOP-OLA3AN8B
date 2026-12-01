from abc import ABC, abstractmethod
from typing import List, Dict


class IAServicePort(ABC):
    """Puerto de salida: servicio de inteligencia artificial conversacional."""

    @abstractmethod
    def generate_reply(self, conversation_history: List[Dict[str, str]], system_prompt: str) -> str:
        """Genera una respuesta de texto a partir del historial y un system prompt."""
        pass

    @abstractmethod
    def detect_booking_intent(self, message: str) -> bool:
        """Detecta si el usuario manifiesta intención de agendar una cita."""
        pass
