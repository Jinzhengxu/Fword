"""Configuration for Fword."""

from dataclasses import dataclass, field


# Provider presets: (base_url, default_model, env_var_name)
PROVIDERS = {
    "anthropic": {
        "base_url": None,  # uses native anthropic SDK
        "default_model": "claude-sonnet-4-20250514",
        "env_key": "ANTHROPIC_API_KEY",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "default_model": "gpt-4o",
        "env_key": "OPENAI_API_KEY",
    },
    "qwen": {
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "default_model": "qwen-plus",
        "env_key": "DASHSCOPE_API_KEY",
    },
    "kimi": {
        "base_url": "https://api.moonshot.cn/v1",
        "default_model": "moonshot-v1-8k",
        "env_key": "MOONSHOT_API_KEY",
    },
    "minimax": {
        "base_url": "https://api.minimax.chat/v1",
        "default_model": "MiniMax-Text-01",
        "env_key": "MINIMAX_API_KEY",
    },
    "deepseek": {
        "base_url": "https://api.deepseek.com/v1",
        "default_model": "deepseek-chat",
        "env_key": "DEEPSEEK_API_KEY",
    },
    "zhipu": {
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "default_model": "glm-4-plus",
        "env_key": "ZHIPU_API_KEY",
    },
}


@dataclass
class ConvertConfig:
    """Conversion pipeline configuration."""

    # AI refinement
    ai_provider: str = "anthropic"
    ai_model: str | None = None  # None = use provider default
    ai_api_key: str | None = None  # reads from env if None
    ai_base_url: str | None = None  # custom base URL (overrides provider preset)

    # Pandoc options
    pandoc_extra_args: list[str] = field(default_factory=list)

    # Output options
    document_class: str = "article"
    keep_intermediate: bool = False

    # Chunk size for AI refinement (in lines)
    chunk_size: int = 200

    def get_provider_config(self) -> dict:
        """Resolve provider settings with overrides."""
        preset = PROVIDERS.get(self.ai_provider, {})
        return {
            "base_url": self.ai_base_url or preset.get("base_url"),
            "default_model": self.ai_model or preset.get("default_model", ""),
            "env_key": preset.get("env_key", "API_KEY"),
        }
