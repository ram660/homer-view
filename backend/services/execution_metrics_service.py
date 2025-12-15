"""
Execution Metrics Service - Persist workflow analytics to database

Converts execution log events into structured database records for:
- Long-term trend analysis
- Performance monitoring
- User behavior insights
- Cost optimization
"""

import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.execution_metrics import (
    Base, WorkflowMetric, UserBehaviorMetric, 
    AIPerformanceMetric, ErrorLog
)
from config import settings

logger = logging.getLogger(__name__)


class ExecutionMetricsService:
    """Service for persisting execution log data to database."""
    
    def __init__(self, database_url: str = None):
        """Initialize database connection."""
        self.database_url = database_url or settings.database_url
        self.engine = create_engine(self.database_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        logger.info("Execution metrics service initialized")
    
    def process_execution_log(self, log_file_path: Path) -> Dict[str, Any]:
        """
        Process a complete execution log file and persist metrics.
        
        Args:
            log_file_path: Path to .jsonl execution log file
            
        Returns:
            Summary of metrics persisted
        """
        session_id = log_file_path.stem.split("_")[0]
        
        # Load all events
        events = []
        with open(log_file_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    events.append(json.loads(line.strip()))
                except json.JSONDecodeError:
                    continue
        
        if not events:
            return {"error": "No events found"}
        
        # Determine workflow type
        workflow_type = self._detect_workflow_type(events)
        
        # Create database session
        db_session = self.Session()
        
        try:
            # Process based on workflow type
            if workflow_type == "transformation":
                workflow_metric = self._create_transformation_metric(session_id, events)
                db_session.add(workflow_metric)
            
            # Process AI performance metrics
            ai_metrics = self._create_ai_metrics(session_id, events)
            for metric in ai_metrics:
                db_session.add(metric)
            
            # Process errors
            error_logs = self._create_error_logs(session_id, events)
            for error_log in error_logs:
                db_session.add(error_log)
            
            db_session.commit()
            
            return {
                "session_id": session_id,
                "workflow_type": workflow_type,
                "events_processed": len(events),
                "metrics_created": {
                    "workflow": 1 if workflow_type else 0,
                    "ai_performance": len(ai_metrics),
                    "errors": len(error_logs)
                }
            }
            
        except Exception as e:
            db_session.rollback()
            logger.error(f"Failed to persist metrics: {str(e)}")
            return {"error": str(e)}
        finally:
            db_session.close()
    
    def _detect_workflow_type(self, events: List[Dict]) -> Optional[str]:
        """Detect workflow type from events."""
        for e in events:
            if e.get("event_type") == "step":
                step_name = e.get("data", {}).get("step_name", "")
                if "design_studio_transformation" in step_name:
                    return "transformation"
                elif "diy_guide" in step_name or "Intake" in step_name:
                    return "adk_guide"
        return None
    
    def _create_transformation_metric(
        self, 
        session_id: str, 
        events: List[Dict]
    ) -> WorkflowMetric:
        """Create WorkflowMetric from transformation events."""
        
        metric = WorkflowMetric(
            id=f"wf_{uuid.uuid4().hex[:12]}",
            session_id=session_id,
            workflow_type="transformation"
        )
        
        # Extract metadata from events
        for e in events:
            event_type = e.get("event_type")
            data = e.get("data", {})
            
            if event_type == "step":
                step_name = data.get("step_name", "")
                details = data.get("details", {})
                
                if "design_studio_transformation_start" in step_name:
                    metric.style = details.get("style")
                    metric.user_prompt = details.get("user_prompt")
                    metric.project_type = details.get("project_type")
                    metric.started_at = datetime.fromisoformat(
                        details.get("timestamp", datetime.utcnow().isoformat())
                    )
                
                elif "image_uploaded" in step_name:
                    metric.input_image_size_bytes = details.get("size_bytes")
                
                elif "transformation_complete" in step_name:
                    metric.completed = True
                    metric.total_duration_seconds = details.get("total_duration_seconds")
                    metric.output_image_size_bytes = details.get("output_image_size_bytes")
                    metric.completed_at = datetime.utcnow()
                
                elif "image_generation_complete" in step_name:
                    metric.image_generation_duration_seconds = details.get("duration_seconds")
                    metric.image_gen_calls_count = (metric.image_gen_calls_count or 0) + 1
            
            elif event_type == "llm_prompt":
                metric.llm_calls_count = (metric.llm_calls_count or 0) + 1
            
            elif event_type == "llm_response":
                tokens = data.get("tokens_used")
                if tokens:
                    metric.total_tokens_used = (metric.total_tokens_used or 0) + tokens
            
            elif event_type == "error":
                metric.error_occurred = True
                metric.error_type = data.get("error_type")
                metric.error_message = data.get("error_message")
        
        return metric
    
    def _create_ai_metrics(
        self, 
        session_id: str, 
        events: List[Dict]
    ) -> List[AIPerformanceMetric]:
        """Create AIPerformanceMetric records from events."""
        
        metrics = []
        
        # Track LLM calls
        llm_prompts = {}
        
        for e in events:
            event_type = e.get("event_type")
            data = e.get("data", {})
            timestamp = e.get("timestamp")
            
            if event_type == "llm_prompt":
                prompt_id = f"{session_id}_{len(llm_prompts)}"
                llm_prompts[data.get("prompt_name")] = {
                    "id": prompt_id,
                    "timestamp": timestamp,
                    "data": data
                }
            
            elif event_type == "llm_response":
                prompt_name = data.get("prompt_name")
                if prompt_name in llm_prompts:
                    prompt_info = llm_prompts[prompt_name]
                    
                    request_time = datetime.fromisoformat(prompt_info["timestamp"])
                    response_time = datetime.fromisoformat(timestamp)
                    duration = (response_time - request_time).total_seconds()
                    
                    metric = AIPerformanceMetric(
                        id=f"ai_{uuid.uuid4().hex[:12]}",
                        session_id=session_id,
                        model_name=data.get("model"),
                        model_type="llm",
                        prompt_type=prompt_name,
                        request_timestamp=request_time,
                        prompt_length=prompt_info["data"].get("prompt_length"),
                        temperature=prompt_info["data"].get("temperature"),
                        max_tokens=prompt_info["data"].get("max_tokens"),
                        response_timestamp=response_time,
                        response_length=data.get("response_length"),
                        tokens_used=data.get("tokens_used"),
                        response_time_seconds=duration,
                        success=True
                    )
                    
                    metrics.append(metric)
            
            elif event_type == "image_generation":
                metric = AIPerformanceMetric(
                    id=f"ai_{uuid.uuid4().hex[:12]}",
                    session_id=session_id,
                    model_name=data.get("model"),
                    model_type="image_generation",
                    prompt_type=data.get("image_type"),
                    request_timestamp=datetime.fromisoformat(timestamp),
                    prompt_length=data.get("prompt_length"),
                    success=True
                )
                metrics.append(metric)
        
        return metrics
    
    def _create_error_logs(
        self, 
        session_id: str, 
        events: List[Dict]
    ) -> List[ErrorLog]:
        """Create ErrorLog records from error events."""
        
        error_logs = []
        
        for e in events:
            if e.get("event_type") == "error":
                data = e.get("data", {})
                
                error_log = ErrorLog(
                    id=f"err_{uuid.uuid4().hex[:12]}",
                    session_id=session_id,
                    error_type=data.get("error_type", "unknown"),
                    error_message=data.get("error_message"),
                    error_traceback=data.get("traceback"),
                    workflow_step=data.get("context", {}).get("step"),
                    user_input=data.get("context"),
                    occurred_at=datetime.fromisoformat(e.get("timestamp"))
                )
                
                error_logs.append(error_log)
        
        return error_logs
    
    def get_transformation_stats(
        self, 
        start_date: datetime = None,
        end_date: datetime = None
    ) -> Dict[str, Any]:
        """Get aggregated transformation statistics."""
        
        db_session = self.Session()
        
        try:
            query = db_session.query(WorkflowMetric).filter(
                WorkflowMetric.workflow_type == "transformation"
            )
            
            if start_date:
                query = query.filter(WorkflowMetric.started_at >= start_date)
            if end_date:
                query = query.filter(WorkflowMetric.started_at <= end_date)
            
            metrics = query.all()
            
            total = len(metrics)
            completed = sum(1 for m in metrics if m.completed)
            failed = sum(1 for m in metrics if m.error_occurred)
            
            # Style counts
            style_counts = {}
            for m in metrics:
                if m.style:
                    style_counts[m.style] = style_counts.get(m.style, 0) + 1
            
            # Average duration
            durations = [m.total_duration_seconds for m in metrics if m.total_duration_seconds]
            avg_duration = sum(durations) / len(durations) if durations else 0
            
            return {
                "total_transformations": total,
                "completed": completed,
                "failed": failed,
                "completion_rate": (completed / total * 100) if total > 0 else 0,
                "style_counts": style_counts,
                "average_duration_seconds": avg_duration,
                "total_tokens_used": sum(m.total_tokens_used or 0 for m in metrics)
            }
            
        finally:
            db_session.close()


# Singleton instance
_metrics_service = None

def get_metrics_service() -> ExecutionMetricsService:
    """Get singleton metrics service instance."""
    global _metrics_service
    if _metrics_service is None:
        _metrics_service = ExecutionMetricsService()
    return _metrics_service
