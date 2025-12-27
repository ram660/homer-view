"""
Studio → Guide Session Manager

Manages data transfer between Transform Studio and DIY Guide pages.
Uses Firestore for session persistence with 1-hour TTL.

Features:
- Export Studio results (images, analysis, workflow metadata)
- Import Studio data into Guide generation
- Automatic cleanup after 1 hour
- Session validation and error handling
"""

import logging
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from google.cloud import firestore

from adk_config import get_firestore_client

logger = logging.getLogger(__name__)


class StudioGuideSessionManager:
    """
    Manages session state transfer between Studio and Guide.
    
    Uses Firestore collection: 'studio_guide_sessions'
    TTL: 1 hour (auto-cleanup via Firestore TTL policy)
    """
    
    def __init__(self):
        self.db = get_firestore_client()
        self.collection_name = "studio_guide_sessions"
        self.ttl_hours = 1
        
        logger.info(f"✅ StudioGuideSessionManager initialized (TTL: {self.ttl_hours}h)")
    
    async def export_studio_to_guide(
        self,
        original_image_url: str,
        transformed_image_url: Optional[str] = None,
        workflow_type: str = "unknown",
        workflow_params: Optional[Dict[str, Any]] = None,
        analysis: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Export Studio results for Guide consumption.
        
        Args:
            original_image_url: Base64 or GCS URL of original image
            transformed_image_url: Base64 or GCS URL of transformed image
            workflow_type: Studio workflow used (virtual-staging, material-swap, etc.)
            workflow_params: Parameters used in workflow
            analysis: Comprehensive analysis data (dimensions, materials, hazards)
            metadata: Additional metadata (generation time, cost, etc.)
        
        Returns:
            guide_session_id: UUID for retrieving data in Guide page
        """
        guide_session_id = str(uuid.uuid4())
        expires_at = datetime.utcnow() + timedelta(hours=self.ttl_hours)
        
        session_data = {
            "guide_session_id": guide_session_id,
            "original_image_url": original_image_url,
            "transformed_image_url": transformed_image_url,
            "workflow_type": workflow_type,
            "workflow_params": workflow_params or {},
            "analysis": analysis or {},
            "metadata": metadata or {},
            "created_at": firestore.SERVER_TIMESTAMP,
            "expires_at": expires_at,
            "ttl": self.ttl_hours * 3600  # seconds
        }
        
        try:
            # Save to Firestore
            doc_ref = self.db.collection(self.collection_name).document(guide_session_id)
            doc_ref.set(session_data)
            
            logger.info(f"✅ Studio data exported: {guide_session_id} (expires: {expires_at})")
            logger.debug(f"   Workflow: {workflow_type}")
            logger.debug(f"   Has analysis: {bool(analysis)}")
            logger.debug(f"   Has transformation: {bool(transformed_image_url)}")
            
            return guide_session_id
            
        except Exception as e:
            logger.error(f"❌ Failed to export Studio data: {e}")
            raise
    
    async def import_studio_to_guide(
        self,
        guide_session_id: str
    ) -> Dict[str, Any]:
        """
        Retrieve Studio results for Guide generation.
        
        Args:
            guide_session_id: UUID from export_studio_to_guide
        
        Returns:
            Session data dict with Studio results
        
        Raises:
            ValueError: If session not found or expired
        """
        try:
            doc_ref = self.db.collection(self.collection_name).document(guide_session_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                logger.warning(f"⚠️ Session not found: {guide_session_id}")
                raise ValueError("Studio session not found or expired")
            
            session_data = doc.to_dict()
            
            # Check expiration
            expires_at = session_data.get("expires_at")
            if expires_at and expires_at < datetime.utcnow():
                logger.warning(f"⚠️ Session expired: {guide_session_id}")
                # Clean up expired session
                doc_ref.delete()
                raise ValueError("Studio session has expired")
            
            logger.info(f"✅ Studio data imported: {guide_session_id}")
            logger.debug(f"   Workflow: {session_data.get('workflow_type')}")
            
            return session_data
            
        except Exception as e:
            logger.error(f"❌ Failed to import Studio data: {e}")
            raise
    
    async def delete_session(self, guide_session_id: str) -> None:
        """Delete session data (cleanup after Guide generation)."""
        try:
            doc_ref = self.db.collection(self.collection_name).document(guide_session_id)
            doc_ref.delete()
            logger.info(f"🗑️ Session deleted: {guide_session_id}")
        except Exception as e:
            logger.error(f"❌ Failed to delete session: {e}")


# Singleton instance
_session_manager: Optional[StudioGuideSessionManager] = None


def get_studio_guide_session_manager() -> StudioGuideSessionManager:
    """Get singleton instance of StudioGuideSessionManager."""
    global _session_manager
    if _session_manager is None:
        _session_manager = StudioGuideSessionManager()
    return _session_manager

