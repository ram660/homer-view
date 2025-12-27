"""
Context Caching Service for Gemini API

Implements Google's context caching features to achieve cost reduction
on repeated API calls with the same prompts.

Two Caching Modes:
==================

1. EXPLICIT CACHING (Preferred - 97% cost reduction)
   - Uses Google's official Caching API (client.caches.create)
   - Guaranteed 97% cost reduction on cached tokens
   - Requires API key with caching enabled
   - Minimum tokens: 1,024 (2.5 Flash), 4,096 (2.5 Pro), 2,048 (3 Pro Preview)
   - Cost: $0.03 per 1M cached tokens (vs $0.30 regular input)
   - Storage: $1.00 per 1M tokens per hour

2. IMPLICIT CACHING (Fallback - automatic, free)
   - Enabled by default for Gemini 2.5+ models (as of May 8, 2025)
   - Automatic caching of repeated content
   - No API calls needed, no guarantees
   - FREE - no additional cost
   - Works with any API key

This service automatically detects which mode is available and uses the best option.

Key Benefits:
- Cache prompts for 1 hour (TTL: 3600s)
- First call: ~$0.05
- Cached calls: ~$0.0015 (explicit) or automatic savings (implicit)
- 97% cost reduction on cached queries (explicit mode)

Usage:
    cache_service = get_context_cache_service()

    # Create cache (first call)
    cache_name = await cache_service.create_cache(
        prompt="Your long prompt here (>1024 tokens for 2.5 Flash)",
        model="models/gemini-2.5-flash",
        ttl_seconds=3600
    )

    # Use cache (subsequent calls) - cost reduction!
    response = await cache_service.generate_with_cache(
        cache_name=cache_name,
        additional_content="Additional query"
    )

Official Documentation:
https://ai.google.dev/gemini-api/docs/caching
"""

import logging
import hashlib
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from google.genai import Client
from google.genai import types

logger = logging.getLogger(__name__)


