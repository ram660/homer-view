"""
Activity Tracking Service
Track user actions and generate analytics
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON, Index
from sqlalchemy.orm import Session
from db_config import Base
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class Activity(Base):
    """User activity log"""
    __tablename__ = "activities"
    __table_args__ = (
        Index('idx_user_timestamp', 'user_id', 'timestamp'),
        Index('idx_action_type', 'action_type'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    action_type = Column(String, index=True)  # 'guide_generated', 'login', 'signup', etc.
    extra_data = Column(JSON)  # Additional data (renamed from 'metadata' to avoid SQLAlchemy reserved word)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    session_id = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)

class ActivityTracker:
    """Track user activities for analytics"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_activity(
        self,
        user_id: int,
        action_type: str,
        extra_data: dict = None,
        session_id: str = None,
        ip_address: str = None,
        user_agent: str = None
    ):
        """
        Log user activity

        Args:
            user_id: User ID
            action_type: Type of action (e.g., 'guide_generated', 'login')
            extra_data: Additional structured data
            session_id: Session identifier
            ip_address: User's IP
            user_agent: Browser user agent
        """
        activity = Activity(
            user_id=user_id,
            action_type=action_type,
            extra_data=extra_data,
            session_id=session_id,
            ip_address=ip_address,
            user_agent=user_agent,
            timestamp=datetime.utcnow()
        )
        
        self.db.add(activity)
        self.db.commit()
        
        logger.info(f"Activity logged: user={user_id}, action={action_type}")
    
    def get_user_activity(self, user_id: int, limit: int = 50):
        """Get recent activity for a user"""
        return self.db.query(Activity)\
            .filter(Activity.user_id == user_id)\
            .order_by(Activity.timestamp.desc())\
            .limit(limit)\
            .all()
    
    def get_analytics_summary(self, days: int = 30):
        """Get platform analytics summary"""
        from sqlalchemy import func
        from datetime import timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Total actions by type
        action_counts = self.db.query(
            Activity.action_type,
            func.count(Activity.id).label('count')
        ).filter(
            Activity.timestamp >= cutoff_date
        ).group_by(Activity.action_type).all()
        
        # Daily active users
        dau = self.db.query(
            func.count(func.distinct(Activity.user_id))
        ).filter(
            Activity.timestamp >= datetime.utcnow() - timedelta(days=1)
        ).scalar()
        
        # Most active users
        top_users = self.db.query(
            Activity.user_id,
            func.count(Activity.id).label('activity_count')
        ).filter(
            Activity.timestamp >= cutoff_date
        ).group_by(Activity.user_id)\
         .order_by(func.count(Activity.id).desc())\
         .limit(10).all()
        
        return {
            'action_counts': {action: count for action, count in action_counts},
            'daily_active_users': dau,
            'top_users': [{'user_id': uid, 'count': count} for uid, count in top_users],
            'period_days': days
        }
