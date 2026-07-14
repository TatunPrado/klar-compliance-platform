"""
Klar Compliance Platform - Configuration Settings
Central configuration for the entire platform.
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
import json
import os


@dataclass
class PlatformConfig:
    """Main platform configuration."""
    
    PROJECT_NAME: str = "Klar Compliance Platform"
    VERSION: str = "1.0.0"
    
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    APP_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent)
    DATA_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Data")
    
    KNOWLEDGE_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Knowledge")
    AGENTS_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Agents")
    SKILLS_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Skills")
    FRAMEWORKS_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Frameworks")
    TEMPLATES_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Templates")
    POLICIES_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Policies")
    COURSES_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Courses")
    PLAYBOOKS_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Playbooks")
    RISK_ENGINE_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "RiskEngine")
    PROMPT_LIBRARY_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "PromptLibrary")
    OUTPUTS_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Outputs")
    CLIENTS_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Clients")
    REGULATORY_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Regulatory")
    
    DB_PATH: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent / "Database" / "klar_compliance.db")
    
    MAX_CONTEXT_TOKENS: int = 12000
    DEFAULT_MODEL: str = "gemini-3.1-flash-lite"
    OPENAI_MODEL: str = "gpt-4o"
    
    COUNTRY: str = "AR"
    LANGUAGE: str = "es"
    CURRENCY: str = "ARS"


@dataclass
class DatabaseConfig:
    """Database configuration."""
    ENGINE: str = "sqlite"
    SQLITE_PATH: str = ""
    POSTGRESQL_URL: str = ""
    POOL_SIZE: int = 5
    
    def get_url(self) -> str:
        if self.ENGINE == "postgresql" and self.POSTGRESQL_URL:
            return self.POSTGRESQL_URL
        return f"sqlite:///{self.SQLITE_PATH}"


@dataclass
class AIConfig:
    """AI model configuration."""
    GEMINI_MODEL: str = "gemini-3.1-flash-lite"
    OPENAI_MODEL: str = "gpt-4o"
    TEMPERATURE: float = 0.7
    MAX_OUTPUT_TOKENS: int = 8192
    TOP_P: float = 0.9


config = PlatformConfig()
db_config = DatabaseConfig()
ai_config = AIConfig()
