"""
Usage Tracking Service
Tracks API costs and enforces spending limits
"""
from sqlalchemy.orm import Session
from models.user import User, Transaction, Guide
from fastapi import HTTPException, status
import json
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# API Cost Constants - ACTUAL Gemini Pricing (Dec 2024)
COSTS = {
    # Gemini 2.0 Flash
    'gemini_flash_input': 0.075 / 1_000_000,    # $0.075 per 1M tokens
    'gemini_flash_output': 0.30 / 1_000_000,    # $0.30 per 1M tokens
    
    # Imagen 3 (Image Generation)
    'imagen_1024': 0.04,                         # $0.04 per image at 1024x1024
    'imagen_512': 0.02,                          # $0.02 per image at 512x512 (if we optimize)
    
    # Token estimates
    'tokens_per_image': 258,                     # Gemini vision tokens per image
    'avg_guide_output_tokens': 2000,             # Typical guide length
}

class UsageTracker:
    """Track and enforce user usage limits"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_user_limit(self, user: User, estimated_cost: float) -> None:
        """
        Check if user has enough budget for operation
        Raises HTTPException if limit exceeded
        """
        potential_total = user.total_spent + estimated_cost
        
        if potential_total > user.usage_limit:
            remaining = user.usage_limit - user.total_spent
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail={
                    "error": "Usage limit exceeded",
                    "total_spent": user.total_spent,
                    "usage_limit": user.usage_limit,
                    "remaining": remaining,
                    "estimated_cost": estimated_cost,
                    "message": f"You've spent ${(user.total_spent or 0):.2f} of your ${(user.usage_limit or 0):.2f} limit. This operation costs ~${(estimated_cost or 0):.2f}. Remaining: ${(remaining or 0):.2f}"
                }
            )
    
    def record_usage(
        self,
        user: User,
        operation: str,
        actual_cost: float,
        details: dict = None
    ) -> Transaction:
        """
        Record API usage and update user's total spent
        """
        # Create transaction record
        transaction = Transaction(
            user_id=user.id,
            operation=operation,
            cost=actual_cost,
            timestamp=datetime.utcnow(),
            details=json.dumps(details) if details else None
        )
        self.db.add(transaction)
        
        # Update user's total spent
        user.total_spent += actual_cost
        
        self.db.commit()
        self.db.refresh(transaction)
        
        logger.info(
            f"Usage recorded: user={user.email}, operation={operation}, "
            f"cost=${actual_cost:.4f}, total=${(user.total_spent or 0):.2f}"
        )
        
        return transaction
    
    def save_guide(
        self,
        user: User,
        guide_data: dict,
        cost: float
    ) -> Guide:
        """
        Save generated guide to database
        """
        guide = Guide(
            user_id=user.id,
            title=guide_data.get('title', 'Untitled Guide'),
            project_type=guide_data.get('project_type', 'general'),
            guide_json=json.dumps(guide_data),
            cost=cost,
            created_at=datetime.utcnow()
        )
        self.db.add(guide)
        self.db.commit()
        self.db.refresh(guide)
        
        return guide
    
    def estimate_guide_cost(self, prompt_length: int, num_images: int = 1) -> float:
        """
        Estimate cost for DIY guide generation using actual Gemini pricing
        
        Args:
            prompt_length: Length of user prompt in characters
            num_images: Number of images to process
        
        Returns:
            Estimated cost in dollars
        """
        cost = 0
        
        # LLM costs - Gemini 2.0 Flash
        # Input tokens: prompt + images
        prompt_tokens = prompt_length // 4  # Rough char to token conversion
        image_tokens = num_images * COSTS['tokens_per_image']
        total_input_tokens = prompt_tokens + image_tokens
        
        cost += total_input_tokens * COSTS['gemini_flash_input']
        cost += COSTS['avg_guide_output_tokens'] * COSTS['gemini_flash_output']
        
        # Image Generation - Imagen 3
        # 1× Transformation image (after visualization)
        cost += COSTS['imagen_1024']
        
        # 2× Progress images (demolition, near-complete)
        cost += 2 * COSTS['imagen_1024']
        
        return cost
    
    def get_user_stats(self, user: User) -> dict:
        """Get user usage statistics"""
        guide_count = self.db.query(Guide).filter(Guide.user_id == user.id).count()
        
        recent_transactions = self.db.query(Transaction)\
            .filter(Transaction.user_id == user.id)\
            .order_by(Transaction.timestamp.desc())\
            .limit(10)\
            .all()
        
        return {
            'email': user.email,
            'total_spent': user.total_spent,
            'usage_limit': user.usage_limit,
            'remaining': user.usage_limit - user.total_spent,
            'guide_count': guide_count,
            'recent_transactions': [
                {
                    'operation': t.operation,
                    'cost': t.cost,
                    'timestamp': t.timestamp.isoformat()
                }
                for t in recent_transactions
            ]
        }
