"""
Token Usage Tracker - Extract token counts and calculate API costs
"""

import logging
from typing import Dict, Optional, Any

logger = logging.getLogger(__name__)


class TokenTracker:
    """Track LLM token usage and calculate costs."""
    
    # Gemini 2.5 Flash pricing (as of December 2024)
    # https://ai.google.dev/pricing
    GEMINI_FLASH_INPUT_COST_PER_TOKEN = 0.000000075   # $0.075 / 1M tokens
    GEMINI_FLASH_OUTPUT_COST_PER_TOKEN = 0.000000300  # $0.30 / 1M tokens
    
    @staticmethod
    def extract_token_usage(response: Any) -> Optional[Dict[str, int]]:
        """
        Extract token usage from Gemini response.
        
        Args:
            response: Gemini API response object
            
        Returns:
            Dict with prompt_tokens, response_tokens, total_tokens or None
        """
        try:
            if hasattr(response, 'usage_metadata') and response.usage_metadata:
                return {
                    'prompt_tokens': response.usage_metadata.prompt_token_count,
                    'response_tokens': response.usage_metadata.candidates_token_count,
                    'total_tokens': response.usage_metadata.total_token_count
                }
        except Exception as e:
            logger.warning(f"Could not extract token usage: {str(e)}")
        
        return None
    
    @staticmethod
    def calculate_cost(
        prompt_tokens: int,
        response_tokens: int,
        model: str = "gemini-2.5-flash"
    ) -> Dict[str, float]:
        """
        Calculate API cost for token usage.
        
        Args:
            prompt_tokens: Number of input tokens
            response_tokens: Number of output tokens
            model: Model name (for future multi-model support)
            
        Returns:
            Dict with input_cost, output_cost, total_cost in USD
        """
        # Currently only supporting Gemini 2.5 Flash
        input_cost = prompt_tokens * TokenTracker.GEMINI_FLASH_INPUT_COST_PER_TOKEN
        output_cost = response_tokens * TokenTracker.GEMINI_FLASH_OUTPUT_COST_PER_TOKEN
        total_cost = input_cost + output_cost
        
        return {
            'input_cost_usd': input_cost,
            'output_cost_usd': output_cost,
            'total_cost_usd': total_cost
        }
    
    @staticmethod
    def extract_and_calculate(response: Any, model: str = "gemini-2.5-flash") -> Optional[Dict]:
        """
        Extract token usage and calculate cost in one call.
        
        Returns:
            Dict with token counts and costs, or None if extraction failed
        """
        usage = TokenTracker.extract_token_usage(response)
        if not usage:
            return None
        
        costs = TokenTracker.calculate_cost(
            usage['prompt_tokens'],
            usage['response_tokens'],
            model
        )
        
        return {
            **usage,
            **costs
        }
    
    @staticmethod
    def log_usage(
        usage_data: Dict,
        logger_instance: logging.Logger = None,
        session_id: str = None
    ):
        """
        Log token usage and costs in a formatted way.
        
        Args:
            usage_data: Dict from extract_and_calculate()
            logger_instance: Optional logger to use
            session_id: Optional session ID for context
        """
        log = logger_instance or logger
        
        session_prefix = f"[Session {session_id}] " if session_id else ""
        
        log.info(f"{session_prefix}💰 Token Usage:")
        log.info(f"   - Prompt tokens: {usage_data['prompt_tokens']:,}")
        log.info(f"   - Response tokens: {usage_data['response_tokens']:,}")
        log.info(f"   - Total tokens: {usage_data['total_tokens']:,}")
        log.info(f"   - Input cost: ${usage_data['input_cost_usd']:.6f}")
        log.info(f"   - Output cost: ${usage_data['output_cost_usd']:.6f}")
        log.info(f"   - Total cost: ${usage_data['total_cost_usd']:.6f}")


# Singleton instance
token_tracker = TokenTracker()
