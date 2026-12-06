from functools import lru_cache

from openai import AzureOpenAI

from sentinelai.core.config import get_settings
from sentinelai.domain.knowledge import EMBEDDING_DIMENSIONS


@lru_cache
def _client() -> AzureOpenAI:
    settings = get_settings()
    if not all((settings.azure_openai_endpoint, settings.azure_openai_api_key,
                settings.azure_openai_embedding_deployment, settings.azure_openai_api_version)):
        raise RuntimeError(
            "Azure OpenAI embeddings are not configured. Set the AZURE_OPENAI_* values in .env."
        )
    return AzureOpenAI(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
    )


def embed_text(text: str) -> list[float]:
    settings = get_settings()
    response = _client().embeddings.create(
        model=settings.azure_openai_embedding_deployment,
        input=text,
        dimensions=EMBEDDING_DIMENSIONS,
    )
    vector = response.data[0].embedding
    if len(vector) != EMBEDDING_DIMENSIONS:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSIONS} embedding dimensions, received {len(vector)}."
        )
    return vector
