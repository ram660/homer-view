"""
Backend API Test Suite
Tests all major API endpoints
"""

import pytest
import requests
import json
from typing import Generator

BASE_URL = "http://localhost:8000/api/v1"
TEST_USER_ID = "test_user_e2e"


class TestProjectAPI:
    """Test project management endpoints"""
    
    def test_create_project(self):
        """Test creating a new project"""
        response = requests.post(
            f"{BASE_URL}/projects",
            json={
                "user_id": TEST_USER_ID,
                "project_type": "kitchen",
                "user_prompt": "Modern kitchen renovation",
                "budget_cap_cad": 25000.0,
                "timeline_days": 60
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "project_id" in data
        assert data["project_type"] == "kitchen"
        assert data["current_phase"] == "INTAKE"
        return data["project_id"]
    
    def test_list_projects(self):
        """Test listing user's projects"""
        response = requests.get(f"{BASE_URL}/projects/user/{TEST_USER_ID}")
        assert response.status_code == 200
        data = response.json()
        assert "projects" in data
        assert isinstance(data["projects"], list)
    
    def test_get_budget(self):
        """Test getting project budget"""
        # First create a project
        project_id = self.test_create_project()
        
        response = requests.get(f"{BASE_URL}/projects/{project_id}/budget")
        assert response.status_code == 200
        data = response.json()
        assert "budget_cap_cad" in data
        assert "remaining_budget_cad" in data
        assert data["budget_cap_cad"] == 25000.0


class TestContractorAPI:
    """Test contractor search endpoints"""
    
    def test_search_contractors(self):
        """Test contractor search"""
        response = requests.get(
            f"{BASE_URL}/contractors/search",
            params={"location": "Vancouver, BC", "specialty": "plumbing"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "contractors" in data
        assert isinstance(data["contractors"], list)
        
        if len(data["contractors"]) > 0:
            contractor = data["contractors"][0]
            assert "contractor_id" in contractor
            assert "name" in contractor
            assert "rating" in contractor
    
    def test_validate_quote(self):
        """Test quote validation"""
        response = requests.post(
            f"{BASE_URL}/contractors/validate-quote",
            data={
                "quote_amount": "15000",
                "project_type": "kitchen",
                "scope": "Full kitchen renovation"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "assessment" in data
        assert "market_range" in data


class TestCommunityAPI:
    """Test community feed endpoints"""
    
    def test_get_feed(self):
        """Test getting community feed"""
        response = requests.get(f"{BASE_URL}/community/feed?filter_by=latest&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "posts" in data
        assert isinstance(data["posts"], list)


class TestDesignAPI:
    """Test design discovery endpoints"""
    
    def test_search_designs(self):
        """Test design search"""
        response = requests.get(
            f"{BASE_URL}/designs/search",
            params={"style": "modern", "room_type": "kitchen", "limit": 10}
        )
        assert response.status_code == 200
        data = response.json()
        assert "designs" in data
        assert isinstance(data["designs"], list)
    
    def test_get_categories(self):
        """Test getting design categories"""
        response = requests.get(f"{BASE_URL}/designs/categories")
        assert response.status_code == 200
        data = response.json()
        assert "categories" in data
        assert isinstance(data["categories"], list)


class TestChatAPI:
    """Test chat and analysis endpoints"""
    
    def test_urgency_assessment(self):
        """Test urgency assessment endpoint"""
        # Note: This requires multipart form data
        response = requests.post(
            f"{BASE_URL}/analysis/urgency",
            data={
                "user_message": "Water is leaking from my ceiling. Is this an emergency?",
                "context": "Residential home"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "urgency_level" in data
        assert data["urgency_level"] in ["IMMEDIATE", "24_HOURS", "THIS_WEEK", "PLANNING"]
    
    def test_chat_sse_stream(self):
        """Test SSE streaming chat endpoint"""
        # Create form data
        files = {
            "user_id": (None, TEST_USER_ID),
            "message": (None, "What's the best way to fix a leaky faucet?")
        }
        
        response = requests.post(
            f"{BASE_URL}/chat/message",
            files=files,
            stream=True
        )
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/event-stream; charset=utf-8"
        
        # Read first few events
        events = []
        for line in response.iter_lines(decode_unicode=True):
            if line.startswith("data: "):
                event_data = json.loads(line[6:])
                events.append(event_data)
                if len(events) >= 3:  # Just check first 3 events
                    break
        
        assert len(events) > 0
        assert events[0]["type"] in ["message_received", "intent_detected", "processing"]


def run_all_tests():
    """Run all API tests"""
    print("🧪 Starting API Tests...\n")
    
    # Run pytest
    pytest.main([
        __file__,
        "-v",
        "--tb=short",
        "-s"
    ])


if __name__ == "__main__":
    run_all_tests()
