# Unified Intelligence System - API Examples

Real-world usage examples for the Unified Project Plan API.

---

## 📚 Table of Contents

1. [Basic Usage](#basic-usage)
2. [Complete Kitchen Renovation](#complete-kitchen-renovation)
3. [High-Risk Room with Hazards](#high-risk-room-with-hazards)
4. [Budget-Constrained Project](#budget-constrained-project)
5. [Advanced User with Tools](#advanced-user-with-tools)
6. [Python Client](#python-client)
7. [cURL Examples](#curl-examples)
8. [Frontend Integration](#frontend-integration)
9. [Error Handling](#error-handling)

---

## Basic Usage

### Minimal Request

```bash
POST http://localhost:8000/api/v1/unified/smart-project-plan
Content-Type: application/json

{
  "room_analysis": {
    "room_type": "kitchen",
    "dimensions": {"floor_area_m2": 15.0}
  },
  "spatial_data": {
    "dimensions": {
      "width_m": 4.0,
      "length_m": 3.75,
      "ceiling_height_m": 2.7
    }
  },
  "user_goals": "Basic kitchen update",
  "youtube_video_urls": [],
  "user_preferences": {
    "skill_level": "BEGINNER",
    "budget_cad": 5000
  }
}
```

### Response Summary

```json
{
  "plan_id": "plan_1734278400",
  "generated_at": "2025-12-15T10:30:00Z",
  "selected_tutorial": {
    "title": "Budget-Friendly Kitchen Makeover",
    "compatibility_score": 78.5,
    "difficulty": "BEGINNER"
  },
  "material_plan": {
    "total_savings": 450.0,
    "sustainability_score": 65
  },
  "optimized_timeline": {
    "estimated_hours": 12.0,
    "total_steps": 8
  },
  "risk_assessment": {
    "risk_level": "SAFE",
    "suitable_for_user": true
  },
  "cost_prediction": {
    "total_cost_cad": 4200.0,
    "confidence": "MEDIUM"
  },
  "confidence": "MEDIUM"
}
```

---

## Complete Kitchen Renovation

### Request with YouTube Videos

```json
{
  "room_analysis": {
    "room_type": "kitchen",
    "dimensions": {
      "floor_area_m2": 18.5,
      "perimeter_m": 17.5
    },
    "materials": [
      {
        "surface": "cabinets",
        "material": "laminate",
        "color": "oak brown",
        "condition": "fair",
        "finish": "glossy"
      },
      {
        "surface": "countertops",
        "material": "laminate",
        "color": "beige speckled",
        "condition": "poor",
        "finish": "matte"
      },
      {
        "surface": "flooring",
        "material": "vinyl",
        "color": "light gray",
        "condition": "good",
        "finish": "matte"
      },
      {
        "surface": "walls",
        "material": "drywall",
        "color": "off-white",
        "condition": "excellent",
        "finish": "matte"
      }
    ],
    "objects": [
      {
        "name": "cabinets (upper)",
        "location": "wall",
        "condition": "fair",
        "material": "laminate"
      },
      {
        "name": "cabinets (lower)",
        "location": "base",
        "condition": "fair",
        "material": "laminate"
      },
      {
        "name": "countertops",
        "location": "base",
        "condition": "poor",
        "material": "laminate"
      }
    ],
    "hazards": [
      {
        "type": "electrical",
        "location": "outlet near sink",
        "severity": "MODERATE",
        "recommendation": "Install GFCI outlet"
      }
    ],
    "condition": {
      "overall": "FAIR",
      "notes": "Cabinets functional but dated, countertops need replacement"
    }
  },
  "spatial_data": {
    "dimensions": {
      "width_m": 4.5,
      "length_m": 4.1,
      "ceiling_height_m": 2.7,
      "floor_area_m2": 18.5,
      "perimeter_m": 17.5
    },
    "zones": [
      {
        "name": "cooking",
        "location": "left wall",
        "area_m2": 6.0
      },
      {
        "name": "prep",
        "location": "center island",
        "area_m2": 4.5
      },
      {
        "name": "storage",
        "location": "right wall",
        "area_m2": 8.0
      }
    ],
    "doorways": [
      {
        "location": "main entrance",
        "width_m": 0.9
      }
    ],
    "windows": [
      {
        "location": "above sink",
        "width_m": 1.2,
        "height_m": 1.0
      }
    ]
  },
  "user_goals": "Modern white kitchen with quartz countertops and updated cabinets",
  "youtube_video_urls": [
    "https://www.youtube.com/watch?v=example1",
    "https://www.youtube.com/watch?v=example2"
  ],
  "user_preferences": {
    "skill_level": "INTERMEDIATE",
    "budget_cad": 12000,
    "owned_tools": [
      "drill",
      "circular saw",
      "level",
      "tape measure",
      "screwdriver set"
    ],
    "available_help": "Partner can assist on weekends",
    "timeline_constraint_weeks": 4
  }
}
```

### Expected Response

```json
{
  "plan_id": "plan_1734278400",
  "generated_at": "2025-12-15T10:30:00Z",
  
  "selected_tutorial": {
    "video_id": "example1",
    "title": "Complete Kitchen Renovation: Cabinets to Countertops",
    "url": "https://www.youtube.com/watch?v=example1",
    "channel": "DIY Home Renovations",
    "duration": "28:45",
    "difficulty": "INTERMEDIATE",
    "compatibility_score": 87.5,
    "compatibility_explanation": "Excellent match: room size similar (18m² vs 17m² in video), skill level aligns (INTERMEDIATE), 4 of 5 required tools owned"
  },
  
  "material_plan": {
    "reuse_items": [
      {
        "name": "vinyl flooring",
        "reason": "Good condition, matches modern aesthetic",
        "estimated_value_cad": 800.0
      },
      {
        "name": "drywall walls",
        "reason": "Excellent condition, only needs paint",
        "estimated_value_cad": 600.0
      }
    ],
    "remove_items": [
      {
        "name": "laminate countertops",
        "reason": "Poor condition, outdated material",
        "disposal_cost_cad": 50.0,
        "disposal_method": "Municipal waste or habitat restore donation"
      }
    ],
    "buy_items": [
      {
        "name": "quartz countertops",
        "quantity": 4.5,
        "unit": "linear meters",
        "estimated_cost_cad": 2700.0,
        "priority": "HIGH",
        "alternatives": [
          "Granite ($2200)",
          "Solid surface ($1800)"
        ]
      },
      {
        "name": "white shaker cabinets",
        "quantity": 12,
        "unit": "units",
        "estimated_cost_cad": 4800.0,
        "priority": "HIGH"
      },
      {
        "name": "cabinet hardware",
        "quantity": 24,
        "unit": "pieces",
        "estimated_cost_cad": 120.0,
        "priority": "MEDIUM"
      },
      {
        "name": "GFCI outlet",
        "quantity": 1,
        "unit": "unit",
        "estimated_cost_cad": 25.0,
        "priority": "CRITICAL"
      }
    ],
    "total_cost_buy_cad": 7645.0,
    "total_savings": 1400.0,
    "sustainability_score": 72,
    "sustainability_notes": "Reusing 2 major materials (flooring, walls) saves $1400 and reduces waste by 35%"
  },
  
  "optimized_timeline": {
    "steps": [
      {
        "sequence": 1,
        "original_sequence": 3,
        "description": "Install GFCI outlet near sink",
        "estimated_hours": 1.0,
        "priority": "CRITICAL",
        "zone": "ELECTRICAL",
        "dependencies": [],
        "warnings": ["Turn off electrical panel before starting"],
        "safety_equipment": ["insulated gloves", "voltage tester"]
      },
      {
        "sequence": 2,
        "original_sequence": 1,
        "description": "Remove old laminate countertops",
        "estimated_hours": 2.0,
        "priority": "FOUNDATION",
        "zone": "COUNTERTOPS",
        "dependencies": [1]
      },
      {
        "sequence": 3,
        "original_sequence": 2,
        "description": "Paint walls with fresh white paint",
        "estimated_hours": 6.0,
        "priority": "PRIMARY",
        "zone": "WALLS",
        "dependencies": []
      },
      {
        "sequence": 4,
        "original_sequence": 4,
        "description": "Install white shaker cabinets (upper)",
        "estimated_hours": 4.0,
        "priority": "PRIMARY",
        "zone": "CABINETS",
        "dependencies": [3]
      },
      {
        "sequence": 5,
        "original_sequence": 5,
        "description": "Install white shaker cabinets (lower)",
        "estimated_hours": 4.0,
        "priority": "PRIMARY",
        "zone": "CABINETS",
        "dependencies": [4]
      },
      {
        "sequence": 6,
        "original_sequence": 6,
        "description": "Install quartz countertops",
        "estimated_hours": 3.0,
        "priority": "PRIMARY",
        "zone": "COUNTERTOPS",
        "dependencies": [5]
      },
      {
        "sequence": 7,
        "original_sequence": 7,
        "description": "Install cabinet hardware",
        "estimated_hours": 2.0,
        "priority": "FINISHING",
        "zone": "CABINETS",
        "dependencies": [6]
      },
      {
        "sequence": 8,
        "original_sequence": 8,
        "description": "Final cleanup and inspection",
        "estimated_hours": 1.0,
        "priority": "CLEANUP",
        "zone": "GENERAL",
        "dependencies": [7]
      }
    ],
    "estimated_hours": 23.0,
    "critical_path": [1, 2, 4, 5, 6, 7],
    "optimization_notes": "Moved electrical work to first (safety critical). Wall painting can happen in parallel with cabinet prep."
  },
  
  "risk_assessment": {
    "risk_level": "MODERATE",
    "suitable_for_user": true,
    "requires_professional": true,
    "professional_tasks": [
      "Electrical outlet installation (GFCI)",
      "Quartz countertop templating and installation"
    ],
    "detected_hazards": [
      {
        "type": "electrical",
        "severity": "MODERATE",
        "mitigation": "Hire licensed electrician for GFCI installation"
      }
    ],
    "safety_requirements": [
      "Insulated gloves for electrical work",
      "Voltage tester",
      "Safety glasses",
      "Work gloves",
      "Dust masks"
    ],
    "skill_gaps": [
      "Electrical work (requires licensed electrician)",
      "Countertop installation (consider professional templating)"
    ],
    "safer_alternatives": [
      "Hire professional for all electrical work ($150-$300)",
      "Use pre-cut countertops instead of custom quartz"
    ]
  },
  
  "cost_prediction": {
    "breakdown": {
      "materials": 7645.0,
      "labor_diy": 0.0,
      "labor_professional": 800.0,
      "hazard_mitigation": 250.0,
      "permits": 150.0,
      "tools_needed": 200.0,
      "contingency": 900.0
    },
    "total_cost_cad": 9945.0,
    "confidence": "HIGH",
    "confidence_factors": {
      "room_size_multiplier": 1.23,
      "condition_adjustment": 1.1,
      "regional_pricing": "Toronto, ON (baseline)"
    },
    "savings": {
      "reuse_savings": 1400.0,
      "diy_labor_savings": 2400.0,
      "total_savings": 3800.0,
      "vs_professional_total": 13745.0
    },
    "budget_status": "UNDER_BUDGET",
    "budget_difference": 2055.0,
    "recommendations": [
      "You're $2055 under budget - consider upgrading cabinet hardware to soft-close hinges (+$180)",
      "With extra budget, add under-cabinet LED lighting (+$350)"
    ]
  },
  
  "project_summary": {
    "total_cost_cad": 9945.0,
    "estimated_duration_hours": 23.0,
    "difficulty": "INTERMEDIATE",
    "sustainability_score": 72,
    "key_highlights": [
      "Reusing vinyl flooring and walls saves $1400",
      "DIY approach saves $2400 in labor costs",
      "Professional help needed for electrical and countertops",
      "4-week timeline achievable with weekend work"
    ]
  },
  
  "warnings": [
    "Electrical work requires licensed electrician in most jurisdictions",
    "Quartz countertops need professional templating for accurate fit",
    "GFCI outlet installation is CRITICAL for safety near water"
  ],
  
  "recommendations": [
    "Hire electrician for GFCI installation ($150-$250)",
    "Schedule countertop professional for templating 2 weeks before install",
    "Paint walls before installing cabinets to avoid splatter damage",
    "Consider soft-close cabinet hinges for quality upgrade (+$180)"
  ],
  
  "processing_time_ms": 2150,
  "confidence": "HIGH"
}
```

---

## High-Risk Room with Hazards

### Request with Critical Hazards

```json
{
  "room_analysis": {
    "room_type": "kitchen",
    "dimensions": {
      "floor_area_m2": 14.0
    },
    "hazards": [
      {
        "type": "asbestos",
        "location": "ceiling tiles",
        "severity": "CRITICAL",
        "recommendation": "Professional abatement required before any work"
      },
      {
        "type": "lead_paint",
        "location": "wall paint (pre-1978)",
        "severity": "HIGH",
        "recommendation": "Lead-safe work practices required"
      },
      {
        "type": "electrical",
        "location": "outdated panel with fuses",
        "severity": "HIGH",
        "recommendation": "Electrical panel upgrade needed"
      }
    ],
    "condition": {
      "overall": "POOR"
    }
  },
  "spatial_data": {
    "dimensions": {
      "width_m": 3.5,
      "length_m": 4.0
    }
  },
  "user_goals": "Full kitchen renovation",
  "user_preferences": {
    "skill_level": "INTERMEDIATE",
    "budget_cad": 15000
  }
}
```

### Expected Response

```json
{
  "plan_id": "plan_1734278500",
  
  "risk_assessment": {
    "risk_level": "DANGEROUS",
    "suitable_for_user": false,
    "requires_professional": true,
    "professional_tasks": [
      "Asbestos abatement (CRITICAL - must be first)",
      "Lead paint remediation",
      "Electrical panel upgrade",
      "All renovation work should be supervised by professionals"
    ],
    "detected_hazards": [
      {
        "type": "asbestos",
        "severity": "CRITICAL",
        "mitigation": "Hire certified asbestos abatement contractor ($3000-$8000)"
      },
      {
        "type": "lead_paint",
        "severity": "HIGH",
        "mitigation": "Lead-safe work practices, HEPA vacuuming, containment"
      },
      {
        "type": "electrical",
        "severity": "HIGH",
        "mitigation": "Electrical panel upgrade by licensed electrician ($2000-$4000)"
      }
    ],
    "safety_requirements": [
      "DO NOT DISTURB asbestos materials",
      "Professional asbestos testing and abatement",
      "Lead paint containment and cleanup",
      "Electrical work by licensed professional only"
    ],
    "skill_gaps": [
      "Asbestos abatement requires specialized certification",
      "Lead paint remediation needs training",
      "Electrical panel work illegal for DIY in most jurisdictions"
    ]
  },
  
  "cost_prediction": {
    "breakdown": {
      "materials": 5000.0,
      "labor_professional": 8000.0,
      "hazard_mitigation": 12000.0,
      "permits": 500.0,
      "contingency": 2500.0
    },
    "total_cost_cad": 28000.0,
    "budget_status": "OVER_BUDGET",
    "budget_difference": -13000.0
  },
  
  "warnings": [
    "⚠️ CRITICAL: Asbestos detected - professional abatement REQUIRED before any work",
    "⚠️ HIGH RISK: Lead paint present - specialized removal needed",
    "⚠️ DANGEROUS: Outdated electrical system poses fire/shock hazard",
    "❌ PROJECT NOT SUITABLE FOR DIY - Professional help mandatory",
    "💰 Estimated cost ($28,000) exceeds budget by $13,000"
  ],
  
  "recommendations": [
    "1. FIRST: Hire certified asbestos inspector ($300-$500)",
    "2. If asbestos confirmed, hire abatement contractor ($3000-$8000)",
    "3. Get lead paint testing ($200-$400)",
    "4. Consult licensed electrician for panel upgrade ($2000-$4000)",
    "5. Consider phased approach: Address hazards this year, renovate next year",
    "6. Increase budget to $28,000 or scale back renovation scope"
  ],
  
  "confidence": "HIGH"
}
```

---

## Budget-Constrained Project

### Request with Tight Budget

```json
{
  "room_analysis": {
    "room_type": "kitchen",
    "dimensions": {
      "floor_area_m2": 12.0
    },
    "materials": [
      {
        "surface": "cabinets",
        "condition": "good"
      },
      {
        "surface": "countertops",
        "condition": "fair"
      }
    ]
  },
  "spatial_data": {
    "dimensions": {
      "width_m": 3.0,
      "length_m": 4.0
    }
  },
  "user_goals": "Cosmetic update on tight budget",
  "user_preferences": {
    "skill_level": "BEGINNER",
    "budget_cad": 2000
  }
}
```

### Expected Response

```json
{
  "plan_id": "plan_1734278600",
  
  "material_plan": {
    "reuse_items": [
      {
        "name": "cabinets",
        "reason": "Good condition - paint instead of replace",
        "estimated_value_cad": 3000.0
      },
      {
        "name": "countertops",
        "reason": "Fair condition - clean and reseal",
        "estimated_value_cad": 800.0
      }
    ],
    "buy_items": [
      {
        "name": "cabinet paint (white)",
        "estimated_cost_cad": 150.0
      },
      {
        "name": "new cabinet hardware",
        "estimated_cost_cad": 80.0
      },
      {
        "name": "peel-and-stick backsplash",
        "estimated_cost_cad": 120.0
      },
      {
        "name": "LED under-cabinet lighting",
        "estimated_cost_cad": 65.0
      }
    ],
    "total_cost_buy_cad": 415.0,
    "total_savings": 3800.0,
    "sustainability_score": 95
  },
  
  "cost_prediction": {
    "breakdown": {
      "materials": 415.0,
      "labor_diy": 0.0,
      "tools_needed": 120.0,
      "contingency": 85.0
    },
    "total_cost_cad": 620.0,
    "budget_status": "UNDER_BUDGET",
    "budget_difference": 1380.0,
    "savings": {
      "reuse_savings": 3800.0,
      "diy_labor_savings": 800.0,
      "total_savings": 4600.0
    }
  },
  
  "recommendations": [
    "You're $1380 under budget! Consider these upgrades:",
    "- Add stainless steel appliance film ($80) for modern look",
    "- Install new faucet ($200-$400)",
    "- Add floating shelves for open storage ($150)",
    "Reusing cabinets and countertops saves $3800 vs full replacement"
  ],
  
  "confidence": "HIGH"
}
```

---

## Advanced User with Tools

### Request from Experienced DIYer

```json
{
  "room_analysis": {
    "room_type": "kitchen",
    "dimensions": {
      "floor_area_m2": 20.0
    }
  },
  "spatial_data": {
    "dimensions": {
      "width_m": 5.0,
      "length_m": 4.0
    }
  },
  "user_goals": "Complete DIY kitchen remodel",
  "user_preferences": {
    "skill_level": "EXPERT",
    "budget_cad": 18000,
    "owned_tools": [
      "drill",
      "circular saw",
      "miter saw",
      "table saw",
      "jigsaw",
      "level",
      "tape measure",
      "stud finder",
      "brad nailer",
      "router",
      "orbital sander"
    ],
    "available_help": "Can rent additional tools as needed",
    "timeline_constraint_weeks": 8
  }
}
```

### Expected Response

```json
{
  "plan_id": "plan_1734278700",
  
  "selected_tutorial": {
    "difficulty": "EXPERT",
    "compatibility_score": 95.0,
    "compatibility_explanation": "Perfect match: EXPERT skill level, 11 of 12 required tools owned, large room allows complex projects"
  },
  
  "risk_assessment": {
    "risk_level": "MODERATE",
    "suitable_for_user": true,
    "requires_professional": false,
    "skill_gaps": [],
    "safer_alternatives": []
  },
  
  "cost_prediction": {
    "breakdown": {
      "materials": 12000.0,
      "labor_diy": 0.0,
      "labor_professional": 0.0,
      "tools_needed": 0.0,
      "contingency": 1200.0
    },
    "total_cost_cad": 13200.0,
    "savings": {
      "diy_labor_savings": 8000.0,
      "total_savings": 8000.0,
      "vs_professional_total": 21200.0
    }
  },
  
  "recommendations": [
    "Your EXPERT skill level and complete tool set enable full DIY approach",
    "Save $8000 by doing all labor yourself",
    "Consider renting wet saw for tile work ($50/day) instead of buying ($300)",
    "8-week timeline is achievable with weekend + evening work"
  ]
}
```

---

## Python Client

### Installation

```bash
pip install requests
```

### Example Client

```python
import requests
import json
from typing import Dict, Any, Optional

class UnifiedPlannerClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1/unified/smart-project-plan"
    
    def create_project_plan(
        self,
        room_analysis: Dict[str, Any],
        spatial_data: Dict[str, Any],
        user_goals: str,
        youtube_video_urls: Optional[list] = None,
        user_preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create unified project plan"""
        
        payload = {
            "room_analysis": room_analysis,
            "spatial_data": spatial_data,
            "user_goals": user_goals,
            "youtube_video_urls": youtube_video_urls or [],
            "user_preferences": user_preferences or {}
        }
        
        response = requests.post(
            self.api_url,
            json=payload,
            timeout=300  # 5 minute timeout
        )
        
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> bool:
        """Check API health"""
        try:
            response = requests.get(f"{self.base_url}/health")
            return response.status_code == 200
        except:
            return False


# Usage
if __name__ == "__main__":
    client = UnifiedPlannerClient()
    
    # Check health
    if not client.health_check():
        print("❌ API is not available")
        exit(1)
    
    print("✅ API is healthy")
    
    # Create plan
    plan = client.create_project_plan(
        room_analysis={
            "room_type": "kitchen",
            "dimensions": {"floor_area_m2": 15.0}
        },
        spatial_data={
            "dimensions": {
                "width_m": 4.0,
                "length_m": 3.75,
                "ceiling_height_m": 2.7
            }
        },
        user_goals="Modern white kitchen",
        user_preferences={
            "skill_level": "INTERMEDIATE",
            "budget_cad": 10000
        }
    )
    
    # Print results
    print(f"\n📋 Plan ID: {plan['plan_id']}")
    print(f"💰 Total Cost: ${plan['cost_prediction']['total_cost_cad']:,.0f}")
    print(f"⏱️  Duration: {plan['optimized_timeline']['estimated_hours']}h")
    print(f"🎯 Difficulty: {plan['selected_tutorial']['difficulty']}")
    print(f"⚠️  Risk Level: {plan['risk_assessment']['risk_level']}")
    print(f"✅ Confidence: {plan['confidence']}")
    
    # Print warnings
    if plan['warnings']:
        print("\n⚠️  Warnings:")
        for warning in plan['warnings']:
            print(f"  - {warning}")
    
    # Print recommendations
    if plan['recommendations']:
        print("\n💡 Recommendations:")
        for rec in plan['recommendations']:
            print(f"  - {rec}")
```

---

## cURL Examples

### Basic Request

```bash
curl -X POST http://localhost:8000/api/v1/unified/smart-project-plan \
  -H "Content-Type: application/json" \
  -d '{
    "room_analysis": {
      "room_type": "kitchen",
      "dimensions": {"floor_area_m2": 15.0}
    },
    "spatial_data": {
      "dimensions": {"width_m": 4.0, "length_m": 3.75}
    },
    "user_goals": "Modern kitchen update",
    "user_preferences": {
      "skill_level": "INTERMEDIATE",
      "budget_cad": 8000
    }
  }'
```

### Pretty-Print Response

```bash
curl -X POST http://localhost:8000/api/v1/unified/smart-project-plan \
  -H "Content-Type: application/json" \
  -d @request.json | jq .
```

### Save Response to File

```bash
curl -X POST http://localhost:8000/api/v1/unified/smart-project-plan \
  -H "Content-Type: application/json" \
  -d @request.json \
  -o response.json
```

---

## Frontend Integration

### React Hook

```typescript
import { useState } from 'react';

interface ProjectPlanRequest {
  room_analysis: any;
  spatial_data: any;
  user_goals: string;
  youtube_video_urls?: string[];
  user_preferences?: any;
}

export const useUnifiedPlanner = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [plan, setPlan] = useState<any>(null);
  
  const createPlan = async (request: ProjectPlanRequest) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(
        'http://localhost:8000/api/v1/unified/smart-project-plan',
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(request)
        }
      );
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const data = await response.json();
      setPlan(data);
      return data;
      
    } catch (err: any) {
      setError(err.message);
      throw err;
      
    } finally {
      setLoading(false);
    }
  };
  
  return { createPlan, loading, error, plan };
};
```

### Usage in Component

```typescript
import { useUnifiedPlanner } from './hooks/useUnifiedPlanner';

const MyComponent = () => {
  const { createPlan, loading, error, plan } = useUnifiedPlanner();
  
  const handleSubmit = async () => {
    const request = {
      room_analysis: { /* ... */ },
      spatial_data: { /* ... */ },
      user_goals: "Modern kitchen",
      user_preferences: {
        skill_level: "INTERMEDIATE",
        budget_cad: 10000
      }
    };
    
    await createPlan(request);
  };
  
  if (loading) return <div>Creating plan...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!plan) return <button onClick={handleSubmit}>Create Plan</button>;
  
  return (
    <div>
      <h2>Project Plan</h2>
      <p>Total Cost: ${plan.cost_prediction.total_cost_cad}</p>
      <p>Duration: {plan.optimized_timeline.estimated_hours}h</p>
    </div>
  );
};
```

---

## Error Handling

### Common Errors

**400 Bad Request**:
```json
{
  "detail": "Validation error",
  "errors": [
    {
      "loc": ["body", "room_analysis", "dimensions"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

**500 Internal Server Error**:
```json
{
  "detail": "GEMINI_API_KEY environment variable not set"
}
```

### Python Error Handling

```python
import requests

try:
    response = requests.post(api_url, json=payload, timeout=300)
    response.raise_for_status()
    plan = response.json()
    
except requests.exceptions.Timeout:
    print("❌ Request timed out (>5 minutes)")
    
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 400:
        errors = e.response.json().get('errors', [])
        print("❌ Validation errors:")
        for err in errors:
            print(f"  - {err['loc']}: {err['msg']}")
    elif e.response.status_code == 500:
        detail = e.response.json().get('detail', 'Unknown error')
        print(f"❌ Server error: {detail}")
    else:
        print(f"❌ HTTP {e.response.status_code}: {e.response.text}")
        
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to API - is it running?")
    
except Exception as e:
    print(f"❌ Unexpected error: {str(e)}")
```

---

**Last Updated**: December 15, 2025  
**API Version**: v1
