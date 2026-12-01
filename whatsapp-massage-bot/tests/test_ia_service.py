import pytest
from unittest.mock import patch, Mock
from app.application.ia_conversation_service import IAConsultationService
from app.ports.ia_service import IAServicePort


class MockIAService(IAServicePort):
    """Mock del servicio IA para tests."""

    def __init__(self):
        self.generate_reply_called = False
        self.detect_booking_intent_called = False
        self._reply = "Respuesta de prueba de la IA"
        self._booking_intent = False

    def generate_reply(self, conversation_history, system_prompt):
        self.generate_reply_called = True
        return self._reply

    def detect_booking_intent(self, message):
        self.detect_booking_intent_called = True
        return self._booking_intent


def test_ia_conversation_service_detects_booking_intent():
    """Test: detecta intención de agendar y deriva al booking_service."""
    mock_ia = MockIAService()
    mock_ia._booking_intent = True

    service = IAConsultationService(ia_service=mock_ia)

    with patch('app.application.ia_conversation_service.handle_incoming_message') as mock_handle:
        service.process_message("525512345678", "quiero agendar una cita")

        mock_handle.assert_called_once_with("525512345678", "quiero agendar una cita")


def test_ia_conversation_service_uses_ia_for_free_text():
    """Test: mensajes libres sin intención de cita van a la IA."""
    mock_ia = MockIAService()
    mock_ia._reply = "¡Hola! Bienvenido a Sintonía Zen."

    service = IAConsultationService(ia_service=mock_ia)

    with patch('app.application.ia_conversation_service.send_whatsapp_message') as mock_send:
        service.process_message("525512345678", "¿dónde están ubicados?")

        assert mock_ia.generate_reply_called is True
        mock_send.assert_called_once()
        args, kwargs = mock_send.call_args
        assert args[0] == "525512345678"
        assert "Sintonía Zen" in args[1]


def test_ia_conversation_service_respects_awaiting_states():
    """Test: si la sesión está esperando datos de cita, usa booking_service."""
    mock_ia = MockIAService()
    service = IAConsultationService(ia_service=mock_ia)

    # Simular sesión en estado AWAITING_DATE
    with patch('app.application.ia_conversation_service.get_session') as mock_get_session:
        from app.domain.models import ChatSession
        session = ChatSession(phone_number="525512345678", current_state="AWAITING_DATE")
        mock_get_session.return_value = session

        with patch('app.application.ia_conversation_service.handle_incoming_message') as mock_handle:
            service.process_message("525512345678", "mañana a las 5pm")

            mock_handle.assert_called_once_with("525512345678", "mañana a las 5pm")


def test_gemini_adapter_detect_booking_intent():
    """Test del adaptador Gemini: detección de palabras clave."""
    from app.adapters.gemini_client import GeminiAdapter

    adapter = GeminiAdapter.__new__(GeminiAdapter)  # sin __init__

    assert adapter.detect_booking_intent("quiero agendar") is True
    assert adapter.detect_booking_intent("reservar cita") is True
    assert adapter.detect_booking_intent("quiero un masaje") is True
    assert adapter.detect_booking_intent("hola") is False
    assert adapter.detect_booking_intent("¿cuánto cuesta?") is False