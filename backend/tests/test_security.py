"""
Unit tests for security module.
Tests password hashing and JWT token operations.
"""

import pytest
from datetime import timedelta, datetime, timezone
from jose import jwt, JWTError

from app.security import (
    verify_password,
    get_password_hash,
    TokenManager
)


# ---------------------------------------------------------------------------
# Password Hashing Tests
# ---------------------------------------------------------------------------

def test_password_hash_generates_hash():
    """Test that password hashing generates a hash."""
    password = "mysecretpassword"
    hashed = get_password_hash(password)
    
    assert hashed is not None
    assert hashed != password
    assert len(hashed) > 0


def test_password_hash_different_for_same_password():
    """Test that same password generates different hashes (due to salt)."""
    password = "samepassword"
    hash1 = get_password_hash(password)
    hash2 = get_password_hash(password)
    
    # Hashes should be different due to random salt
    assert hash1 != hash2


def test_verify_password_correct():
    """Test password verification with correct password."""
    password = "correctpassword"
    hashed = get_password_hash(password)
    
    assert verify_password(password, hashed) is True


def test_verify_password_incorrect():
    """Test password verification with incorrect password."""
    password = "correctpassword"
    wrong_password = "wrongpassword"
    hashed = get_password_hash(password)
    
    assert verify_password(wrong_password, hashed) is False


def test_verify_password_empty():
    """Test password verification with empty password."""
    password = "mypassword"
    hashed = get_password_hash(password)
    
    assert verify_password("", hashed) is False


# ---------------------------------------------------------------------------
# TokenManager Tests
# ---------------------------------------------------------------------------

@pytest.fixture
def token_manager():
    return TokenManager()


def test_create_access_token(token_manager):
    """Test creating an access token."""
    data = {"userId": 123, "email": "test@example.com"}
    token = token_manager.create_access_token(data)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_access_token_with_custom_expiry(token_manager):
    """Test creating access token with custom expiration."""
    data = {"userId": 123}
    expires_delta = timedelta(minutes=5)
    
    token = token_manager.create_access_token(data, expires_delta=expires_delta)
    
    # Decode to check expiration
    decoded = jwt.decode(token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])
    
    assert "exp" in decoded
    assert "sub" in decoded
    assert decoded["sub"] == "access"


def test_create_refresh_token(token_manager):
    """Test creating a refresh token."""
    data = {"userId": 456, "email": "user@example.com"}
    token = token_manager.create_refresh_token(data)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_refresh_token_with_custom_expiry(token_manager):
    """Test creating refresh token with custom expiration."""
    data = {"userId": 456}
    expires_delta = timedelta(days=14)
    
    token = token_manager.create_refresh_token(data, expires_delta=expires_delta)
    
    # Decode to check expiration
    decoded = jwt.decode(token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])
    
    assert "exp" in decoded
    assert "sub" in decoded
    assert decoded["sub"] == "refresh"


def test_access_token_contains_data(token_manager):
    """Test that access token contains the encoded data."""
    data = {"userId": 789, "email": "data@example.com", "role": "ADMIN"}
    token = token_manager.create_access_token(data)
    
    # Decode token
    decoded = jwt.decode(token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])
    
    assert decoded["userId"] == 789
    assert decoded["email"] == "data@example.com"
    assert decoded["role"] == "ADMIN"


def test_refresh_token_contains_data(token_manager):
    """Test that refresh token contains the encoded data."""
    data = {"userId": 999, "username": "testuser"}
    token = token_manager.create_refresh_token(data)
    
    # Decode token
    decoded = jwt.decode(token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])
    
    assert decoded["userId"] == 999
    assert decoded["username"] == "testuser"


def test_token_expiration_set_correctly(token_manager):
    """Test that token expiration is set correctly."""
    data = {"userId": 123}
    token = token_manager.create_access_token(data)
    
    decoded = jwt.decode(token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])
    
    # Check that expiration is in the future
    exp_timestamp = decoded["exp"]
    current_timestamp = datetime.now(timezone.utc).timestamp()
    
    assert exp_timestamp > current_timestamp


def test_expired_token_raises_error(token_manager):
    """Test that expired token raises an error on decode."""
    data = {"userId": 123}
    # Create token that expires immediately
    expires_delta = timedelta(seconds=-1)
    token = token_manager.create_access_token(data, expires_delta=expires_delta)
    
    # Try to decode expired token
    with pytest.raises(JWTError):
        jwt.decode(token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])


def test_invalid_token_raises_error(token_manager):
    """Test that invalid token raises an error."""
    invalid_token = "invalid.token.here"
    
    with pytest.raises(JWTError):
        jwt.decode(invalid_token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])


def test_token_with_wrong_secret_raises_error(token_manager):
    """Test that token decoded with wrong secret raises error."""
    data = {"userId": 123}
    token = token_manager.create_access_token(data)
    
    wrong_secret = b"wrong_secret_key"
    
    with pytest.raises(JWTError):
        jwt.decode(token, wrong_secret, algorithms=[token_manager.ALGORITHM])


def test_access_and_refresh_tokens_different(token_manager):
    """Test that access and refresh tokens are different."""
    data = {"userId": 123}
    
    access_token = token_manager.create_access_token(data)
    refresh_token = token_manager.create_refresh_token(data)
    
    assert access_token != refresh_token
    
    # Decode and check sub field
    access_decoded = jwt.decode(access_token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])
    refresh_decoded = jwt.decode(refresh_token, token_manager.SECRET_KEY, algorithms=[token_manager.ALGORITHM])
    
    assert access_decoded["sub"] == "access"
    assert refresh_decoded["sub"] == "refresh"


def test_token_algorithm_is_hs256(token_manager):
    """Test that token uses HS256 algorithm."""
    assert token_manager.ALGORITHM == "HS256"


def test_default_access_token_expiry(token_manager):
    """Test default access token expiration time."""
    assert token_manager.ACCESS_TOKEN_EXPIRE_MINUTES == 30


def test_default_refresh_token_expiry(token_manager):
    """Test default refresh token expiration time."""
    assert token_manager.REFRESH_TOKEN_EXPIRE_DAYS == 7
