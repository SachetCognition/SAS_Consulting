"""Configuration management - replaces hardcoded %LET paths."""
from pydantic import BaseModel
from pathlib import Path
import yaml


class PipelineConfig(BaseModel):
    source_adam_path: str = "/tmp/clinical_data/adam"
    source_sdtm_path: str = "/tmp/clinical_data/sdtm"
    output_path: str = "/tmp/clinical_output"
    spark_master: str = "local[*]"
    spark_driver_memory: str = "4g"
    spark_executor_memory: str = "4g"
    log_level: str = "INFO"

    @classmethod
    def from_yaml(cls, env: str = "dev") -> "PipelineConfig":
        config_path = Path(__file__).parent.parent.parent / "configs" / f"{env}.yaml"
        if config_path.exists():
            with open(config_path) as f:
                return cls(**yaml.safe_load(f))
        return cls()
