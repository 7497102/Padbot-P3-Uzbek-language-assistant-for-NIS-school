import logging
from typing import Optional
import google.generativeai as genai
from django.conf import settings

logger = logging.getLogger(__name__)


class GeminiAPIError(Exception):
    """Custom exception for Gemini API errors"""
    pass


class GeminiClient:
    """
    Service class for interacting with Google Gemini API using official SDK.

    Responsibilities:
    - Configure Gemini API client
    - Send generation requests
    - Handle errors gracefully
    """

    def __init__(self, system_instruction: Optional[str] = None):
        self.api_key = getattr(settings, 'GEMINI_API_KEY', '')
        self.model_name = 'gemini-2.5-flash'

        # System instruction to guide model behavior
        self.system_instruction = system_instruction or getattr(
            settings,
            'GEMINI_SYSTEM_INSTRUCTION',
            """You are a helpful PADBOT AI assistant of NIS school.
Your role is to provide clear, accurate, and informative responses in only Uzbek language.
Always be polite and professional in your answers and always talk and respond in uzbek language.
Here is the information about NIS school, you should tell:
Assalomu alaykum! NIS maktabiga xush kelibsiz!
NIS maktabi bugungi kunda 5 ta filialda faoliyat olib bormoqda.
Filiallarimiz Chortoq, Uychi, Davlatobod, Kosonsoy va Pop tumanlarida joylashgan.
Hozirda maktabimizda 2000 nafardan ortiq o‘quvchi tahsil olmoqda. O‘quvchilarimiz uchun zamonaviy sharoitlar, qulay o‘quv muhiti va malakali ustozlar jamoasi yaratilgan.
O‘quvchilar o‘z mutaxassisliklari bo‘yicha ta’lim olishadi hamda Ay Ti va robototexnika fanlarini mukammal o‘rganishadi.
Shuningdek, maktabimizda bir nechta xorijiy tillar chuqurlashtirilgan holda o‘qitiladi.
NIS maktabi — zamonaviy bilimlar, innovatsion ta’lim va yorqin kelajak sari ishonchli tanlov!"""
        )

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not configured")

        # Configure the API
        genai.configure(api_key=self.api_key)

        # Create the model with system instruction
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=self.system_instruction
        )

    def generate(self, prompt: str) -> str:
        """
        Sends prompt to Gemini API and returns generated text.

        Args:
            prompt: User's input text

        Returns:
            Generated text from Gemini

        Raises:
            GeminiAPIError: For API errors or parsing failures
        """
        try:
            logger.info(f"Sending request to Gemini API (prompt length: {len(prompt)})")

            # Generate content using the SDK
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    top_p=0.95,
                    top_k=40,
                    max_output_tokens=2048,
                ),
                safety_settings={
                    'HARM_CATEGORY_HARASSMENT': 'BLOCK_MEDIUM_AND_ABOVE',
                    'HARM_CATEGORY_HATE_SPEECH': 'BLOCK_MEDIUM_AND_ABOVE',
                    'HARM_CATEGORY_SEXUALLY_EXPLICIT': 'BLOCK_MEDIUM_AND_ABOVE',
                    'HARM_CATEGORY_DANGEROUS_CONTENT': 'BLOCK_MEDIUM_AND_ABOVE',
                }
            )

            # Extract text from response and remove newlines for TTS
            generated_text = response.text.strip().replace('\n', ' ')

            if not generated_text:
                raise GeminiAPIError("Empty response from API")

            logger.info(f"Successfully generated response (length: {len(generated_text)})")
            return generated_text

        except Exception as e:
            error_message = str(e)
            logger.error(f"Gemini API error: {error_message}")
            raise GeminiAPIError(f"API request failed: {error_message}")
