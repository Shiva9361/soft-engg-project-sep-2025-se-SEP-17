"""
Tests for configuration settings.
"""
import pytest
import os
from unittest.mock import patch
from app.config import Settings


@pytest.fixture
def env_vars():
    """Mock environment variables for testing."""
    return {
        "POSTGRES_USER": "test_user",
        "POSTGRES_PASSWORD": "test_pass",
        "POSTGRES_HOST": "localhost",
        "POSTGRES_PORT": "5432",
        "POSTGRES_DB": "test_db",
        "GROQ_API_KEY": "test_groq_key",
        "GEOAPIFY_API_KEY": "test_geo_key",
        "ALPHA_VANTAGE_API_KEY": "test_alpha_key"
    }


def test_settings_loads_from_env(env_vars):
    """Test that Settings loads values from environment variables."""
    with patch.dict(os.environ, env_vars, clear=True):
        settings = Settings()
        
        assert settings.POSTGRES_USER == "test_user"
        assert settings.POSTGRES_PASSWORD == "test_pass"
        assert settings.POSTGRES_HOST == "localhost"
        assert settings.POSTGRES_PORT == 5432
        assert settings.POSTGRES_DB == "test_db"


def test_database_url_property(env_vars):
    """Test that DATABASE_URL property constructs correct connection string."""
    with patch.dict(os.environ, env_vars, clear=True):
        settings = Settings()
        
        expected_url = "postgresql+asyncpg://test_user:test_pass@localhost:5432/test_db"
        assert settings.DATABASE_URL == expected_url


def test_project_name_default():
    """Test that PROJECT_NAME has a default value."""
    env_vars = {
        "POSTGRES_USER": "user",
        "POSTGRES_PASSWORD": "pass",
        "POSTGRES_HOST": "host",
        "POSTGRES_PORT": "5432",
        "POSTGRES_DB": "db",
        "GROQ_API_KEY": "key1",
        "GEOAPIFY_API_KEY": "key2",
        "ALPHA_VANTAGE_API_KEY": "key3"
    }
    
    with patch.dict(os.environ, env_vars, clear=True):
        settings = Settings()
        assert settings.PROJECT_NAME == "FastAPI Banking Project"


def test_project_name_can_be_overridden():
    """Test that PROJECT_NAME can be overridden by environment variable."""
    env_vars = {
        "POSTGRES_USER": "user",
        "POSTGRES_PASSWORD": "pass",
        "POSTGRES_HOST": "host",
        "POSTGRES_PORT": "5432",
        "POSTGRES_DB": "db",
        "PROJECT_NAME": "Custom Project Name",
        "GROQ_API_KEY": "key1",
        "GEOAPIFY_API_KEY": "key2",
        "ALPHA_VANTAGE_API_KEY": "key3"
    }
    
    with patch.dict(os.environ, env_vars, clear=True):
        settings = Settings()
        assert settings.PROJECT_NAME == "Custom Project Name"


def test_api_keys_loaded(env_vars):
    """Test that all API keys are loaded correctly."""
    with patch.dict(os.environ, env_vars, clear=True):
        settings = Settings()
        
        assert settings.GROQ_API_KEY == "test_groq_key"
        assert settings.GEOAPIFY_API_KEY == "test_geo_key"
        assert settings.ALPHA_VANTAGE_API_KEY == "test_alpha_key"


def test_postgres_port_as_integer(env_vars):
    """Test that POSTGRES_PORT is converted to integer."""
    with patch.dict(os.environ, env_vars, clear=True):
        settings = Settings()
        
        assert isinstance(settings.POSTGRES_PORT, int)
        assert settings.POSTGRES_PORT == 5432


def test_database_url_with_special_characters():
    """Test DATABASE_URL with special characters in password."""
    env_vars = {
        "POSTGRES_USER": "admin",
        "POSTGRES_PASSWORD": "p@ss#word!",
        "POSTGRES_HOST": "db.example.com",
        "POSTGRES_PORT": "5433",
        "POSTGRES_DB": "prod_db",
        "GROQ_API_KEY": "key1",
        "GEOAPIFY_API_KEY": "key2",
        "ALPHA_VANTAGE_API_KEY": "key3"
    }
    
    with patch.dict(os.environ, env_vars, clear=True):
        settings = Settings()
        
        expected_url = "postgresql+asyncpg://admin:p@ss#word!@db.example.com:5433/prod_db"
        assert settings.DATABASE_URL == expected_url


def test_missing_required_field_raises_error():
    """Test that missing required environment variables raise validation error."""
    incomplete_env = {
        "POSTGRES_USER": "user",
        "POSTGRES_PASSWORD": "pass"
        # Missing other required fields
    }
    
    with patch.dict(os.environ, incomplete_env, clear=True):
        with pytest.raises(Exception):  # Pydantic ValidationError
            Settings()


def test_extra_env_vars_ignored():
    """Test that extra environment variables are ignored due to extra='ignore'."""
    env_vars = {
        "POSTGRES_USER": "user",
        "POSTGRES_PASSWORD": "pass",
        "POSTGRES_HOST": "host",
        "POSTGRES_PORT": "5432",
        "POSTGRES_DB": "db",
        "GROQ_API_KEY": "key1",
        "GEOAPIFY_API_KEY": "key2",
        "ALPHA_VANTAGE_API_KEY": "key3",
        "EXTRA_UNKNOWN_VAR": "should_be_ignored"
    }
    
    with patch.dict(os.environ, env_vars, clear=True):
        settings = Settings()
        # Should not raise error
        assert not hasattr(settings, "EXTRA_UNKNOWN_VAR")
