
import os
import httpx
import base64
import io
from PIL import Image
import numpy as np

class DetectionService:
    """
    Interface to the Dockerized AI models (SAM 3 and DA3)
    """
    
    def __init__(self):
        self.sam3_url = os.getenv("SAM3_URL", "http://localhost:8001")
        self.da3_url = os.getenv("DA3_URL", "http://localhost:8002")
        print(f"🔌 DetectionService initialized")
        print(f"   ├─ SAM 3: {self.sam3_url}")
        print(f"   └─ DA3: {self.da3_url}")

    async def check_health(self):
        """Check if services are up"""
        status = {"sam3": False, "da3": False}
        
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(f"{self.sam3_url}/health", timeout=2.0)
                if resp.status_code == 200:
                    status["sam3"] = True
        except:
            pass
            
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(f"{self.da3_url}/health", timeout=2.0)
                if resp.status_code == 200:
                    status["da3"] = True
        except:
            pass
            
        return status

    async def detect_and_measure(self, image: Image.Image, prompt: str = "damage"):
        """
        Run full detection pipeline:
        1. SAM 3 for segmentation
        2. DA3 for depth/measurement
        """
        # Convert image to bytes
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_bytes = img_byte_arr.getvalue()
        
        results = {
            "segmentation": None,
            "depth": None,
            "error": None
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            # 1. Call SAM 3
            try:
                files = {'file': ('image.png', img_bytes, 'image/png')}
                data = {'prompt': prompt}
                resp = await client.post(f"{self.sam3_url}/segment", files=files, data=data)
                if resp.status_code == 200:
                    results["segmentation"] = resp.json()
                else:
                    print(f"SAM 3 Error: {resp.text}")
            except Exception as e:
                print(f"SAM 3 Exception: {e}")
                
            # 2. Call DA3
            try:
                files = {'file': ('image.png', img_bytes, 'image/png')}
                resp = await client.post(f"{self.da3_url}/depth", files=files)
                if resp.status_code == 200:
                    results["depth"] = resp.json()
                else:
                    print(f"DA3 Error: {resp.text}")
            except Exception as e:
                print(f"DA3 Exception: {e}")
                
        return results

# Singleton instance
detection_service = DetectionService()
