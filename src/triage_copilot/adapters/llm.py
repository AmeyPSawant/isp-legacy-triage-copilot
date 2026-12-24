def _cloudflare(s):
    try:
        from pydantic_ai.models.openai import OpenAIChatModel as OAI      # newer releases
    except ImportError:
        from pydantic_ai.models.openai import OpenAIModel as OAI          # older releases
    from pydantic_ai.providers.openai import OpenAIProvider
    # Cloudflare exposes an OpenAI-compatible endpoint; confirm the base URL in the Workers AI docs.
    base = f'https://api.cloudflare.com/client/v4/accounts/{s.cf_account_id}/ai/v1'
    return OAI(s.cf_model, provider=OpenAIProvider(base_url=base, api_key=s.cf_api_token))

def build_model(s):
    p = s.llm_provider
    if p == 'groq':
        return f'groq:{s.groq_model}'
    if p == 'cloudflare':
        return _cloudflare(s)
    if p == 'fallback':                      # Groq first; on provider errors such as 429, try Cloudflare
        from pydantic_ai.models.fallback import FallbackModel
        return FallbackModel(f'groq:{s.groq_model}', _cloudflare(s))
    if p == 'bedrock':
        from .bedrock import bedrock_model
        return bedrock_model(s)
    raise ValueError(f'unknown llm_provider {p}')