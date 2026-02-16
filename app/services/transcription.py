"""Groq Whisper transcription service."""
import logging
from openai import AsyncOpenAI
from app.config import settings

logger = logging.getLogger(__name__)

# Initialize Groq client with OpenAI-compatible interface
groq_client = AsyncOpenAI(
    api_key=settings.GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)


async def transcribe_audio(audio_bytes: bytes, filename: str = "voice.ogg") -> str:
    """
    Transcribe audio using Groq Whisper API.

    Args:
        audio_bytes: Audio file content in bytes
        filename: Filename with extension (Telegram sends OGG format)

    Returns:
        Transcribed text
    """
    try:
        logger.debug(f"Transcribing audio file: {filename}, size: {len(audio_bytes)} bytes")

        # Call Groq Whisper API
        transcript = await groq_client.audio.transcriptions.create(
            model="whisper-large-v3-turbo",
            file=(filename, audio_bytes),
            # Prompt biases Whisper toward common expense vocabulary - improves accuracy
            prompt="euros, cigarettes, Netflix, Bolt, subscription, taxi, coffee, rent, bouldering, transport, shopping, káva, taxi, euro",
            response_format="text",
            temperature=0.0  # Most deterministic transcription
        )

        transcribed_text = transcript.strip()
        logger.info(f"Transcription successful: {transcribed_text}")
        return transcribed_text

    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        raise Exception(f"Failed to transcribe audio: {str(e)}")
