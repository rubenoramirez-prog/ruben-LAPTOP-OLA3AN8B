from app.ports.ia_service import IAServicePort
from app.adapters.gemini_client import GeminiAdapter
from app.adapters.whatsapp_client import send_whatsapp_message
from app.adapters.database import get_session
from app.application.booking_service import handle_incoming_message

class IAConsultationService:
    """Servicio que usa IA (Gemini) para responder consultas y derivar a citas."""

    def __init__(self, ia_service: IAServicePort = None):
        self.ia_service = ia_service or GeminiAdapter()

    def process_message(self, phone_number: str, text: str):
        """
        Orquesta: si hay intención de agendar, deriva al flujo de citas.
        Si no, delega en la IA y envía la respuesta por WhatsApp.
        """
        # 1. Si hay intención explícita de agendar → flujo de citas
        if self.ia_service.detect_booking_intent(text):
            handle_incoming_message(phone_number, text)
            return

        # 2. Si el bot está esperando un dato para una cita → flujo de citas
        session = self.get_current_session(phone_number)
        if session.current_state in ["AWAITING_SERVICE", "AWAITING_DATE", "AWAITING_NAME"]:
            handle_incoming_message(phone_number, text)
            return

        # 3. Consulta libre → delegación a IA y envío de respuesta
        reply = self.ia_service.generate_reply([], self.get_system_prompt())
        send_whatsapp_message(phone_number, reply)
        return reply

    def get_current_session(self, phone_number: str):
        return get_session(phone_number)

    def get_system_prompt(self) -> str:
        return (
            "Eres el asistente virtual de la Clínica de Masajes Holísticos 'Sintonía Zen'. "
            "Atiende en español, tono profesional, empático y motivador. "
            "Conoces los servicios: Masaje Relajante (60min, $650), Masaje Descontracturante (60min, $800), "
            "Piedras Calientes (90min, $1100), Reflexología (45min, $500). "
            "Si el cliente quiere agendar, guía al flujo de reservas del bot."
        )
