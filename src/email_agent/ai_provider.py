"""AI provider abstraction layer for multi-provider support."""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from .config import settings

logger = logging.getLogger(__name__)


class AIProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        max_tokens: int = 1000,
        temperature: float = 0.1,
    ) -> Optional[str]:
        """Generate a chat completion."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is available."""
        pass


class OpenAIProvider(AIProvider):
    """OpenAI provider implementation."""

    def __init__(self):
        self.client = None
        try:
            from openai import AsyncOpenAI

            if settings.openai_api_key:
                self.client = AsyncOpenAI(api_key=settings.openai_api_key)
                logger.info("OpenAI provider initialized")
        except ImportError:
            logger.warning("OpenAI library not installed")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI provider: {str(e)}")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        max_tokens: int = 1000,
        temperature: float = 0.1,
    ) -> Optional[str]:
        """Generate a chat completion using OpenAI."""
        if not self.client:
            return None

        try:
            response = await self.client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI chat completion failed: {str(e)}")
            return None

    def is_available(self) -> bool:
        """Check if OpenAI provider is available."""
        return self.client is not None


class AnthropicProvider(AIProvider):
    """Anthropic (Claude) provider implementation."""

    def __init__(self):
        self.client = None
        try:
            from anthropic import AsyncAnthropic

            if settings.anthropic_api_key:
                self.client = AsyncAnthropic(api_key=settings.anthropic_api_key)
                logger.info("Anthropic provider initialized")
        except ImportError:
            logger.warning("Anthropic library not installed")
        except Exception as e:
            logger.error(f"Failed to initialize Anthropic provider: {str(e)}")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        max_tokens: int = 1000,
        temperature: float = 0.1,
    ) -> Optional[str]:
        """Generate a chat completion using Anthropic."""
        if not self.client:
            return None

        try:
            # Convert messages to Anthropic format
            system_message = next(
                (m["content"] for m in messages if m["role"] == "system"), None
            )
            user_messages = [m for m in messages if m["role"] != "system"]

            response = await self.client.messages.create(
                model=settings.anthropic_model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_message,
                messages=user_messages,
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"Anthropic chat completion failed: {str(e)}")
            return None

    def is_available(self) -> bool:
        """Check if Anthropic provider is available."""
        return self.client is not None


class GeminiProvider(AIProvider):
    """Google Gemini provider implementation."""

    def __init__(self):
        self.client = None
        try:
            import google.generativeai as genai

            if settings.gemini_api_key:
                genai.configure(api_key=settings.gemini_api_key)
                self.client = genai.GenerativeModel(settings.gemini_model)
                logger.info("Gemini provider initialized")
        except ImportError:
            logger.warning("Google GenerativeAI library not installed")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini provider: {str(e)}")

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        max_tokens: int = 1000,
        temperature: float = 0.1,
    ) -> Optional[str]:
        """Generate a chat completion using Gemini."""
        if not self.client:
            return None

        try:
            # Convert messages to Gemini format
            # Combine system and user messages into a single prompt
            prompt_parts = []
            for msg in messages:
                if msg["role"] == "system":
                    prompt_parts.append(f"Instructions: {msg['content']}")
                elif msg["role"] == "user":
                    prompt_parts.append(f"User: {msg['content']}")
                elif msg["role"] == "assistant":
                    prompt_parts.append(f"Assistant: {msg['content']}")

            prompt = "\n\n".join(prompt_parts)

            # Configure generation
            generation_config = {
                "max_output_tokens": max_tokens,
                "temperature": temperature,
            }

            response = await self.client.generate_content_async(
                prompt, generation_config=generation_config
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini chat completion failed: {str(e)}")
            return None

    def is_available(self) -> bool:
        """Check if Gemini provider is available."""
        return self.client is not None


class AIProviderFactory:
    """Factory for creating AI provider instances."""

    _providers: Dict[str, AIProvider] = {}

    @classmethod
    def get_provider(cls, provider_name: Optional[str] = None) -> Optional[AIProvider]:
        """Get an AI provider instance.

        Args:
            provider_name: Name of the provider (openai, anthropic, gemini).
                          If None, uses the configured default provider.

        Returns:
            AIProvider instance or None if unavailable.
        """
        if provider_name is None:
            provider_name = settings.ai_provider

        provider_name = provider_name.lower()

        # Check if provider is already initialized
        if provider_name in cls._providers:
            return cls._providers[provider_name]

        # Initialize new provider
        provider = None
        if provider_name == "openai":
            provider = OpenAIProvider()
        elif provider_name == "anthropic":
            provider = AnthropicProvider()
        elif provider_name == "gemini":
            provider = GeminiProvider()
        else:
            logger.error(f"Unknown AI provider: {provider_name}")
            return None

        # Cache the provider if it's available
        if provider and provider.is_available():
            cls._providers[provider_name] = provider
            return provider

        logger.warning(f"AI provider {provider_name} is not available")
        return None

    @classmethod
    def get_available_providers(cls) -> List[str]:
        """Get list of available AI providers."""
        available = []
        for name in ["openai", "anthropic", "gemini"]:
            provider = cls.get_provider(name)
            if provider and provider.is_available():
                available.append(name)
        return available

    @classmethod
    def clear_cache(cls):
        """Clear the provider cache."""
        cls._providers.clear()