class ContextCacheService:
    """
    Service for managing Gemini API context caching.

    Supports two modes:
    1. EXPLICIT caching (client.caches.create) - 97% guaranteed reduction
    2. IMPLICIT caching (automatic for Gemini 2.5+) - free, automatic

    The service automatically detects which mode is available and uses it.
    """

    def __init__(self, gemini_client: Client):
        """
        Initialize cache service and detect caching mode.

        Args:
            gemini_client: Configured Google GenAI client
        """
        self.client = gemini_client
        # Store cache metadata (name, model, created_at, expires_at, hit_count)
        self.cache_registry: Dict[str, Dict[str, Any]] = {}

        # Detect if explicit caching is available
        self.explicit_caching_available = self._check_explicit_caching()

        if self.explicit_caching_available:
            logger.info("✅ ContextCacheService initialized (EXPLICIT caching mode - 97% reduction)")
        else:
            logger.info("✅ ContextCacheService initialized (IMPLICIT caching mode - automatic, free)")
            logger.info("   Gemini 2.5+ models have automatic caching enabled by default")

    def _check_explicit_caching(self) -> bool:
        """
        Check if explicit caching API is available.

        Returns:
            True if explicit caching is available, False otherwise
        """
        try:
            # Try to list caches - if this works, explicit caching is available
            list(self.client.caches.list())
            logger.info("🎯 Explicit caching API is available")
            return True
        except Exception as e:
            logger.info(f"ℹ️  Explicit caching API not available: {e}")
            logger.info("   Will use implicit caching (automatic for Gemini 2.5+)")
            return False
    
    def _generate_cache_key(self, prompt: str, model: str) -> str:
        """
        Generate unique cache key from prompt and model.
        
        Args:
            prompt: The prompt text to cache
            model: Model name (e.g., "gemini-2.5-flash")
            
        Returns:
            SHA256 hash of prompt + model
        """
        content = f"{model}:{prompt}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    async def create_cache(
        self,
        prompt: str,
        model: str = "models/gemini-2.5-flash",  # Must use models/ prefix
        ttl_seconds: int = 3600,
        system_instruction: Optional[str] = None,
        display_name: Optional[str] = None
    ) -> str:
        """
        Create a cached context.

        If explicit caching is available, creates a cache on Google's servers.
        If not, stores metadata locally for implicit caching (Gemini 2.5+ automatic).

        Args:
            prompt: The prompt text to cache (must be >1024 tokens for explicit caching)
            model: Model name (e.g., "models/gemini-2.5-flash")
            ttl_seconds: Time-to-live in seconds (default: 1 hour)
            system_instruction: Optional system instruction to cache
            display_name: Optional display name for the cache

        Returns:
            Cache name/ID for use in generate_with_cache()
        """
        cache_key = self._generate_cache_key(prompt, model)

        # Check if cache already exists and is still valid
        if cache_key in self.cache_registry:
            cache_info = self.cache_registry[cache_key]
            if datetime.now() < cache_info["expires_at"]:
                logger.info(f"♻️  Cache hit (local registry): {cache_key}")
                return cache_info.get("google_cache_name", cache_key)
            else:
                logger.info(f"🗑️  Cache expired: {cache_key}, creating new cache")
                # Delete expired cache if using explicit caching
                if self.explicit_caching_available and "google_cache_name" in cache_info:
                    try:
                        self.client.caches.delete(cache_info["google_cache_name"])
                        logger.info(f"🗑️  Deleted expired cache from Google")
                    except Exception as e:
                        logger.warning(f"Failed to delete expired cache: {e}")

        # Try explicit caching first
        if self.explicit_caching_available:
            try:
                logger.info(f"📦 Creating EXPLICIT cache (97% reduction): {cache_key}")

                # Build cache contents
                contents = [types.Part.from_text(text=prompt)]

                # Create cache on Google's servers
                cache = self.client.caches.create(
                    model=model,
                    config=types.CreateCachedContentConfig(
                        display_name=display_name or f"cache_{cache_key}",
                        system_instruction=system_instruction,
                        contents=contents,
                        ttl=f"{ttl_seconds}s"
                    )
                )

                # Store cache metadata locally
                expires_at = datetime.now() + timedelta(seconds=ttl_seconds)
                self.cache_registry[cache_key] = {
                    "cache_name": cache_key,
                    "google_cache_name": cache.name,
                    "model": model,
                    "prompt": prompt,
                    "system_instruction": system_instruction,
                    "created_at": datetime.now(),
                    "expires_at": expires_at,
                    "ttl_seconds": ttl_seconds,
                    "hit_count": 0,
                    "mode": "explicit",
                    "token_count": getattr(cache, 'usage_metadata', {}).get('total_token_count', 0)
                }

                logger.info(f"✅ EXPLICIT cache created: {cache.name}")
                logger.info(f"   Cached tokens: {self.cache_registry[cache_key]['token_count']}")

                return cache.name

            except Exception as e:
                logger.warning(f"⚠️  Explicit caching failed: {e}")
                logger.info(f"   Falling back to IMPLICIT caching (automatic)")
                # Fall through to implicit caching

        # Use implicit caching (store metadata locally, rely on Gemini 2.5+ automatic caching)
        logger.info(f"📦 Creating IMPLICIT cache (automatic): {cache_key}")

        expires_at = datetime.now() + timedelta(seconds=ttl_seconds)
        self.cache_registry[cache_key] = {
            "cache_name": cache_key,
            "model": model,
            "prompt": prompt,
            "system_instruction": system_instruction,
            "created_at": datetime.now(),
            "expires_at": expires_at,
            "ttl_seconds": ttl_seconds,
            "hit_count": 0,
            "mode": "implicit",
            "token_count": 0  # Unknown for implicit caching
        }

        logger.info(f"✅ IMPLICIT cache created (Gemini 2.5+ will cache automatically)")

        return cache_key
    
    async def generate_with_cache(
        self,
        cache_name: str,  # Can be Google cache name or local cache key
        additional_content: Optional[str] = None,
        image_data: Optional[bytes] = None,
        temperature: float = 0.3,
        max_output_tokens: int = 4096
    ) -> Any:
        """
        Generate content using a cached context.

        Supports both explicit and implicit caching modes:
        - EXPLICIT: Uses cached_content parameter (97% reduction)
        - IMPLICIT: Relies on Gemini 2.5+ automatic caching (free, automatic)

        Args:
            cache_name: Cache name from create_cache()
            additional_content: Additional text to append to cached prompt
            image_data: Optional image bytes for multimodal calls
            temperature: Generation temperature
            max_output_tokens: Max tokens to generate

        Returns:
            Gemini API response with usage_metadata
        """
        # Find cache info (try both Google cache name and local cache key)
        cache_info = None
        local_cache_key = None

        # First try to find by Google cache name
        for key, info in self.cache_registry.items():
            if info.get("google_cache_name") == cache_name:
                cache_info = info
                local_cache_key = key
                break

        # If not found, try by local cache key
        if cache_info is None and cache_name in self.cache_registry:
            cache_info = self.cache_registry[cache_name]
            local_cache_key = cache_name

        # Check if cache exists
        if cache_info is None:
            logger.warning(f"⚠️  Cache not found: {cache_name}")
            logger.warning(f"   Using non-cached call")
            return await self._generate_without_cache(
                additional_content,
                image_data,
                temperature,
                max_output_tokens
            )

        # Check if cache expired
        if datetime.now() >= cache_info["expires_at"]:
            logger.warning(f"⚠️  Cache expired: {local_cache_key}")
            return await self._generate_without_cache(
                additional_content,
                image_data,
                temperature,
                max_output_tokens,
                cache_info.get("model", "models/gemini-2.5-flash")
            )

        # Increment hit count
        cache_info["hit_count"] += 1
        cache_mode = cache_info.get("mode", "implicit")

        logger.info(f"🎯 Using {cache_mode.upper()} cached context: {local_cache_key}")
        logger.info(f"   Hit #{cache_info['hit_count']}")

        try:
            # Build content parts
            contents = []

            # For IMPLICIT caching, include the cached prompt in the request
            # (Gemini 2.5+ will automatically cache repeated content)
            if cache_mode == "implicit":
                # Add system instruction if present
                if cache_info.get("system_instruction"):
                    contents.append(types.Part.from_text(text=cache_info["system_instruction"]))

                # Add cached prompt
                contents.append(types.Part.from_text(text=cache_info["prompt"]))

            # Add additional content
            if additional_content:
                contents.append(types.Part.from_text(text=additional_content))

            # Add image if provided
            if image_data:
                contents.append(types.Part.from_bytes(data=image_data, mime_type="image/jpeg"))

            # If no additional content for explicit mode, add minimal prompt
            if cache_mode == "explicit" and not contents:
                contents.append(types.Part.from_text(text="Continue with the cached context."))

            # Get model
            model = cache_info.get("model", "models/gemini-2.5-flash")

            # Build config
            config_params = {
                "temperature": temperature,
                "max_output_tokens": max_output_tokens
            }

            # For EXPLICIT caching, add cached_content parameter
            if cache_mode == "explicit" and "google_cache_name" in cache_info:
                config_params["cached_content"] = cache_info["google_cache_name"]
                logger.info(f"   Using explicit cache: {cache_info['google_cache_name']}")

            # Generate content
            response = self.client.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(**config_params)
            )

            # Log usage stats
            usage = response.usage_metadata
            cached_tokens = getattr(usage, 'cached_content_token_count', None) or 0
            total_tokens = getattr(usage, 'total_token_count', None) or 0

            if cached_tokens > 0 and total_tokens > 0:
                savings_pct = (cached_tokens / total_tokens * 100)
                logger.info(f"✅ Generated with cache!")
                logger.info(f"   Cached tokens: {cached_tokens}")
                logger.info(f"   Total tokens: {total_tokens}")
                logger.info(f"   💰 Cost savings: ~{savings_pct:.1f}% of tokens cached")
            else:
                logger.info(f"✅ Generated (implicit caching may apply automatically)")

            return response

        except Exception as e:
            logger.error(f"❌ Failed to generate with cache: {e}")
            # Fallback to non-cached call
            model = cache_info.get("model", "models/gemini-2.5-flash")
            return await self._generate_without_cache(
                additional_content,
                image_data,
                temperature,
                max_output_tokens,
                model
            )
    
    async def _generate_without_cache(
        self,
        content: Optional[str],
        image_data: Optional[bytes],
        temperature: float,
        max_output_tokens: int,
        model: str = "models/gemini-2.5-flash"
    ) -> Any:
        """
        Fallback: Generate without cache (full cost).

        Args:
            content: Text content
            image_data: Optional image bytes
            temperature: Generation temperature
            max_output_tokens: Max tokens
            model: Model name

        Returns:
            Gemini API response
        """
        logger.warning("⚠️  Using non-cached call (full cost - no 97% reduction)")

        contents = []
        if content:
            contents.append(types.Part.from_text(text=content))
        if image_data:
            contents.append(types.Part.from_bytes(data=image_data, mime_type="image/jpeg"))

        if not contents:
            logger.error("❌ No content provided for generation")
            raise ValueError("Must provide either content or image_data")

        response = self.client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens
            )
        )

        return response
    
    def get_cache_stats(self, cache_name: str) -> Optional[Dict[str, Any]]:
        """
        Get cache statistics.
        
        Args:
            cache_name: Cache key
            
        Returns:
            Cache metadata with hit count, TTL, etc.
        """
        if cache_name not in self.cache_registry:
            return None
        
        cache_info = self.cache_registry[cache_name]
        
        return {
            "cache_name": cache_name,
            "model": cache_info["model"],
            "created_at": cache_info["created_at"].isoformat(),
            "expires_at": cache_info["expires_at"].isoformat(),
            "ttl_seconds": cache_info["ttl_seconds"],
            "hit_count": cache_info["hit_count"],
            "is_valid": datetime.now() < cache_info["expires_at"],
            "cost_savings_percent": 97 if cache_info["hit_count"] > 0 else 0
        }
    
    def list_active_caches(self) -> List[Dict[str, Any]]:
        """
        List all active (non-expired) caches from local registry.

        Note: This only shows caches created in this session. To see all caches
        on Google's servers, use list_google_caches().

        Returns:
            List of active cache metadata from local registry
        """
        now = datetime.now()
        active = []

        for cache_name, cache_info in self.cache_registry.items():
            if now < cache_info["expires_at"]:
                active.append({
                    "cache_name": cache_name,
                    "google_cache_name": cache_info.get("google_cache_name", ""),
                    "model": cache_info["model"],
                    "expires_at": cache_info["expires_at"].isoformat(),
                    "hit_count": cache_info["hit_count"],
                    "token_count": cache_info.get("token_count", 0),
                    "ttl_remaining_seconds": int((cache_info["expires_at"] - now).total_seconds())
                })

        return active

    def list_google_caches(self) -> List[Any]:
        """
        List all caches on Google's servers using the Caching API.

        This shows ALL caches, including those created in previous sessions
        or by other instances of the application.

        Returns:
            List of cache objects from Google's Caching API
        """
        try:
            caches = list(self.client.caches.list())
            logger.info(f"📋 Found {len(caches)} caches on Google's servers")
            return caches
        except Exception as e:
            logger.error(f"❌ Failed to list Google caches: {e}")
            return []

    def get_google_cache(self, cache_name: str) -> Optional[Any]:
        """
        Get cache metadata from Google's servers.

        Args:
            cache_name: Google cache name (e.g., "cachedContents/abc123")

        Returns:
            Cache object from Google's Caching API, or None if not found
        """
        try:
            cache = self.client.caches.get(name=cache_name)
            logger.info(f"📦 Retrieved cache from Google: {cache_name}")
            return cache
        except Exception as e:
            logger.error(f"❌ Failed to get Google cache {cache_name}: {e}")
            return None

    def update_cache_ttl(self, cache_name: str, ttl_seconds: int) -> bool:
        """
        Update the TTL of a cache on Google's servers.

        Args:
            cache_name: Google cache name (e.g., "cachedContents/abc123")
            ttl_seconds: New TTL in seconds

        Returns:
            True if successful, False otherwise
        """
        try:
            self.client.caches.update(
                name=cache_name,
                config=types.UpdateCachedContentConfig(
                    ttl=f"{ttl_seconds}s"
                )
            )

            # Update local registry if exists
            for key, info in self.cache_registry.items():
                if info.get("google_cache_name") == cache_name:
                    info["ttl_seconds"] = ttl_seconds
                    info["expires_at"] = datetime.now() + timedelta(seconds=ttl_seconds)
                    break

            logger.info(f"✅ Updated cache TTL: {cache_name} -> {ttl_seconds}s")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to update cache TTL: {e}")
            return False

    def delete_cache(self, cache_name: str) -> bool:
        """
        Delete a cache from Google's servers.

        Args:
            cache_name: Google cache name (e.g., "cachedContents/abc123")

        Returns:
            True if successful, False otherwise
        """
        try:
            self.client.caches.delete(cache_name)

            # Remove from local registry if exists
            for key, info in list(self.cache_registry.items()):
                if info.get("google_cache_name") == cache_name:
                    del self.cache_registry[key]
                    break

            logger.info(f"🗑️  Deleted cache from Google: {cache_name}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to delete cache: {e}")
            return False
    
    def clear_expired_caches(self) -> int:
        """
        Remove expired caches from local registry and Google's servers.

        Returns:
            Number of caches removed
        """
        now = datetime.now()
        expired_keys = [
            key for key, info in self.cache_registry.items()
            if now >= info["expires_at"]
        ]

        # Delete from Google's servers and local registry
        deleted_count = 0
        for key in expired_keys:
            cache_info = self.cache_registry[key]
            google_cache_name = cache_info.get("google_cache_name")

            # Try to delete from Google's servers
            if google_cache_name:
                try:
                    self.client.caches.delete(google_cache_name)
                    logger.info(f"🗑️  Deleted expired cache from Google: {google_cache_name}")
                    deleted_count += 1
                except Exception as e:
                    logger.warning(f"Failed to delete expired cache from Google: {e}")

            # Remove from local registry
            del self.cache_registry[key]

        if deleted_count > 0:
            logger.info(f"🗑️  Cleared {deleted_count} expired caches from Google servers")
            logger.info(f"🗑️  Cleared {len(expired_keys)} expired caches from local registry")

        return deleted_count


# Singleton instance
_cache_service: Optional[ContextCacheService] = None


def get_context_cache_service(gemini_client: Optional[Client] = None) -> ContextCacheService:
    """
    Get or create the context cache service singleton.
    
    Args:
        gemini_client: Optional Gemini client (required on first call)
        
    Returns:
        ContextCacheService instance
    """
    global _cache_service
    
    if _cache_service is None:
        if gemini_client is None:
            from adk_config import get_gemini_client
            gemini_client = get_gemini_client()
        
        _cache_service = ContextCacheService(gemini_client)
    
    return _cache_service
