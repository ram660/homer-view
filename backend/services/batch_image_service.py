"""
Batch Image Generation Service for Cost Optimization

Uses Gemini Batch API for async image generation at 50% cost reduction.
Implements hybrid sync/async strategy for optimal user experience + savings.
"""

from typing import List, Dict, Optional
import logging
import asyncio
import json
from datetime import datetime, timedelta
from google import genai
from config import settings

logger = logging.getLogger(__name__)


class BatchImageService:
    """
    Manages batch image generation using Gemini Batch API.
    
    Cost Savings:
    - Batch API: 50% cheaper than sync API
    - Trade-off: Results available in 5-60 minutes
    
    Strategy:
    - Critical steps (1-3): Sync generation for immediate display  
    - Remaining steps: Batch API for cost savings
    """
    
    def __init__(self):
        """Initialize Batch API service."""
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.batch_jobs = {}  # Track active batch jobs
        logger.info("BatchImageService initialized")
    
    async def submit_batch_generation(
        self,
        requests: List[Dict],
        job_id: Optional[str] = None
    ) -> str:
        """
        Submit batch image generation job.
        
        Args:
            requests: List of generation requests, each with:
                - prompt: Text prompt
                - images: Optional list of PIL images for context
                - metadata: Dict with step_number, title, etc.
            job_id: Optional custom job ID
            
        Returns:
            Batch job ID for tracking
        """
        if not job_id:
            job_id = f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"📦 Submitting batch job {job_id} with {len(requests)} requests")
        
        # Format requests for Batch API
        batch_requests = []
        for idx, req in enumerate(requests):
            # Build contents array
            contents = [req["prompt"]]
            if req.get("images"):
                contents.extend(req["images"])
            
            batch_requests.append({
                "request_id": f"{job_id}_req_{idx}",
                "model": "gemini-3.0-pro-image",
                "contents": contents,
                "metadata": req.get("metadata", {})
            })
        
        try:
            # Submit to Gemini Batch API
            # NOTE: This is the conceptual implementation
            # Actual Batch API may have different method names
            batch_job = await self.client.batches.create(
                requests=batch_requests
            )
            
            batch_job_id = batch_job.name
            self.batch_jobs[batch_job_id] = {
                "job_id": job_id,
                "submitted_at": datetime.now(),
                "request_count": len(requests),
                "status": "submitted",
                "results": None
            }
            
            logger.info(f"✅ Batch job submitted: {batch_job_id}")
            logger.info(f"   Expected completion: 5-60 minutes")
            
            return batch_job_id
            
        except Exception as e:
            logger.error(f"❌ Batch submission failed: {e}")
            raise
    
    async def check_batch_status(self, batch_job_id: str) -> Dict:
        """
        Check status of batch job.
        
        Args:
            batch_job_id: Batch job identifier
            
        Returns:
            Status dict with state, progress, results
        """
        try:
            # Query batch job status
            batch_job = await self.client.batches.get(batch_job_id)
            
            status = {
                "job_id": batch_job_id,
                "state": batch_job.state,  # e.g., "PROCESSING", "COMPLETED", "FAILED"
                "progress": batch_job.progress_percent if hasattr(batch_job, 'progress_percent') else None,
                "created_at": batch_job.create_time,
                "results_ready": batch_job.state == "COMPLETED"
            }
            
            # Update local tracking
            if batch_job_id in self.batch_jobs:
                self.batch_jobs[batch_job_id]["status"] = batch_job.state
            
            return status
            
        except Exception as e:
            logger.error(f"❌ Status check failed for {batch_job_id}: {e}")
            return {
                "job_id": batch_job_id,
                "state": "UNKNOWN",
                "error": str(e)
            }
    
    async def retrieve_batch_results(self, batch_job_id: str) -> List[Dict]:
        """
        Retrieve completed batch results.
        
        Args:
            batch_job_id: Batch job identifier
            
        Returns:
            List of results, each with:
                - request_id: Original request ID
                - image_data: Generated image bytes
                - metadata: Original metadata
                - success: Boolean
        """
        try:
            logger.info(f"📥 Retrieving results for {batch_job_id}")
            
            # Get batch job
            batch_job = await self.client.batches.get(batch_job_id)
            
            if batch_job.state != "COMPLETED":
                logger.warning(f"⚠️ Batch job not completed yet: {batch_job.state}")
                return []
            
            # Retrieve results
            results = []
            for response in batch_job.responses:
                try:
                    # Extract image from response
                    if hasattr(response, 'candidates') and response.candidates:
                        candidate = response.candidates[0]
                        if hasattr(candidate.content, 'parts'):
                            for part in candidate.content.parts:
                                if hasattr(part, 'inline_data'):
                                    results.append({
                                        "request_id": response.request_id,
                                        "image_data": part.inline_data.data,
                                        "metadata": response.get_metadata(),
                                        "success": True
                                    })
                                    break
                except Exception as e:
                    logger.error(f"Failed to extract result for {response.request_id}: {e}")
                    results.append({
                        "request_id": response.request_id,
                        "success": False,
                        "error": str(e)
                    })
            
            logger.info(f"✅ Retrieved {len(results)} results")
            
            # Update local tracking
            if batch_job_id in self.batch_jobs:
                self.batch_jobs[batch_job_id]["results"] = results
                self.batch_jobs[batch_job_id]["completed_at"] = datetime.now()
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Result retrieval failed: {e}")
            return []
    
    async def wait_for_completion(
        self,
        batch_job_id: str,
        timeout_minutes: int = 60,
        poll_interval_seconds: int = 30
    ) -> List[Dict]:
        """
        Wait for batch job completion and return results.
        
        Args:
            batch_job_id: Batch job identifier
            timeout_minutes: Max wait time
            poll_interval_seconds: Check interval
            
        Returns:
            List of results
        """
        logger.info(f"⏳ Waiting for batch job {batch_job_id} (timeout: {timeout_minutes}min)")
        
        start_time = datetime.now()
        timeout = timedelta(minutes=timeout_minutes)
        
        while datetime.now() - start_time < timeout:
            status = await self.check_batch_status(batch_job_id)
            
            if status["state"] == "COMPLETED":
                logger.info(f"✅ Batch job completed!")
                return await self.retrieve_batch_results(batch_job_id)
            elif status["state"] == "FAILED":
                logger.error(f"❌ Batch job failed")
                return []
            else:
                logger.info(f"⏳ Status: {status['state']} ({status.get('progress', '?')}%)")
                await asyncio.sleep(poll_interval_seconds)
        
        logger.warning(f"⚠️ Timeout waiting for batch job")
        return []
    
    def calculate_cost_savings(
        self,
        sync_count: int,
        batch_count: int,
        cost_per_sync: float = 0.002,  # $0.002 per sync image
        cost_per_batch: float = 0.001  # $0.001 per batch image (50% off)
    ) -> Dict:
        """
        Calculate cost savings from batch API usage.
        
        Args:
            sync_count: Number of sync generations
            batch_count: Number of batch generations
            cost_per_sync: Cost per sync image
            cost_per_batch: Cost per batch image
            
        Returns:
            Cost analysis dict
        """
        sync_cost = sync_count * cost_per_sync
        batch_cost = batch_count * cost_per_batch
        total_cost = sync_cost + batch_cost
        
        # What it would have cost if all sync
        all_sync_cost = (sync_count + batch_count) * cost_per_sync
        savings = all_sync_cost - total_cost
        savings_percent = (savings / all_sync_cost * 100) if all_sync_cost > 0 else 0
        
        return {
            "sync_images": sync_count,
            "batch_images": batch_count,
            "total_images": sync_count + batch_count,
            "sync_cost": round(sync_cost, 4),
            "batch_cost": round(batch_cost, 4),
            "total_cost": round(total_cost, 4),
            "all_sync_cost": round(all_sync_cost, 4),
            "savings": round(savings, 4),
            "savings_percent": round(savings_percent, 1)
        }


# Singleton instance
batch_image_service = BatchImageService()


# Example usage
if __name__ == "__main__":
    async def test_batch():
        """Test batch service."""
        service = BatchImageService()
        
        # Example request
        test_requests = [
            {
                "prompt": "Generate a DIY step image...",
                "images": [],
                "metadata": {"step_number": 4, "title": "Install flooring"}
            }
        ]
        
        # Submit job
        job_id = await service.submit_batch_generation(test_requests)
        print(f"Job submitted: {job_id}")
        
        # Check cost savings
        savings = service.calculate_cost_savings(sync_count=3, batch_count=6)
        print(f"Cost analysis: {savings}")
    
    asyncio.run(test_batch())
