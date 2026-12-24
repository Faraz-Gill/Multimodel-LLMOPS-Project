from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # ---- runtime mode ----
    use_local_mock: bool = True
    storage_backend: str = "local"          # local | s3
    upload_dir: str = "./uploads"
    jobs_file: str = "./jobs/jobs.json"
    API_BASE_URL: str = "http://localhost:8000"
    aws_region: str = "eu-central-1"
    s3_bucket: str | None = None


        # ---- Computer Vision ----
    models_dir: str = "./backend/models"
    yolo_model_path: str = "./backend/models/logo_detector.pt"
    frame_sample_seconds: float = 2.0
    detection_confidence: float = 0.35
    max_frames: int = 30
    roboflow_api_key: str | None = None
   

    # ---- Azure OpenAI (optional so local mock works without keys) ----
    azure_openai_endpoint: str | None = None
    azure_openai_api_key: str | None = None
    azure_openai_api_version: str = "2024-02-01"
    azure_openai_deployment: str | None = None
    azure_openai_embedding_deployement: str = "text-embedding-3-small"

    # ---- Azure Search (optional) ----
    azure_search_endpoint: str | None = None
    azure_search_api_key: str | None = None
    azure_search_index_name: str | None = None

    # ---- Azure Video Indexer (optional) ----
    azure_vi_account_id: str | None = None
    azure_vi_location: str | None = None
    azure_subscription_id: str | None = None
    azure_resource_group: str | None = None
    azure_vi_name: str = "project-brand-guardian-001"

    # ---- Azure AD (optional; for cloud VI auth) ----
    azure_tenant_id: str | None = None
    azure_client_id: str | None = None
    azure_client_secret: str | None = None

    # ---- Local RAG ----
    local_index_dir: str = "./local_index"
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-120b"

    # ---- Observability ----
    logfire_token: str | None = None
    logfire_service_name: str = "brand-guardian"


settings = Settings()