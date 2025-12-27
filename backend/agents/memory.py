"""
Agent Memory System - 3-Layer Architecture

Implements Google Cloud ADK memory patterns:
1. Long-Term Knowledge Base: Vector search, structured analytics, raw data
2. Working Memory: Conversational context, fast caching
3. Transactional Memory: ACID-compliant audit logs, state management
"""

import logging
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class MemoryScope(Enum):
    """Memory scope classification."""
    USER = "user"           # Persists across sessions per user
    SESSION = "session"     # Persists for current session only
    TEMPORARY = "temp"      # Only during workflow execution


@dataclass
class MemoryEntry:
    """Single memory entry."""
    key: str
    value: Any
    scope: MemoryScope
    created_at: datetime
    expires_at: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def is_expired(self) -> bool:
        """Check if entry has expired."""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            "key": self.key,
            "value": self.value,
            "scope": self.scope.value,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "metadata": self.metadata
        }


class AgentMemory:
    """
    3-Layer memory architecture for agents.
    
    Layers:
    1. Long-Term: Persistent knowledge, vector search, analytics
    2. Working: Session context, fast cache (in-memory for now, Redis later)
    3. Transactional: Audit logs, state snapshots
    
    Current implementation uses in-memory storage.
    Production should integrate:
    - Vertex AI Search for vector embeddings
    - Memorystore/Redis for working memory
    - Cloud SQL for transactional logs
    - BigQuery for analytics
    """
    
    def __init__(self, agent_name: str, session_id: Optional[str] = None):
        """
        Initialize agent memory.
        
        Args:
            agent_name: Name of the agent
            session_id: Optional session identifier
        """
        self.agent_name = agent_name
        self.session_id = session_id or f"session_{datetime.now().timestamp()}"
        
        # In-memory storage (replace with cloud services in production)
        self._long_term: Dict[str, MemoryEntry] = {}
        self._working: Dict[str, MemoryEntry] = {}
        self._transactional: List[Dict[str, Any]] = []
        
        logger.info(f"✅ AgentMemory initialized for {agent_name} (session: {self.session_id})")
    
    # ========================================================================
    # Long-Term Knowledge Base
    # ========================================================================
    
    def store_knowledge(
        self,
        key: str,
        value: Any,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Store long-term knowledge.
        
        In production: Store in Vertex AI Search + BigQuery
        
        Args:
            key: Unique identifier
            value: Knowledge to store
            metadata: Optional metadata (tags, embeddings, etc.)
        """
        entry = MemoryEntry(
            key=key,
            value=value,
            scope=MemoryScope.USER,
            created_at=datetime.now(),
            metadata=metadata
        )
        self._long_term[key] = entry
        logger.debug(f"📚 Stored long-term knowledge: {key}")
    
    def retrieve_knowledge(self, key: str) -> Optional[Any]:
        """
        Retrieve long-term knowledge.
        
        Args:
            key: Knowledge key
            
        Returns:
            Stored value or None
        """
        entry = self._long_term.get(key)
        if entry and not entry.is_expired():
            logger.debug(f"📖 Retrieved long-term knowledge: {key}")
            return entry.value
        return None
    
    def search_knowledge(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search knowledge base (vector similarity in production).
        
        In production: Use Vertex AI Search with embeddings
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of relevant knowledge entries
        """
        # Simple keyword matching for now
        results = []
        for key, entry in self._long_term.items():
            if query.lower() in str(entry.value).lower():
                results.append({
                    "key": key,
                    "value": entry.value,
                    "metadata": entry.metadata,
                    "created_at": entry.created_at.isoformat()
                })
        
        logger.debug(f"🔍 Knowledge search for '{query}': {len(results)} results")
        return results[:top_k]
    
    # ========================================================================
    # Working Memory (Session Context)
    # ========================================================================
    
    def set_context(
        self,
        key: str,
        value: Any,
        ttl_seconds: Optional[int] = None
    ) -> None:
        """
        Set working memory context.
        
        In production: Store in Memorystore/Redis
        
        Args:
            key: Context key
            value: Context value
            ttl_seconds: Time to live in seconds
        """
        expires_at = None
        if ttl_seconds:
            expires_at = datetime.now() + timedelta(seconds=ttl_seconds)
        
        entry = MemoryEntry(
            key=key,
            value=value,
            scope=MemoryScope.SESSION,
            created_at=datetime.now(),
            expires_at=expires_at
        )
        self._working[key] = entry
        logger.debug(f"💭 Set working context: {key} (TTL: {ttl_seconds}s)")
    
    def get_context(self, key: str) -> Optional[Any]:
        """
        Get working memory context.
        
        Args:
            key: Context key
            
        Returns:
            Context value or None
        """
        entry = self._working.get(key)
        if entry:
            if entry.is_expired():
                del self._working[key]
                logger.debug(f"⏰ Context expired: {key}")
                return None
            logger.debug(f"💡 Retrieved context: {key}")
            return entry.value
        return None
    
    def clear_context(self) -> None:
        """Clear all working memory for this session."""
        self._working.clear()
        logger.info(f"🧹 Cleared working memory for session {self.session_id}")
    
    # ========================================================================
    # Transactional Memory (Audit Logs & State)
    # ========================================================================
    
    def log_transaction(
        self,
        action: str,
        data: Dict[str, Any],
        status: str = "success"
    ) -> None:
        """
        Log transactional event.
        
        In production: Store in Cloud SQL
        
        Args:
            action: Action performed
            data: Transaction data
            status: Transaction status
        """
        transaction = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.agent_name,
            "session_id": self.session_id,
            "action": action,
            "status": status,
            "data": data
        }
        self._transactional.append(transaction)
        logger.debug(f"📝 Logged transaction: {action} ({status})")
    
    def get_transaction_history(
        self,
        limit: int = 10,
        action_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get transaction history.
        
        Args:
            limit: Maximum number of transactions
            action_filter: Optional action type filter
            
        Returns:
            List of transactions
        """
        transactions = self._transactional
        
        if action_filter:
            transactions = [
                t for t in transactions
                if t["action"] == action_filter
            ]
        
        logger.debug(f"📋 Retrieved {len(transactions[:limit])} transactions")
        return transactions[-limit:]
    
    def save_state_snapshot(self, state: Dict[str, Any]) -> str:
        """
        Save state snapshot for recovery.
        
        In production: Store in Cloud SQL
        
        Args:
            state: Current agent state
            
        Returns:
            Snapshot ID
        """
        snapshot_id = f"snapshot_{datetime.now().timestamp()}"
        self.log_transaction(
            action="state_snapshot",
            data={
                "snapshot_id": snapshot_id,
                "state": state
            }
        )
        logger.info(f"💾 Saved state snapshot: {snapshot_id}")
        return snapshot_id
    
    def restore_state_snapshot(self, snapshot_id: str) -> Optional[Dict[str, Any]]:
        """
        Restore state from snapshot.
        
        Args:
            snapshot_id: Snapshot identifier
            
        Returns:
            Restored state or None
        """
        for transaction in reversed(self._transactional):
            if (transaction["action"] == "state_snapshot" and
                transaction["data"].get("snapshot_id") == snapshot_id):
                logger.info(f"♻️ Restored state from snapshot: {snapshot_id}")
                return transaction["data"]["state"]
        
        logger.warning(f"⚠️ Snapshot not found: {snapshot_id}")
        return None
    
    # ========================================================================
    # Utility Methods
    # ========================================================================
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """
        Get memory usage statistics.
        
        Returns:
            Memory statistics
        """
        return {
            "agent_name": self.agent_name,
            "session_id": self.session_id,
            "long_term_entries": len(self._long_term),
            "working_entries": len(self._working),
            "transactions": len(self._transactional),
            "memory_scopes": {
                "user": len([e for e in self._long_term.values() if e.scope == MemoryScope.USER]),
                "session": len([e for e in self._working.values() if e.scope == MemoryScope.SESSION])
            }
        }
    
    def export_memory(self) -> Dict[str, Any]:
        """
        Export all memory for backup/analysis.
        
        Returns:
            Complete memory export
        """
        return {
            "agent_name": self.agent_name,
            "session_id": self.session_id,
            "exported_at": datetime.now().isoformat(),
            "long_term": [entry.to_dict() for entry in self._long_term.values()],
            "working": [entry.to_dict() for entry in self._working.values()],
            "transactions": self._transactional
        }
