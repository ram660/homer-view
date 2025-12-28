"""
Test Opik Integration - Verify observability is working

This script tests the Opik integration by:
1. Initializing OpikService
2. Creating a simple tracked function
3. Running it to generate traces
"""
import os
import sys
import logging

# Set environment variables before imports
os.environ['OPIK_API_KEY'] = '93Og66r4PvaflGZ1Lh1yWkvE2'

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.opik_service import get_opik_service, track

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@track
def simple_test_function(message: str) -> str:
    """Simple function to test Opik tracking"""
    logger.info(f"Processing: {message}")
    result = f"Processed: {message}"
    return result


def test_opik_service():
    """Test OpikService initialization"""
    logger.info("=" * 60)
    logger.info("Testing Opik Integration")
    logger.info("=" * 60)
    
    # Test 1: Initialize Opik service
    logger.info("\n1. Initializing OpikService...")
    opik_service = get_opik_service()
    logger.info(f"   Opik enabled: {opik_service.enabled}")
    
    # Test 2: Run a tracked function
    logger.info("\n2. Running tracked function...")
    result = simple_test_function("Test message for Opik")
    logger.info(f"   Result: {result}")
    
    # Test 3: Verify track decorator works
    logger.info("\n3. Verifying track decorator...")
    track_func = opik_service.get_track_decorator()
    logger.info(f"   Track decorator available: {track_func is not None}")
    
    logger.info("\n" + "=" * 60)
    if opik_service.enabled:
        logger.info("✅ Opik integration test PASSED")
        logger.info("📊 Check your Opik dashboard at https://www.comet.com/")
        logger.info("   Project: homerview-ai")
    else:
        logger.warning("⚠️  Opik is disabled - check API key configuration")
    logger.info("=" * 60)


if __name__ == "__main__":
    test_opik_service()
