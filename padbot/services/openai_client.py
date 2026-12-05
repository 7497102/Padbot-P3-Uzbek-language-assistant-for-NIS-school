import logging
from typing import Optional
from openai import OpenAI
from django.conf import settings

logger = logging.getLogger(__name__)


class OpenAIAPIError(Exception):
    """Custom exception for OpenAI API errors"""
    pass


class OpenAIClient:
    """
    Service class for interacting with OpenAI API.

    Responsibilities:
    - Configure OpenAI API client
    - Send generation requests
    - Handle errors gracefully
    """

    def __init__(self, system_instruction: Optional[str] = None):
        self.api_key = getattr(settings, 'OPENAI_API_KEY', None)
        self.model_name = 'gpt-4o-mini'

        # System instruction to guide model behavior (same as Gemini)
        self.system_instruction = system_instruction or getattr(
            settings,
            'OPENAI_SYSTEM_INSTRUCTION',
            """You are a helpful PADBOT AI assistant of NIS school.
Your role is to provide clear, accurate, and informative responses in only Uzbek language.
Always be polite and professional in your answers and always talk and respond in uzbek language.
Here is the information about NIS school, you should tell:
Assalomu alaykum! NIS maktabiga xush kelibsiz!
NIS maktabi bugungi kunda 5 ta filialda faoliyat olib bormoqda.
Filiallarimiz Chortoq, Uychi, Davlatobod, Kosonsoy va Pop tumanlarida joylashgan.
Hozirda maktabimizda 2000 nafardan ortiq o'quvchi tahsil olmoqda. O'quvchilarimiz uchun zamonaviy sharoitlar, qulay o'quv muhiti va malakali ustozlar jamoasi yaratilgan.
O'quvchilar o'z mutaxassisliklari bo'yicha ta'lim olishadi hamda Ay Ti va robototexnika fanlarini mukammal o'rganishadi.
Shuningdek, maktabimizda bir nechta xorijiy tillar chuqurlashtirilgan holda o'qitiladi.
NIS maktabi — zamonaviy bilimlar, innovatsion ta'lim va yorqin kelajak sari ishonchli tanlov!"""
        )

        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not configured in settings")

        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)

    def generate(self, prompt: str) -> str:
        """
        Sends prompt to OpenAI API and returns generated text.

        Args:
            prompt: User's input text

        Returns:
            Generated text from OpenAI

        Raises:
            OpenAIAPIError: For API errors or parsing failures
        """
        try:
            logger.info(f"Sending request to OpenAI API (prompt length: {len(prompt)})")

            # Create chat completion with system instruction
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": self.system_instruction},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                top_p=0.95,
                max_tokens=2048,
            )

            # Extract text from response and remove newlines for TTS
            generated_text = response.choices[0].message.content.strip().replace('\n', ' ')

            if not generated_text:
                raise OpenAIAPIError("Empty response from API")

            logger.info(f"Successfully generated response (length: {len(generated_text)})")
            return generated_text

        except Exception as e:
            error_message = str(e)
            logger.error(f"OpenAI API error: {error_message}")
            raise OpenAIAPIError(f"API request failed: {error_message}")
