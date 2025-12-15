"""
Integration guide for ADK Session Manager

Shows how to use session lifecycle, rewind, and memory in agents.
"""

from adk_agents.session_manager import ADKSessionManager, SessionStatus
from google.cloud import firestore
import asyncio


# ============================================================================
# Example 1: Basic Session Lifecycle in Visual Transformation Agent
# ============================================================================

async def visual_transformation_with_lifecycle():
    """
    Complete workflow with session management.
    
    User flow:
    1. Start new kitchen renovation project
    2. Upload image
    3. Request transformation
    4. Create checkpoint before transformation
    5. If user doesn't like result → rewind and try different style
    """
    
    # Initialize session manager
    db = firestore.Client()
    session_mgr = ADKSessionManager(db)
    
    # 1. Create session
    session = await session_mgr.create_session(
        user_id="user_123",
        project_type="kitchen",
        budget_cap_cad=15000.00
    )
    print(f"✅ Session created: {session.session_id}")
    
    # 2. Activate when user starts interacting
    session = await session_mgr.activate_session(session.session_id)
    print(f"✅ Session activated: {session.status}")
    
    # 3. Store user preferences (user_* = persistent across all projects)
    await session_mgr.set_user_state(
        session.session_id,
        "preferred_styles",
        ["modern", "scandinavian"]
    )
    
    # 4. Store project data (session_* = this renovation only)
    await session_mgr.set_session_state(
        session.session_id,
        "room_dimensions",
        {"width_m": 4.2, "length_m": 3.5, "ceiling_height_m": 2.7}
    )
    
    # 5. CREATE CHECKPOINT before transformation
    checkpoint_id = await session_mgr.create_checkpoint(
        session.session_id,
        user_message="Show me modern kitchen designs"
    )
    print(f"✅ Checkpoint created: {checkpoint_id}")
    
    # 6. Run transformation agent
    transformation_result = {
        "style": "modern",
        "transformed_image_url": "gs://bucket/image123.jpg",
        "cost_estimate": 12500.00
    }
    
    # 7. Store result in session state
    await session_mgr.set_session_state(
        session.session_id,
        "transformations",
        [transformation_result]
    )
    
    # 8. Add to conversation memory
    await session_mgr.add_memory(
        session.session_id,
        user_message="Show me modern kitchen designs",
        agent_response=f"Generated modern design, estimated cost: ${transformation_result['cost_estimate']}",
        importance_score=0.8  # High importance - user's primary request
    )
    
    # 9. User doesn't like result - REWIND
    print("\n🔄 User requests different style, rewinding...")
    session = await session_mgr.rewind_to_checkpoint(
        session.session_id,
        checkpoint_id,
        discard_future=True  # Delete the modern design attempt
    )
    print(f"✅ Rewound to checkpoint, status: {session.status}")
    
    # 10. Try alternative path (rustic style)
    alternative_result = {
        "style": "rustic",
        "transformed_image_url": "gs://bucket/image456.jpg",
        "cost_estimate": 11200.00
    }
    
    await session_mgr.set_session_state(
        session.session_id,
        "transformations",
        [alternative_result]  # Only rustic design now
    )
    
    # 11. User approves - complete session
    session = await session_mgr.complete_session(
        session.session_id,
        outcome={
            "final_style": "rustic",
            "total_cost_cad": 11200.00,
            "materials_ordered": True
        }
    )
    print(f"✅ Session completed: {session.status}")
    print(f"   Completion time: {session.completed_at}")


# ============================================================================
# Example 2: Long-Running Multi-Day Project with Suspend/Resume
# ============================================================================

