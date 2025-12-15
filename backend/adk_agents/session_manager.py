"""
ADK Session Management with Lifecycle, Rewind, and Memory

Implements Google ADK session patterns:
- Session lifecycle (create → execute → suspend → resume → complete)
- Rewind capability for exploring alternatives
- Memory management for long-term context
- State persistence with Firestore

Based on: https://google.github.io/adk-docs/sessions/
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field, asdict
from enum import Enum
import json
from google.cloud import firestore

logger = logging.getLogger(__name__)


# ============================================================================
# Session Lifecycle States
# ============================================================================

class SessionStatus(str, Enum):
    """
    Session lifecycle states per ADK docs.
    
    Lifecycle flow:
    CREATED → ACTIVE → (SUSPENDED ⇄ ACTIVE)* → COMPLETED
                    ↘ ERROR
    """
    CREATED = "created"           # Session initialized, not yet started
    ACTIVE = "active"             # Currently processing user requests
    SUSPENDED = "suspended"       # Paused, can be resumed later
    COMPLETED = "completed"       # Successfully finished
    ERROR = "error"               # Terminated due to error
    REWOUND = "rewound"          # Restored to previous checkpoint


# ============================================================================
# Session State Models
# ============================================================================

@dataclass
class SessionCheckpoint:
    """
    Checkpoint for session rewind capability.
    
    Allows exploring alternative paths without losing progress.
    Example: User tries "modern kitchen" → doesn't like it → 
             rewind to checkpoint → try "rustic kitchen" instead
    """
    checkpoint_id: str
    timestamp: datetime
    turn_number: int
    state_snapshot: Dict[str, Any]
    user_message: str
    agent_response: Optional[str] = None
    parent_checkpoint_id: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to Firestore-compatible dictionary"""
        return {
            **asdict(self),
            'timestamp': self.timestamp.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SessionCheckpoint':
        """Restore from Firestore dictionary"""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


@dataclass
class ConversationMemory:
    """
    Long-term memory for multi-turn conversations.
    
    Stores conversation history beyond immediate context window.
    Enables: "Remember when we discussed the kitchen?" queries.
    """
    turn_number: int
    timestamp: datetime
    user_message: str
    agent_response: str
    context_used: List[str] = field(default_factory=list)  # Which memories were referenced
    importance_score: float = 0.0  # 0-1, for pruning old memories
    
    def to_dict(self) -> dict:
        return {
            **asdict(self),
            'timestamp': self.timestamp.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ConversationMemory':
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


@dataclass
class SessionState:
    """
    Complete session state with lifecycle management.
    
    Integrates:
    - Session lifecycle (status, timestamps)
    - Rewind checkpoints
    - Conversation memory
    - ADK state scoping (user_, session_, temp_)
    """
    # Core identifiers
    session_id: str
    user_id: str
    
    # Lifecycle
    status: SessionStatus = SessionStatus.CREATED
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    # Conversation tracking
    turn_number: int = 0
    total_tokens: int = 0
    total_cost_usd: float = 0.0
    
    # State storage (scoped keys)
    user_state: Dict[str, Any] = field(default_factory=dict)      # user_* keys
    session_state: Dict[str, Any] = field(default_factory=dict)   # session_* keys
    temp_state: Dict[str, Any] = field(default_factory=dict)      # temp_* keys
    
    # Rewind & Memory
    checkpoints: List[SessionCheckpoint] = field(default_factory=list)
    conversation_memory: List[ConversationMemory] = field(default_factory=list)
    current_checkpoint_id: Optional[str] = None
    
    # Project context (for HomeView)
    project_type: Optional[str] = None
    budget_cap_cad: Optional[float] = None
    
    def to_dict(self) -> dict:
        """Convert to Firestore-compatible dictionary"""
        return {
            'session_id': self.session_id,
            'user_id': self.user_id,
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'turn_number': self.turn_number,
            'total_tokens': self.total_tokens,
            'total_cost_usd': self.total_cost_usd,
            'user_state': self.user_state,
            'session_state': self.session_state,
            'temp_state': self.temp_state,
            'checkpoints': [cp.to_dict() for cp in self.checkpoints],
            'conversation_memory': [mem.to_dict() for mem in self.conversation_memory],
            'current_checkpoint_id': self.current_checkpoint_id,
            'project_type': self.project_type,
            'budget_cap_cad': self.budget_cap_cad,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SessionState':
        """Restore from Firestore dictionary"""
        data['status'] = SessionStatus(data['status'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        if data.get('completed_at'):
            data['completed_at'] = datetime.fromisoformat(data['completed_at'])
        
        data['checkpoints'] = [
            SessionCheckpoint.from_dict(cp) for cp in data.get('checkpoints', [])
        ]
        data['conversation_memory'] = [
            ConversationMemory.from_dict(mem) for mem in data.get('conversation_memory', [])
        ]
        
        return cls(**data)


# ============================================================================
# Session Manager
# ============================================================================

class ADKSessionManager:
    """
    Manages ADK session lifecycle, rewind, and memory.
    
    Features:
    1. Session Lifecycle: create → activate → suspend → resume → complete
    2. Rewind: Create checkpoints, restore to previous state
    3. Memory: Store conversation history with importance scoring
    4. State Scoping: user_ (persistent), session_ (project), temp_ (ephemeral)
    """
    
    def __init__(
        self,
        firestore_client: firestore.Client,
        collection_name: str = "adk_sessions"
    ):
        self.db = firestore_client
        self.collection = collection_name
        
        # Memory management settings
        self.max_memory_items = 100  # Prune oldest when exceeded
        self.memory_ttl_days = 90    # Auto-delete after 90 days
    
    # ========================================================================
    # Session Lifecycle
    # ========================================================================
    
    async def create_session(
        self,
        user_id: str,
        project_type: Optional[str] = None,
        budget_cap_cad: Optional[float] = None
    ) -> SessionState:
        """
        Create new session (CREATED state).
        
        Args:
            user_id: User identifier
            project_type: Type of renovation (kitchen, bathroom, etc.)
            budget_cap_cad: Budget limit in CAD
            
        Returns:
            New SessionState instance
        """
        import uuid
        session_id = str(uuid.uuid4())
        
        session = SessionState(
            session_id=session_id,
            user_id=user_id,
            project_type=project_type,
            budget_cap_cad=budget_cap_cad,
            status=SessionStatus.CREATED,
        )
        
        # Save to Firestore
        await self._save_session(session)
        
        logger.info(f"Session created: {session_id} for user {user_id}")
        return session
    
    async def activate_session(self, session_id: str) -> SessionState:
        """
        Transition session to ACTIVE state.
        
        Called when user starts interacting.
        """
        session = await self.load_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        if session.status == SessionStatus.CREATED:
            session.status = SessionStatus.ACTIVE
            session.updated_at = datetime.now()
            await self._save_session(session)
            logger.info(f"Session activated: {session_id}")
        
        return session
    
    async def suspend_session(self, session_id: str, reason: str = None) -> SessionState:
        """
        Suspend session for later resumption.
        
        Use cases:
        - User needs time to decide on design options
        - Waiting for contractor quotes
        - Multi-day renovation planning
        """
        session = await self.load_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        session.status = SessionStatus.SUSPENDED
        session.updated_at = datetime.now()
        
        if reason:
            session.session_state['suspension_reason'] = reason
        
        await self._save_session(session)
        logger.info(f"Session suspended: {session_id} - {reason}")
        return session
    
    async def resume_session(self, session_id: str) -> SessionState:
        """
        Resume suspended session.
        """
        session = await self.load_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        if session.status == SessionStatus.SUSPENDED:
            session.status = SessionStatus.ACTIVE
            session.updated_at = datetime.now()
            
            # Clear suspension reason
            session.session_state.pop('suspension_reason', None)
            
            await self._save_session(session)
            logger.info(f"Session resumed: {session_id}")
        
        return session
    
    async def complete_session(self, session_id: str, outcome: dict = None) -> SessionState:
        """
        Mark session as completed.
        
        Args:
            session_id: Session to complete
            outcome: Optional completion metadata (e.g., total cost, timeline)
        """
        session = await self.load_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        session.status = SessionStatus.COMPLETED
        session.completed_at = datetime.now()
        session.updated_at = datetime.now()
        
        if outcome:
            session.session_state['completion_outcome'] = outcome
        
        await self._save_session(session)
        logger.info(f"Session completed: {session_id}")
        return session
    
    # ========================================================================
    # Rewind Functionality
    # ========================================================================
    
    async def create_checkpoint(
        self,
        session_id: str,
        user_message: str,
        agent_response: Optional[str] = None
    ) -> str:
        """
        Create checkpoint for potential rewind.
        
        Example workflow:
        1. User: "Show me modern kitchen designs"
        2. Agent generates 3 designs
        3. **Create checkpoint before user chooses**
        4. User: "I like design #2, show variations"
        5. ... user doesn't like variations ...
        6. User: "Actually, let's try design #1 instead"
        7. **Rewind to checkpoint, explore design #1 path**
        
        Args:
            session_id: Current session
            user_message: User's message at this point
            agent_response: Agent's response (optional, can be added later)
            
        Returns:
            checkpoint_id for future rewind
        """
        session = await self.load_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        import uuid
        checkpoint_id = str(uuid.uuid4())
        
        # Snapshot current state
        checkpoint = SessionCheckpoint(
            checkpoint_id=checkpoint_id,
            timestamp=datetime.now(),
            turn_number=session.turn_number,
            state_snapshot={
                'user_state': session.user_state.copy(),
                'session_state': session.session_state.copy(),
                'temp_state': session.temp_state.copy(),
            },
            user_message=user_message,
            agent_response=agent_response,
            parent_checkpoint_id=session.current_checkpoint_id,
        )
        
        session.checkpoints.append(checkpoint)
        session.current_checkpoint_id = checkpoint_id
        session.updated_at = datetime.now()
        
        await self._save_session(session)
        logger.info(f"Checkpoint created: {checkpoint_id} at turn {session.turn_number}")
        
        return checkpoint_id
    
    async def rewind_to_checkpoint(
        self,
        session_id: str,
        checkpoint_id: str,
        discard_future: bool = False
    ) -> SessionState:
        """
        Rewind session to previous checkpoint.
        
        Args:
            session_id: Session to rewind
            checkpoint_id: Target checkpoint
            discard_future: If True, delete checkpoints after this one
            
        Returns:
            Restored SessionState
            
        Example:
            Checkpoints: A → B → C → D (current)
            Rewind to B with discard_future=True
            Result: A → B (current), C and D deleted
        """
        session = await self.load_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        # Find target checkpoint
        checkpoint = next(
            (cp for cp in session.checkpoints if cp.checkpoint_id == checkpoint_id),
            None
        )
        
        if not checkpoint:
            raise ValueError(f"Checkpoint not found: {checkpoint_id}")
        
        # Restore state from checkpoint
        snapshot = checkpoint.state_snapshot
        session.user_state = snapshot['user_state'].copy()
        session.session_state = snapshot['session_state'].copy()
        session.temp_state = snapshot['temp_state'].copy()
        session.turn_number = checkpoint.turn_number
        session.current_checkpoint_id = checkpoint_id
        session.status = SessionStatus.REWOUND
        session.updated_at = datetime.now()
        
        # Optionally discard future checkpoints
        if discard_future:
            checkpoint_index = next(
                i for i, cp in enumerate(session.checkpoints)
                if cp.checkpoint_id == checkpoint_id
            )
            session.checkpoints = session.checkpoints[:checkpoint_index + 1]
            logger.info(f"Discarded {len(session.checkpoints) - checkpoint_index - 1} future checkpoints")
        
        await self._save_session(session)
        logger.info(f"Session rewound to checkpoint {checkpoint_id}")
        
        return session
    
    async def list_checkpoints(self, session_id: str) -> List[SessionCheckpoint]:
        """Get all checkpoints for a session"""
        session = await self.load_session(session_id)
        if not session:
            return []
        return session.checkpoints
    
    # ========================================================================
    # Memory Management
    # ========================================================================
    
    async def add_memory(
        self,
        session_id: str,
        user_message: str,
        agent_response: str,
        context_used: List[str] = None,
        importance_score: float = 0.5
    ) -> None:
        """
        Store conversation turn in long-term memory.
        
        Memory enables:
        - "Remember when we discussed X?" queries
        - Contextual recommendations based on past preferences
        - Consistency across long renovation timelines
        
        Args:
            session_id: Current session
            user_message: User's message
            agent_response: Agent's response
            context_used: Which past memories were referenced
            importance_score: 0-1, higher = more important to keep
        """
        session = await self.load_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        memory = ConversationMemory(
            turn_number=session.turn_number,
            timestamp=datetime.now(),
            user_message=user_message,
            agent_response=agent_response,
            context_used=context_used or [],
            importance_score=importance_score,
        )
        
        session.conversation_memory.append(memory)
        session.turn_number += 1
        session.updated_at = datetime.now()
        
        # Prune old memories if exceeded max
        if len(session.conversation_memory) > self.max_memory_items:
            session.conversation_memory = self._prune_memories(session.conversation_memory)
        
        await self._save_session(session)
        logger.debug(f"Memory added: turn {memory.turn_number}")
    
    def _prune_memories(self, memories: List[ConversationMemory]) -> List[ConversationMemory]:
        """
        Prune least important memories to stay under limit.
        
        Strategy:
        1. Keep all memories from last 7 days
        2. For older memories, keep by importance_score
        """
        cutoff_date = datetime.now() - timedelta(days=7)
        
        recent = [m for m in memories if m.timestamp > cutoff_date]
        older = [m for m in memories if m.timestamp <= cutoff_date]
        
        # Sort older by importance, keep top N
        older_sorted = sorted(older, key=lambda m: m.importance_score, reverse=True)
        keep_count = max(0, self.max_memory_items - len(recent))
        
        result = recent + older_sorted[:keep_count]
        logger.info(f"Pruned memories: {len(memories)} → {len(result)}")
        
        return result
    
    async def search_memories(
        self,
        session_id: str,
        query: str,
        limit: int = 5
    ) -> List[ConversationMemory]:
        """
        Search conversation memory for relevant context.
        
        Simple keyword matching for now.
        Future: Use embeddings for semantic search.
        """
        session = await self.load_session(session_id)
        if not session:
            return []
        
        query_lower = query.lower()
        
        # Score memories by keyword match
        scored_memories = []
        for mem in session.conversation_memory:
            score = 0.0
            if query_lower in mem.user_message.lower():
                score += 1.0
            if query_lower in mem.agent_response.lower():
                score += 0.5
            
            # Boost recent memories
            age_days = (datetime.now() - mem.timestamp).days
            recency_bonus = max(0, 1.0 - age_days / 30)
            score += recency_bonus * 0.3
            
            if score > 0:
                scored_memories.append((score, mem))
        
        # Sort by score and return top N
        scored_memories.sort(key=lambda x: x[0], reverse=True)
        return [mem for _, mem in scored_memories[:limit]]
    
    # ========================================================================
    # State Scoping Helpers
    # ========================================================================
    
    async def set_user_state(self, session_id: str, key: str, value: Any) -> None:
        """Set user-scoped state (persists across all sessions)"""
        session = await self.load_session(session_id)
        if session:
            session.user_state[key] = value
            session.updated_at = datetime.now()
            await self._save_session(session)
    
    async def set_session_state(self, session_id: str, key: str, value: Any) -> None:
        """Set session-scoped state (persists for this renovation project)"""
        session = await self.load_session(session_id)
        if session:
            session.session_state[key] = value
            session.updated_at = datetime.now()
            await self._save_session(session)
    
    async def set_temp_state(self, session_id: str, key: str, value: Any) -> None:
        """Set temporary state (cleared at end of turn)"""
        session = await self.load_session(session_id)
        if session:
            session.temp_state[key] = value
            # Don't save - temp state is ephemeral
    
    async def clear_temp_state(self, session_id: str) -> None:
        """Clear all temporary state"""
        session = await self.load_session(session_id)
        if session:
            session.temp_state = {}
            await self._save_session(session)
    
    # ========================================================================
    # Persistence
    # ========================================================================
    
    async def _save_session(self, session: SessionState) -> None:
        """Save session to Firestore"""
        try:
            doc_ref = self.db.collection(self.collection).document(session.session_id)
            doc_ref.set(session.to_dict(), merge=True)
            logger.debug(f"Session saved: {session.session_id}")
        except Exception as e:
            logger.error(f"Failed to save session: {e}")
            raise
    
    async def load_session(self, session_id: str) -> Optional[SessionState]:
        """Load session from Firestore"""
        try:
            doc_ref = self.db.collection(self.collection).document(session_id)
            doc = doc_ref.get()
            
            if doc.exists:
                return SessionState.from_dict(doc.to_dict())
            return None
        except Exception as e:
            logger.error(f"Failed to load session: {e}")
            raise
    
    async def list_user_sessions(
        self,
        user_id: str,
        status_filter: Optional[SessionStatus] = None,
        limit: int = 50
    ) -> List[SessionState]:
        """List all sessions for a user"""
        try:
            query = self.db.collection(self.collection).where('user_id', '==', user_id)
            
            if status_filter:
                query = query.where('status', '==', status_filter.value)
            
            query = query.order_by('updated_at', direction=firestore.Query.DESCENDING).limit(limit)
            
            sessions = []
            for doc in query.stream():
                sessions.append(SessionState.from_dict(doc.to_dict()))
            
            return sessions
        except Exception as e:
            logger.error(f"Failed to list sessions: {e}")
            raise
