"""
AlloyDB AI Memory Service
Unified relational + vector storage for HomeView AI memory system
"""

import asyncpg
from typing import List, Dict, Optional, Any
from datetime import datetime
import json
from pgvector.asyncpg import register_vector
import logging

logger = logging.getLogger(__name__)


class AlloyDBMemoryService:
    """AlloyDB AI service for memory management with vector search."""

    def __init__(
        self,
        host: str,
        database: str,
        user: str,
        password: str,
        port: int = 5432
    ):
        """
        Initialize AlloyDB connection.

        Args:
            host: AlloyDB instance IP (private IP in VPC)
            database: Database name
            user: Database user
            password: Database password
            port: Database port (default 5432)
        """
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.port = port
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Create connection pool and register vector type."""
        self.pool = await asyncpg.create_pool(
            host=self.host,
            database=self.database,
            user=self.user,
            password=self.password,
            port=self.port,
            min_size=5,
            max_size=20,
            command_timeout=60
        )

        # Register pgvector type
        async with self.pool.acquire() as conn:
            await register_vector(conn)

        logger.info(f"Connected to AlloyDB: {self.database}")

    async def close(self):
        """Close connection pool."""
        if self.pool:
            await self.pool.close()

    # ========================================================================
    # CONVERSATIONAL MEMORY
    # ========================================================================

    async def save_message(
        self,
        user_id: str,
        thread_id: str,
        role: str,
        content: str,
        embedding: Optional[List[float]] = None,
        metadata: Optional[Dict] = None,
        importance_score: float = 0.5
    ) -> int:
        """
        Save chat message with optional embedding.

        Returns:
            Message ID
        """
        async with self.pool.acquire() as conn:
            # If no embedding provided, generate using AlloyDB AI function
            if embedding is None:
                row = await conn.fetchrow(
                    """
                    INSERT INTO chat_messages
                    (user_id, thread_id, role, content, embedding, metadata, importance_score)
                    VALUES ($1, $2, $3, $4, generate_embedding($4), $5, $6)
                    RETURNING id
                    """,
                    user_id, thread_id, role, content,
                    json.dumps(metadata or {}), importance_score
                )
            else:
                row = await conn.fetchrow(
                    """
                    INSERT INTO chat_messages
                    (user_id, thread_id, role, content, embedding, metadata, importance_score)
                    VALUES ($1, $2, $3, $4, $5::vector, $6, $7)
                    RETURNING id
                    """,
                    user_id, thread_id, role, content, embedding,
                    json.dumps(metadata or {}), importance_score
                )

            return row['id']

    async def get_conversation_history(
        self,
        thread_id: str,
        limit: int = 50,
        include_summaries: bool = True
    ) -> List[Dict]:
        """
        Retrieve conversation history with optional summaries.

        Returns:
            List of messages with metadata
        """
        async with self.pool.acquire() as conn:
            if include_summaries:
                rows = await conn.fetch(
                    """
                    SELECT
                        cm.id,
                        cm.role,
                        cm.content,
                        cm.metadata,
                        cm.importance_score,
                        cm.created_at,
                        cs.summary_text,
                        cs.description AS summary_description
                    FROM chat_messages cm
                    LEFT JOIN conversation_summaries cs ON cm.summary_id = cs.summary_id
                    WHERE cm.thread_id = $1
                    ORDER BY cm.created_at ASC
                    LIMIT $2
                    """,
                    thread_id, limit
                )
            else:
                rows = await conn.fetch(
                    """
                    SELECT id, role, content, metadata, importance_score, created_at
                    FROM chat_messages
                    WHERE thread_id = $1
                    ORDER BY cm.created_at ASC
                    LIMIT $2
                    """,
                    thread_id, limit
                )

            return [dict(row) for row in rows]

    async def search_similar_messages(
        self,
        user_id: str,
        query_text: str,
        k: int = 5,
        min_similarity: float = 0.7
    ) -> List[Dict]:
        """
        Semantic search across user's conversation history.

        Uses AlloyDB AI built-in function for embedding generation.

        Returns:
            List of similar messages with similarity scores
        """
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT
                    id,
                    thread_id,
                    content,
                    metadata,
                    created_at,
                    1 - (embedding <=> generate_embedding($2)) AS similarity
                FROM chat_messages
                WHERE user_id = $1
                    AND embedding IS NOT NULL
                    AND 1 - (embedding <=> generate_embedding($2)) >= $4
                ORDER BY embedding <=> generate_embedding($2)
                LIMIT $3
                """,
                user_id, query_text, k, min_similarity
            )

            return [dict(row) for row in rows]

    # ========================================================================
    # CONVERSATION SUMMARIES
    # ========================================================================

    async def save_summary(
        self,
        summary_id: str,
        thread_id: str,
        user_id: str,
        summary_text: str,
        original_message_ids: List[int],
        original_tokens: int,
        summary_tokens: int,
        description: Optional[str] = None
    ) -> int:
        """Save conversation summary."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO conversation_summaries
                (summary_id, thread_id, user_id, summary_text, description,
                 original_message_ids, message_count, original_tokens, summary_tokens)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                RETURNING id
                """,
                summary_id, thread_id, user_id, summary_text, description,
                json.dumps(original_message_ids), len(original_message_ids),
                original_tokens, summary_tokens
            )

            # Update original messages with summary_id
            await conn.execute(
                """
                UPDATE chat_messages
                SET summary_id = $1
                WHERE id = ANY($2::bigint[])
                """,
                summary_id, original_message_ids
            )

            return row['id']


    async def get_summary(self, summary_id: str) -> Optional[Dict]:
        """Retrieve summary by ID (for JIT expansion)."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT * FROM conversation_summaries
                WHERE summary_id = $1
                """,
                summary_id
            )
            return dict(row) if row else None

    # ========================================================================
    # FULL ANALYSIS STORAGE (JIT Retrieval)
    # ========================================================================

    async def save_full_analysis(
        self,
        analysis_id: str,
        user_id: str,
        analysis_data: Dict,
        analysis_type: str = "room"
    ) -> int:
        """Save full analysis for JIT retrieval."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO full_analyses
                (analysis_id, user_id, analysis_data, analysis_type)
                VALUES ($1, $2, $3, $4)
                RETURNING id
                """,
                analysis_id, user_id, json.dumps(analysis_data), analysis_type
            )
            return row['id']

    async def get_full_analysis(self, analysis_id: str) -> Optional[Dict]:
        """Retrieve full analysis by ID."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT analysis_data FROM full_analyses
                WHERE analysis_id = $1
                """,
                analysis_id
            )
            return json.loads(row['analysis_data']) if row else None

    # ========================================================================
    # MAINTENANCE
    # ========================================================================

    async def cleanup_expired_analyses(self) -> int:
        """Delete analyses older than 90 days."""
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "SELECT cleanup_expired_analyses()"
            )
            return int(result.split()[-1])

    async def get_token_savings_stats(self, user_id: Optional[str] = None) -> Dict:
        """Get statistics on token savings from summarization."""
        async with self.pool.acquire() as conn:
            if user_id:
                row = await conn.fetchrow(
                    """
                    SELECT
                        COUNT(*) as summary_count,
                        SUM(original_tokens) as total_original_tokens,
                        SUM(summary_tokens) as total_summary_tokens,
                        SUM(tokens_saved) as total_tokens_saved
                    FROM conversation_summaries
                    WHERE user_id = $1
                    """,
                    user_id
                )
            else:
                row = await conn.fetchrow(
                    """
                    SELECT
                        COUNT(*) as summary_count,
                        SUM(original_tokens) as total_original_tokens,
                        SUM(summary_tokens) as total_summary_tokens,
                        SUM(tokens_saved) as total_tokens_saved
                    FROM conversation_summaries
                    """
                )

            return dict(row) if row else {}