async def multi_day_project_workflow():
    """
    User plans renovation over multiple days.
    
    Day 1: Upload images, get initial designs
    Day 2: Review with contractor, get quotes
    Day 3: Finalize materials and order
    """
    
    db = firestore.Client()
    session_mgr = ADKSessionManager(db)
    
    # === Day 1: Initial design ===
    session = await session_mgr.create_session(
        user_id="user_456",
        project_type="bathroom"
    )
    session = await session_mgr.activate_session(session.session_id)
    
    await session_mgr.set_session_state(
        session.session_id,
        "design_options",
        [
            {"style": "spa", "cost": 8500},
            {"style": "modern", "cost": 9200},
        ]
    )
    
    # User needs to think - suspend session
    session = await session_mgr.suspend_session(
        session.session_id,
        reason="Waiting for contractor feedback"
    )
    print(f"📅 Day 1 complete - Session suspended")
    
    # === Day 2: Resume session ===
    session = await session_mgr.resume_session(session.session_id)
    print(f"📅 Day 2 - Session resumed: {session.status}")
    
    # User chose spa style
    await session_mgr.set_session_state(
        session.session_id,
        "selected_design",
        {"style": "spa", "cost": 8500}
    )
    
    # Search memory for context
    memories = await session_mgr.search_memories(
        session.session_id,
        query="design options",
        limit=3
    )
    print(f"🧠 Found {len(memories)} relevant memories")
    
    # Suspend again
    session = await session_mgr.suspend_session(
        session.session_id,
        reason="Waiting for material delivery estimate"
    )
    
    # === Day 3: Finalize ===
    session = await session_mgr.resume_session(session.session_id)
    
    await session_mgr.complete_session(
        session.session_id,
        outcome={"materials_ordered": True, "estimated_completion": "2 weeks"}
    )
    print(f"✅ Project finalized on Day 3")


# ============================================================================
# Example 3: Memory-Based Recommendations
# ============================================================================

async def memory_based_recommendations():
    """
    Use conversation memory to make contextual recommendations.
    
    Scenario:
    - User mentioned preferring white cabinets in Turn 1
    - User asked about countertops in Turn 5
    - Agent should recommend white cabinet-compatible countertops
    """
    
    db = firestore.Client()
    session_mgr = ADKSessionManager(db)
    
    session = await session_mgr.create_session(user_id="user_789")
    session = await session_mgr.activate_session(session.session_id)
    
    # Turn 1: User mentions preference
    await session_mgr.add_memory(
        session.session_id,
        user_message="I love the look of white shaker cabinets",
        agent_response="Great choice! White shaker cabinets are classic and versatile.",
        importance_score=0.9  # High importance - user preference
    )
    
    # Turns 2-4: Other conversation...
    
    # Turn 5: User asks about countertops
    user_query = "What countertops would you recommend?"
    
    # Search memory for relevant context
    relevant_memories = await session_mgr.search_memories(
        session.session_id,
        query="cabinets white",
        limit=3
    )
    
    if relevant_memories:
        context = relevant_memories[0]
        response = f"""Based on your preference for white shaker cabinets (mentioned earlier),
        I recommend:
        1. White quartz countertops - clean, modern look
        2. Light gray granite - subtle contrast
        3. Butcher block - warm, rustic complement
        
        All pair beautifully with white cabinets!"""
        
        print(f"🧠 Used memory from turn {context.turn_number} for personalized recommendation")
    else:
        response = "Here are popular countertop options..."
    
    # Store this turn in memory, referencing which past memories were used
    await session_mgr.add_memory(
        session.session_id,
        user_message=user_query,
        agent_response=response,
        context_used=[mem.turn_number for mem in relevant_memories],
        importance_score=0.7
    )


# ============================================================================
# Example 4: Checkpoint Tree for Exploring Alternatives
# ============================================================================

async def explore_design_alternatives():
    """
    Create checkpoint tree to explore multiple design paths.
    
    Tree structure:
                    Initial Upload
                          |
                    Checkpoint A
                    /            \
            Modern Path      Rustic Path
                |                 |
          Checkpoint B      Checkpoint C
              |                   |
        Darker Modern      Lighter Rustic
    """
    
    db = firestore.Client()
    session_mgr = ADKSessionManager(db)
    
    session = await session_mgr.create_session(user_id="user_999")
    session = await session_mgr.activate_session(session.session_id)
    
    # Initial state
    await session_mgr.set_session_state(
        session.session_id,
        "uploaded_image",
        "gs://bucket/original.jpg"
    )
    
    # Checkpoint A: Before choosing style direction
    checkpoint_a = await session_mgr.create_checkpoint(
        session.session_id,
        user_message="Show me design options"
    )
    print(f"📍 Checkpoint A created")
    
    # === Path 1: Modern ===
    await session_mgr.set_session_state(
        session.session_id,
        "current_style",
        "modern"
    )
    
    checkpoint_b = await session_mgr.create_checkpoint(
        session.session_id,
        user_message="Make it darker"
    )
    print(f"📍 Checkpoint B created (modern path)")
    
    # Try darker modern
    await session_mgr.set_session_state(
        session.session_id,
        "color_variant",
        "dark_modern"
    )
    
    # User doesn't like it - go back to Checkpoint A
    print(f"\n🔄 User wants to try rustic instead, rewinding to Checkpoint A...")
    session = await session_mgr.rewind_to_checkpoint(
        session.session_id,
        checkpoint_a,
        discard_future=True  # Delete modern path
    )
    
    # === Path 2: Rustic ===
    await session_mgr.set_session_state(
        session.session_id,
        "current_style",
        "rustic"
    )
    
    checkpoint_c = await session_mgr.create_checkpoint(
        session.session_id,
        user_message="Make it lighter"
    )
    print(f"📍 Checkpoint C created (rustic path)")
    
    # Try lighter rustic
    await session_mgr.set_session_state(
        session.session_id,
        "color_variant",
        "light_rustic"
    )
    
    # User loves it!
    print(f"✅ User approved light rustic design")
    
    # List all checkpoints to show tree
    checkpoints = await session_mgr.list_checkpoints(session.session_id)
    print(f"\n📍 Checkpoint tree ({len(checkpoints)} nodes):")
    for cp in checkpoints:
        print(f"   - {cp.checkpoint_id[:8]}... (turn {cp.turn_number}): {cp.user_message}")


