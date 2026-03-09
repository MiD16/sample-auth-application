"""
OTP (One-Time Password) utility functions.

This module contains utilities for generating, hashing, storing,
and verifying OTP codes with proper security measures.
"""

import hashlib
import random
from typing import Any, Dict, Optional

from django.core.cache import cache


def generate_otp(length: int = 6) -> str:
    """
    Generate a random numeric OTP of specified length.

    Args:
        length: Number of digits for the OTP (default: 6)

    Returns:
        str: Random numeric OTP
    """
    return "".join([str(random.randint(0, 9)) for _ in range(length)])


def hash_otp(otp: str) -> str:
    """
    Hash OTP using SHA-256 for secure storage.

    Args:
        otp: The OTP to hash

    Returns:
        str: SHA-256 hash of the OTP
    """
    return hashlib.sha256(otp.encode()).hexdigest()


def store_otp_in_cache(
    phone: str,
    otp: str,
    user_data: Optional[Dict[str, Any]] = None,
    key_prefix: str = "otp_",
    timeout: int = 300,
) -> str:
    """
    Store OTP in cache with a timeout.
    The OTP is hashed before storing for security.

    Args:
        phone: User's phone number
        otp: The OTP to store (will be hashed)
        user_data: Additional user data to store with OTP
        key_prefix: Prefix for the cache key
        timeout: Cache timeout in seconds (default: 300 = 5 minutes)

    Returns:
        str: The original OTP (not hashed)
    """
    cache_key = f"{key_prefix}{phone}"
    hashed_otp = hash_otp(otp)
    cache_data = {"otp": hashed_otp, "user_data": user_data or {}}
    cache.set(cache_key, cache_data, timeout=timeout)
    return otp


def verify_otp(
    phone: str, otp: str, key_prefix: str = "otp_"
) -> Optional[Dict[str, Any]]:
    """
    Verify OTP against the hashed value in cache.
    Uses constant-time comparison to prevent timing attacks.

    Args:
        phone: User's phone number
        otp: The OTP to verify
        key_prefix: Prefix used when storing the OTP

    Returns:
        dict: The user_data if OTP is valid, None otherwise
    """
    cache_key = f"{key_prefix}{phone}"
    cached_data = cache.get(cache_key)
    if not cached_data:
        return None

    stored_hash = cached_data.get("otp")
    if not stored_hash:
        return None

    # Use constant-time comparison to prevent timing attacks
    from django.utils.crypto import secrets

    if not secrets.compare_digest(stored_hash, hash_otp(otp)):
        return None

    return cached_data.get("user_data")


def get_cached_otp_data(key: str) -> Optional[Dict[str, Any]]:
    """
    Get data from cache by key.

    Args:
        key: Cache key

    Returns:
        dict: Cached data or None if not found
    """
    return cache.get(key)


def delete_cached_otp_data(key: str) -> None:
    """
    Delete data from cache by key.

    Args:
        key: Cache key to delete
    """
    cache.delete(key)
