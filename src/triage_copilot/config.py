from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
    llm_provider: str = 'groq'          # groq | cloudflare | fallback | bedrock
    embed_provider: str = 'fastembed'   # fastembed | bedrock
    groq_model: str = 'openai/gpt-oss-120b'
    cf_account_id: str = ''
    cf_api_token: str = ''
    cf_model: str = ''                  # pick a model your free Workers AI plan allows (see its catalog)
    bedrock_model: str = ''             # a model id enabled in your AWS account (set when you have access)
    bedrock_region: str = 'us-east-1'
    embed_model: str = 'BAAI/bge-small-en-v1.5'
    triage_mode: str = 'lean'           # lean | agentic
    prompt_version: str = 'triage_v1'
    index_path: str = 'data/processed/index.sqlite'
    geo_path: str = 'data/processed/serviceability.sqlite'
    acs_path: str = 'data/processed/acs_tract_internet.csv'
    outbox_path: str = 'data/processed/outbox.sqlite'
    traces_path: str = 'data/processed/traces.sqlite'
    daily_live_budget: int = 60         # global live LLM calls per UTC day for the public demo
    per_ip_per_hour: int = 6
    cors_origins: str = '*'             # comma-separated origins for the API; tightens in Phase 8