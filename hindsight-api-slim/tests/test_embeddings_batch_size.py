"""Tests for configurable embeddings batch size."""

import os
from dataclasses import fields
from unittest.mock import patch

from hindsight_api.config import ENV_EMBEDDINGS_OPENAI_API_KEY, HindsightConfig
from hindsight_api.engine.embeddings import GeminiEmbeddings, OpenAIEmbeddings, create_embeddings_from_env


def _make_config(**overrides) -> HindsightConfig:
    defaults = {}
    for field in fields(HindsightConfig):
        if field.type == "str":
            defaults[field.name] = ""
        elif field.type == "str | None":
            defaults[field.name] = None
        elif field.type == "int":
            defaults[field.name] = 0
        elif field.type == "int | None":
            defaults[field.name] = None
        elif field.type == "float":
            defaults[field.name] = 0.0
        elif field.type == "float | None":
            defaults[field.name] = None
        elif field.type == "bool":
            defaults[field.name] = False
        elif field.type == "list | None":
            defaults[field.name] = None
        else:
            defaults[field.name] = None

    defaults["embeddings_provider"] = "local"
    defaults["embeddings_batch_size"] = None
    defaults["embeddings_gemini_model"] = "gemini-embedding-001"
    defaults["embeddings_gemini_output_dimensionality"] = 768
    defaults["embeddings_litellm_api_base"] = "http://localhost:4000"
    defaults["embeddings_litellm_model"] = "text-embedding-3-small"
    defaults["embeddings_litellm_sdk_model"] = "cohere/embed-english-v3.0"
    defaults["embeddings_openrouter_model"] = "perplexity/pplx-embed-v1-0.6b"

    defaults.update(overrides)
    return HindsightConfig(**defaults)


class TestEmbeddingsBatchSizeFactory:
    """Tests for create_embeddings_from_env() with embeddings batch size overrides."""

    def test_create_openai_uses_configured_batch_size(self):
        config = _make_config(embeddings_provider="openai", embeddings_batch_size=10)

        with (
            patch("hindsight_api.config.get_config", return_value=config),
            patch.dict(os.environ, {ENV_EMBEDDINGS_OPENAI_API_KEY: "test-key"}, clear=False),
        ):
            emb = create_embeddings_from_env()

        assert isinstance(emb, OpenAIEmbeddings)
        assert emb.batch_size == 10

    def test_create_openai_preserves_existing_default_when_unset(self):
        config = _make_config(embeddings_provider="openai", embeddings_batch_size=None)

        with (
            patch("hindsight_api.config.get_config", return_value=config),
            patch.dict(os.environ, {ENV_EMBEDDINGS_OPENAI_API_KEY: "test-key"}, clear=False),
        ):
            emb = create_embeddings_from_env()

        assert isinstance(emb, OpenAIEmbeddings)
        assert emb.batch_size == 100

    def test_create_google_uses_configured_batch_size(self):
        config = _make_config(
            embeddings_provider="google",
            embeddings_batch_size=8,
            embeddings_gemini_api_key="test-key",
        )

        with patch("hindsight_api.config.get_config", return_value=config):
            emb = create_embeddings_from_env()

        assert isinstance(emb, GeminiEmbeddings)
        assert emb.batch_size == 8