# ============================================================================
# Example 5: Integration with FastAPI Endpoint
# ============================================================================

"""
Example FastAPI integration:

from fastapi import APIRouter, HTTPException
from adk_agents.session_manager import ADKSessionManager
from google.cloud import firestore

router = APIRouter(prefix="/api/v1/sessions")

# Initialize session manager globally
db = firestore.Client()
session_mgr = ADKSessionManager(db)


@router.post("/create")
async def create_session(user_id: str, project_type: str = None):
    '''Create new renovation session'''
    session = await session_mgr.create_session(
        user_id=user_id,
        project_type=project_type
    )
    return {
        "session_id": session.session_id,
        "status": session.status.value,
        "created_at": session.created_at.isoformat()
    }


@router.post("/{session_id}/checkpoint")
async def create_checkpoint(session_id: str, user_message: str):
    '''Create rewind checkpoint'''
    checkpoint_id = await session_mgr.create_checkpoint(
        session_id=session_id,
        user_message=user_message
    )
    return {
        "checkpoint_id": checkpoint_id,
        "message": "Checkpoint created - you can rewind to this point later"
    }


@router.post("/{session_id}/rewind")
async def rewind_session(session_id: str, checkpoint_id: str):
    '''Rewind to previous checkpoint'''
    session = await session_mgr.rewind_to_checkpoint(
        session_id=session_id,
        checkpoint_id=checkpoint_id,
        discard_future=True
    )
    return {
        "status": "rewound",
        "current_turn": session.turn_number,
        "message": "Session restored to checkpoint"
    }


@router.get("/{session_id}/history")
async def get_session_history(session_id: str):
    '''Get conversation memory for timeline UI'''
    session = await session_mgr.load_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")
    
    return {
        "session_id": session.session_id,
        "turn_count": session.turn_number,
        "memory": [
            {
                "turn": mem.turn_number,
                "timestamp": mem.timestamp.isoformat(),
                "user_message": mem.user_message,
                "agent_response": mem.agent_response[:200] + "..."  # Truncate
            }
            for mem in session.conversation_memory
        ],
        "checkpoints": [
            {
                "checkpoint_id": cp.checkpoint_id,
                "turn": cp.turn_number,
                "user_message": cp.user_message
            }
            for cp in session.checkpoints
        ]
    }


@router.post("/{session_id}/suspend")
async def suspend_session(session_id: str, reason: str = None):
    '''Suspend session for later resumption'''
    session = await session_mgr.suspend_session(session_id, reason)
    return {
        "status": session.status.value,
        "message": f"Session suspended: {reason}"
    }


@router.post("/{session_id}/resume")
async def resume_session(session_id: str):
    '''Resume suspended session'''
    session = await session_mgr.resume_session(session_id)
    return {
        "status": session.status.value,
        "turn_count": session.turn_number,
        "message": "Session resumed"
    }
"""


# ============================================================================
# Run Examples
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("ADK Session Manager - Integration Examples")
    print("=" * 70)
    
    # Run example workflows
    asyncio.run(visual_transformation_with_lifecycle())
    print("\n" + "=" * 70 + "\n")
    
    asyncio.run(multi_day_project_workflow())
    print("\n" + "=" * 70 + "\n")
    
    asyncio.run(memory_based_recommendations())
    print("\n" + "=" * 70 + "\n")
    
    asyncio.run(explore_design_alternatives())
