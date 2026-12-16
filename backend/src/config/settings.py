from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

<<<<<<< HEAD
    use_local_mock: bool = True
    storage_backend: str = "local"
=======
    # ---- runtime mode ----
    storage_backend: str = "local"          # local | s3
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33
    upload_dir: str = "./uploads"
    jobs_file: str = "./jobs/jobs.json"
    aws_region: str = "eu-central-1"
    s3_bucket: str | None = None

<<<<<<< HEAD
    # Azure — all optional so local mock works without keys
    azure_openai_endpoint: str | None = None
    azure_openai_api_key: str | None = None
    azure_openai_api_version: str = "2024-02-01"
    azure_openai_deployment: str | None = None
    azure_openai_embedding_deployement: str = "text-embedding-3-small"

    azure_search_endpoint: str | None = None
    azure_search_api_key: str | None = None
    azure_search_index_name: str | None = None

=======
    # ---- Azure OpenAI ----
    azure_openai_endpoint: str
    azure_openai_api_key: str
    azure_openai_api_version: str = "2024-02-01"
    azure_openai_deployment: str
    azure_openai_embedding_deployement: str = "text-embedding-3-small"

    # ---- Azure Search ----
    azure_search_endpoint: str
    azure_search_api_key: str
    azure_search_index_name: str

    # ---- Azure Video Indexer ----
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33
    azure_vi_account_id: str | None = None
    azure_vi_location: str | None = None
    azure_subscription_id: str | None = None
    azure_resource_group: str | None = None
    azure_vi_name: str = "project-brand-guardian-001"
<<<<<<< HEAD
=======

    # ---- Azure AD (for cloud; optional locally) ----
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33
    azure_tenant_id: str | None = None
    azure_client_id: str | None = None
    azure_client_secret: str | None = None

    # ---- local vs cloud ----
    use_local_mock: bool = False
    storage_backend: str = "local"


settings = Settings()