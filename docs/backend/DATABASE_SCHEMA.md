# Database Schema Documentation

Complete reference for HomeView AI's database architecture, tables, relationships, and usage patterns.

---

## Overview

HomeView AI uses a **dual database architecture**:

- **SQLite** (Development): Fast, zero-config, file-based database
- **PostgreSQL** (Production): Scalable, ACID-compliant relational database
- **Firestore** (ADK Sessions): NoSQL document store for agent workflows

**ORM**: SQLAlchemy 2.0+ with Alembic migrations

---

## Database Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Application Layer                         │
│              (FastAPI + SQLAlchemy ORM)                     │
└────────────────┬────────────────────────────────────────────┘
                 │
       ┌─────────┴─────────┐
       │                   │
       ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   SQLite     │    │ PostgreSQL   │    │  Firestore   │
│ (Dev/Local)  │    │ (Production) │    │ (ADK State)  │
│              │    │              │    │              │
│ • users      │    │ • users      │    │ • sessions   │
│ • projects   │    │ • projects   │    │ • approvals  │
│ • images     │    │ • images     │    │ • workflows  │
│ • transform  │    │ • transform  │    └──────────────┘
│ • exec_logs  │    │ • exec_logs  │
│ • metrics    │    │ • metrics    │
└──────────────┘    └──────────────┘
```

---

## Core Tables

### 1. `users` - User Accounts

Stores user authentication and profile information.

**Schema**:

| Column              | Type      | Constraints               | Description                   |
| ------------------- | --------- | ------------------------- | ----------------------------- |
| `id`                | TEXT      | PRIMARY KEY               | Unique user identifier (UUID) |
| `email`             | TEXT      | UNIQUE, NOT NULL          | User email address            |
| `name`              | TEXT      |                           | User display name             |
| `created_at`        | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account creation date         |
| `updated_at`        | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last profile update           |
| `is_active`         | BOOLEAN   | DEFAULT TRUE              | Account status                |
| `subscription_tier` | TEXT      | DEFAULT 'free'            | free, pro, enterprise         |

**Indexes**:

```sql
CREATE UNIQUE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at DESC);
```

**Example Row**:

```json
{
  "id": "user_a1b2c3d4",
  "email": "jane@example.com",
  "name": "Jane Smith",
  "created_at": "2025-12-01T10:30:00Z",
  "updated_at": "2025-12-13T14:20:00Z",
  "is_active": true,
  "subscription_tier": "pro"
}
```

**Usage**:

```python
from models.user import User

# Create user
user = User(
    id="user_123",
    email="john@example.com",
    name="John Doe"
)
session.add(user)
session.commit()

# Query user
user = session.query(User).filter_by(email="john@example.com").first()
```

---

### 2. `projects` - Renovation Projects

Stores renovation project metadata (pre-ADK workflow).

**Schema**:

| Column         | Type          | Constraints               | Description                                 |
| -------------- | ------------- | ------------------------- | ------------------------------------------- |
| `id`           | TEXT          | PRIMARY KEY               | Project UUID                                |
| `user_id`      | TEXT          | FOREIGN KEY → users(id)   | Project owner                               |
| `title`        | TEXT          | NOT NULL                  | Project name                                |
| `description`  | TEXT          |                           | Project details                             |
| `project_type` | TEXT          |                           | kitchen, bathroom, living_room, etc.        |
| `status`       | TEXT          | DEFAULT 'planning'        | planning, in_progress, completed, cancelled |
| `budget_cad`   | DECIMAL(10,2) |                           | Budget in CAD                               |
| `start_date`   | DATE          |                           | Project start date                          |
| `end_date`     | DATE          |                           | Project completion date                     |
| `created_at`   | TIMESTAMP     | DEFAULT CURRENT_TIMESTAMP | Record creation                             |
| `updated_at`   | TIMESTAMP     | DEFAULT CURRENT_TIMESTAMP | Last update                                 |

**Indexes**:

```sql
CREATE INDEX idx_projects_user_id ON projects(user_id);
CREATE INDEX idx_projects_status ON projects(status);
CREATE INDEX idx_projects_created_at ON projects(created_at DESC);
```

**Relationships**:

- **user**: `projects.user_id → users.id` (Many-to-One)
- **images**: `images.project_id → projects.id` (One-to-Many)
- **transformations**: `transformations.project_id → projects.id` (One-to-Many)

**Example Row**:

```json
{
  "id": "proj_abc123",
  "user_id": "user_a1b2c3d4",
  "title": "Kitchen Renovation",
  "description": "Modern white cabinets with quartz countertops",
  "project_type": "kitchen",
  "status": "in_progress",
  "budget_cad": 15000.0,
  "start_date": "2025-12-15",
  "end_date": null,
  "created_at": "2025-12-01T10:30:00Z",
  "updated_at": "2025-12-13T14:20:00Z"
}
```

**Usage**:

```python
from models.project import Project

# Create project
project = Project(
    id="proj_123",
    user_id="user_123",
    title="Bathroom Remodel",
    project_type="bathroom",
    budget_cad=8000.00
)
session.add(project)
session.commit()

# Query user's projects
projects = session.query(Project).filter_by(
    user_id="user_123",
    status="in_progress"
).all()
```

---

### 3. `images` - Uploaded Photos

Stores metadata for uploaded room images.

**Schema**:

| Column            | Type      | Constraints                          | Description                      |
| ----------------- | --------- | ------------------------------------ | -------------------------------- |
| `id`              | TEXT      | PRIMARY KEY                          | Image UUID                       |
| `project_id`      | TEXT      | FOREIGN KEY → projects(id), NULLABLE | Associated project (if any)      |
| `user_id`         | TEXT      | FOREIGN KEY → users(id)              | Image uploader                   |
| `file_path`       | TEXT      | NOT NULL                             | GCS path or local path           |
| `storage_type`    | TEXT      | DEFAULT 'gcs'                        | gcs, local, base64               |
| `mime_type`       | TEXT      |                                      | image/jpeg, image/png            |
| `width`           | INTEGER   |                                      | Image width in pixels            |
| `height`          | INTEGER   |                                      | Image height in pixels           |
| `file_size_bytes` | INTEGER   |                                      | File size                        |
| `image_type`      | TEXT      |                                      | original, transformed, reference |
| `created_at`      | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP            | Upload timestamp                 |

**Indexes**:

```sql
CREATE INDEX idx_images_project_id ON images(project_id);
CREATE INDEX idx_images_user_id ON images(user_id);
CREATE INDEX idx_images_created_at ON images(created_at DESC);
CREATE INDEX idx_images_image_type ON images(image_type);
```

**Relationships**:

- **project**: `images.project_id → projects.id` (Many-to-One)
- **user**: `images.user_id → users.id` (Many-to-One)

**Example Row**:

```json
{
  "id": "img_xyz789",
  "project_id": "proj_abc123",
  "user_id": "user_a1b2c3d4",
  "file_path": "gs://homerview-images/2025/12/img_xyz789.jpg",
  "storage_type": "gcs",
  "mime_type": "image/jpeg",
  "width": 2048,
  "height": 1536,
  "file_size_bytes": 1234567,
  "image_type": "original",
  "created_at": "2025-12-13T10:15:00Z"
}
```

**Usage**:

```python
from models.image import Image

# Save image metadata
image = Image(
    id="img_123",
    user_id="user_123",
    file_path="gs://bucket/image.jpg",
    storage_type="gcs",
    mime_type="image/jpeg",
    width=2048,
    height=1536
)
session.add(image)
session.commit()

# Query project images
images = session.query(Image).filter_by(
    project_id="proj_123",
    image_type="original"
).all()
```

---

### 4. `transformations` - Design Studio Results

Stores transformation history and metadata from Design Studio.

**Schema**:

| Column                 | Type      | Constraints                          | Description                            |
| ---------------------- | --------- | ------------------------------------ | -------------------------------------- |
| `id`                   | TEXT      | PRIMARY KEY                          | Transformation UUID                    |
| `user_id`              | TEXT      | FOREIGN KEY → users(id)              | User who created                       |
| `project_id`           | TEXT      | FOREIGN KEY → projects(id), NULLABLE | Associated project                     |
| `original_image_id`    | TEXT      | FOREIGN KEY → images(id)             | Input image                            |
| `transformed_image_id` | TEXT      | FOREIGN KEY → images(id)             | Output image                           |
| `style`                | TEXT      |                                      | modern, rustic, coastal, etc.          |
| `user_prompt`          | TEXT      |                                      | Custom transformation instructions     |
| `metadata`             | JSONB     |                                      | Spatial analysis, cost estimate, etc.  |
| `status`               | TEXT      | DEFAULT 'completed'                  | pending, processing, completed, failed |
| `error_message`        | TEXT      | NULLABLE                             | Error details if failed                |
| `created_at`           | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP            | Transformation timestamp               |

**Indexes**:

```sql
CREATE INDEX idx_transformations_user_id ON transformations(user_id, created_at DESC);
CREATE INDEX idx_transformations_project_id ON transformations(project_id);
CREATE INDEX idx_transformations_original_image ON transformations(original_image_id);
CREATE INDEX idx_transformations_status ON transformations(status);
```

**Relationships**:

- **user**: `transformations.user_id → users.id` (Many-to-One)
- **project**: `transformations.project_id → projects.id` (Many-to-One)
- **original_image**: `transformations.original_image_id → images.id` (Many-to-One)
- **transformed_image**: `transformations.transformed_image_id → images.id` (Many-to-One)

**Metadata Structure** (JSONB):

```json
{
  "spatial_analysis": {
    "room_type": "kitchen",
    "dimensions": {
      "width_m": 4.2,
      "length_m": 3.5,
      "ceiling_height_m": 2.7,
      "floor_area_m2": 14.7
    },
    "confidence": 0.85
  },
  "cost_estimate": {
    "materials": [
      {
        "name": "Ceramic Tile",
        "quantity": 45.0,
        "unit": "sq ft",
        "cost_cad": 157.5
      }
    ],
    "total_material_cost": 2340.0,
    "labor_hours": 16,
    "total_labor_cost": 1200.0
  },
  "product_links": {
    "home_depot": "https://...",
    "lowes": "https://..."
  },
  "tutorial_links": [
    {
      "title": "How to Install Tile Flooring",
      "url": "https://youtube.com/..."
    }
  ]
}
```

**Example Row**:

```json
{
  "id": "trans_def456",
  "user_id": "user_a1b2c3d4",
  "project_id": "proj_abc123",
  "original_image_id": "img_xyz789",
  "transformed_image_id": "img_rst345",
  "style": "modern",
  "user_prompt": "Add indoor plants and change lighting",
  "metadata": {
    /* see structure above */
  },
  "status": "completed",
  "error_message": null,
  "created_at": "2025-12-13T10:30:00Z"
}
```

**Usage**:

```python
from models.transformation import Transformation

# Create transformation record
transformation = Transformation(
    id="trans_123",
    user_id="user_123",
    original_image_id="img_123",
    transformed_image_id="img_456",
    style="modern",
    metadata={
        "spatial_analysis": {...},
        "cost_estimate": {...}
    }
)
session.add(transformation)
session.commit()

# Query recent transformations
transformations = session.query(Transformation).filter_by(
    user_id="user_123"
).order_by(
    Transformation.created_at.desc()
).limit(10).all()
```

---

### 5. `execution_logs` - Agent Execution Audit Trail

Stores detailed logs of ADK agent execution for debugging and analytics.

**Schema**:

| Column              | Type      | Constraints               | Description                                |
| ------------------- | --------- | ------------------------- | ------------------------------------------ |
| `id`                | SERIAL    | PRIMARY KEY               | Auto-incrementing log ID                   |
| `session_id`        | TEXT      | NOT NULL                  | ADK workflow session ID                    |
| `agent_name`        | TEXT      | NOT NULL                  | IntakeVisionAgent, DesignStudioAgent, etc. |
| `action`            | TEXT      | NOT NULL                  | analyze, transform, validate, etc.         |
| `data`              | JSONB     |                           | Action data (prompts, results, errors)     |
| `execution_time_ms` | INTEGER   |                           | Duration in milliseconds                   |
| `status`            | TEXT      | DEFAULT 'success'         | success, error, timeout                    |
| `timestamp`         | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Execution timestamp                        |

**Indexes**:

```sql
CREATE INDEX idx_execution_logs_session ON execution_logs(session_id, timestamp);
CREATE INDEX idx_execution_logs_agent ON execution_logs(agent_name);
CREATE INDEX idx_execution_logs_timestamp ON execution_logs(timestamp DESC);
CREATE INDEX idx_execution_logs_status ON execution_logs(status);
```

**Data Structure** (JSONB):

```json
{
  "prompt": "You are a Certified Home Inspector...",
  "model": "gemini-2.5-flash-flash",
  "temperature": 0.2,
  "response": {
    "hazards": [...],
    "diy_suitable": true
  },
  "tokens_used": 1250,
  "api_cost_usd": 0.00125
}
```

**Example Row**:

```json
{
  "id": 12345,
  "session_id": "sess_abc123",
  "agent_name": "IntakeVisionAgent",
  "action": "hazard_detection",
  "data": {
    /* see structure above */
  },
  "execution_time_ms": 2340,
  "status": "success",
  "timestamp": "2025-12-13T10:30:15Z"
}
```

**Usage**:

```python
from models.execution_log import ExecutionLog

# Log agent action
log = ExecutionLog(
    session_id="sess_123",
    agent_name="IntakeVisionAgent",
    action="analyze_dimensions",
    data={
        "prompt": "...",
        "response": {...}
    },
    execution_time_ms=1500
)
session.add(log)
session.commit()

# Query session logs
logs = session.query(ExecutionLog).filter_by(
    session_id="sess_123"
).order_by(
    ExecutionLog.timestamp
).all()
```

---

### 6. `workflow_metrics` - Workflow Performance Tracking

Aggregated metrics for workflow execution analysis.

**Schema**:

| Column              | Type      | Constraints               | Description                                     |
| ------------------- | --------- | ------------------------- | ----------------------------------------------- |
| `id`                | TEXT      | PRIMARY KEY               | Metric UUID                                     |
| `session_id`        | TEXT      | NOT NULL                  | Workflow session ID                             |
| `workflow_type`     | TEXT      |                           | transformation, diy_guide, cost_estimate        |
| `start_time`        | TIMESTAMP | NOT NULL                  | Workflow start                                  |
| `end_time`          | TIMESTAMP |                           | Workflow completion                             |
| `total_duration_ms` | INTEGER   |                           | Total execution time                            |
| `agent_count`       | INTEGER   |                           | Number of agents involved                       |
| `success`           | BOOLEAN   |                           | Whether workflow completed successfully         |
| `error_category`    | TEXT      | NULLABLE                  | If failed: api_error, timeout, validation_error |
| `created_at`        | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Record creation                                 |

**Indexes**:

```sql
CREATE INDEX idx_workflow_metrics_session ON workflow_metrics(session_id);
CREATE INDEX idx_workflow_metrics_workflow_type ON workflow_metrics(workflow_type);
CREATE INDEX idx_workflow_metrics_success ON workflow_metrics(success);
CREATE INDEX idx_workflow_metrics_created_at ON workflow_metrics(created_at DESC);
```

**Example Row**:

```json
{
  "id": "metric_xyz123",
  "session_id": "sess_abc123",
  "workflow_type": "transformation",
  "start_time": "2025-12-13T10:30:00Z",
  "end_time": "2025-12-13T10:30:28Z",
  "total_duration_ms": 28000,
  "agent_count": 4,
  "success": true,
  "error_category": null,
  "created_at": "2025-12-13T10:30:28Z"
}
```

---

### 7. `ai_performance_metrics` - AI Model Performance

Tracks API usage, costs, and performance of AI models.

**Schema**:

| Column              | Type          | Constraints               | Description                                        |
| ------------------- | ------------- | ------------------------- | -------------------------------------------------- |
| `id`                | SERIAL        | PRIMARY KEY               | Auto-incrementing ID                               |
| `session_id`        | TEXT          |                           | Related workflow session                           |
| `model_name`        | TEXT          | NOT NULL                  | gemini-2.5-flash-flash, imagen-3, etc.             |
| `operation_type`    | TEXT          | NOT NULL                  | image_generation, text_generation, vision_analysis |
| `input_tokens`      | INTEGER       |                           | Tokens in prompt                                   |
| `output_tokens`     | INTEGER       |                           | Tokens in response                                 |
| `execution_time_ms` | INTEGER       |                           | Model execution time                               |
| `api_cost_usd`      | DECIMAL(10,6) |                           | Cost in USD                                        |
| `cache_hit`         | BOOLEAN       | DEFAULT FALSE             | Whether response was cached                        |
| `timestamp`         | TIMESTAMP     | DEFAULT CURRENT_TIMESTAMP | Metric timestamp                                   |

**Indexes**:

```sql
CREATE INDEX idx_ai_metrics_model ON ai_performance_metrics(model_name);
CREATE INDEX idx_ai_metrics_operation ON ai_performance_metrics(operation_type);
CREATE INDEX idx_ai_metrics_timestamp ON ai_performance_metrics(timestamp DESC);
CREATE INDEX idx_ai_metrics_session ON ai_performance_metrics(session_id);
```

**Example Row**:

```json
{
  "id": 54321,
  "session_id": "sess_abc123",
  "model_name": "gemini-2.5-flash-flash",
  "operation_type": "vision_analysis",
  "input_tokens": 1200,
  "output_tokens": 350,
  "execution_time_ms": 2340,
  "api_cost_usd": 0.00125,
  "cache_hit": false,
  "timestamp": "2025-12-13T10:30:15Z"
}
```

---

### 8. `error_logs` - Error Tracking

Comprehensive error logging for debugging and monitoring.

**Schema**:

| Column          | Type      | Constraints               | Description                                   |
| --------------- | --------- | ------------------------- | --------------------------------------------- |
| `id`            | SERIAL    | PRIMARY KEY               | Auto-incrementing ID                          |
| `session_id`    | TEXT      | NULLABLE                  | Related workflow session                      |
| `error_type`    | TEXT      | NOT NULL                  | APIError, ValidationError, TimeoutError, etc. |
| `error_message` | TEXT      | NOT NULL                  | Error description                             |
| `stack_trace`   | TEXT      |                           | Full stack trace                              |
| `context`       | JSONB     |                           | Additional error context                      |
| `severity`      | TEXT      | DEFAULT 'error'           | debug, info, warning, error, critical         |
| `resolved`      | BOOLEAN   | DEFAULT FALSE             | Whether issue was resolved                    |
| `timestamp`     | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Error occurrence time                         |

**Indexes**:

```sql
CREATE INDEX idx_error_logs_error_type ON error_logs(error_type);
CREATE INDEX idx_error_logs_severity ON error_logs(severity);
CREATE INDEX idx_error_logs_timestamp ON error_logs(timestamp DESC);
CREATE INDEX idx_error_logs_resolved ON error_logs(resolved);
```

**Example Row**:

```json
{
  "id": 98765,
  "session_id": "sess_abc123",
  "error_type": "APIError",
  "error_message": "Gemini API rate limit exceeded",
  "stack_trace": "Traceback (most recent call last):\n  File...",
  "context": {
    "api": "gemini",
    "endpoint": "/generateContent",
    "status_code": 429
  },
  "severity": "error",
  "resolved": false,
  "timestamp": "2025-12-13T10:30:45Z"
}
```

---

## Firestore Collections (ADK Sessions)

### Collection: `sessions`

Stores ADK workflow session state (durable, persistent).

**Document Structure**:

```typescript
{
  session_id: string,              // Unique session ID
  user_id: string,                 // User identifier
  user_prompt: string,             // Original user request
  project_state: {
    dimensions: {
      room_length_ft: number,
      room_width_ft: number,
      ceiling_height_ft: number,
      total_area_sqft: number
    },
    compliance_results: [
      {
        code_citation: string,
        compliant: boolean,
        fix_recommendation: string
      }
    ],
    design_artifacts: [
      {
        image_url: string,
        style: string
      }
    ],
    bill_of_materials: [
      {
        name: string,
        quantity: number,
        total_cost_cad: number
      }
    ]
  },
  status: "in_progress" | "awaiting_approval" | "completed",
  created_at: Timestamp,
  updated_at: Timestamp
}
```

**Usage**:

```python
from google.cloud import firestore

db = firestore.Client()

# Create session
session_ref = db.collection("sessions").document("sess_123")
session_ref.set({
    "session_id": "sess_123",
    "user_id": "user_123",
    "user_prompt": "Renovate my kitchen",
    "status": "in_progress",
    "created_at": firestore.SERVER_TIMESTAMP
})

# Update session
session_ref.update({
    "project_state.dimensions": {
        "room_length_ft": 12.0,
        "room_width_ft": 10.0
    },
    "updated_at": firestore.SERVER_TIMESTAMP
})

# Query sessions
sessions = db.collection("sessions") \
    .where("user_id", "==", "user_123") \
    .order_by("created_at", direction=firestore.Query.DESCENDING) \
    .limit(10) \
    .stream()
```

---

### Collection: `approvals`

HITL (Human-In-The-Loop) approval requests for purchases.

**Document Structure**:

```typescript
{
  approval_id: string,
  session_id: string,
  user_id: string,
  items: [
    {
      material: string,
      quantity: number,
      cost_cad: number
    }
  ],
  total_cost: number,
  status: "pending" | "approved" | "rejected",
  created_at: Timestamp,
  responded_at?: Timestamp,
  rejection_reason?: string
}
```

---

## Entity Relationships (ER Diagram)

```
┌─────────┐
│  users  │
└────┬────┘
     │ 1
     │
     │ N
┌────▼────────┐
│  projects   │◄────┐
└────┬────────┘     │
     │ 1            │
     │              │ 1
     │ N            │
┌────▼──────┐  ┌───┴──────────────┐
│  images   │  │ transformations  │
└────┬──────┘  └──────────────────┘
     │ 1
     │
     │ N
┌────▼──────────────┐
│ execution_logs    │
└───────────────────┘
```

**Relationship Details**:

1. **users ↔ projects**: One user has many projects
2. **projects ↔ images**: One project has many images
3. **projects ↔ transformations**: One project has many transformations
4. **images ↔ transformations**: One transformation references two images (original + transformed)
5. **users ↔ transformations**: One user has many transformations
6. **sessions (Firestore) ↔ execution_logs**: Linked by `session_id`

---

## Common Queries

### 1. Get User's Recent Projects

```python
from sqlalchemy import desc

projects = session.query(Project) \
    .filter_by(user_id="user_123") \
    .order_by(desc(Project.created_at)) \
    .limit(10) \
    .all()
```

### 2. Get Transformation History with Images

```python
from sqlalchemy.orm import joinedload

transformations = session.query(Transformation) \
    .options(
        joinedload(Transformation.original_image),
        joinedload(Transformation.transformed_image)
    ) \
    .filter_by(user_id="user_123") \
    .order_by(desc(Transformation.created_at)) \
    .all()
```

### 3. Calculate Total API Costs

```python
from sqlalchemy import func

total_cost = session.query(
    func.sum(AIPerformanceMetric.api_cost_usd)
).filter(
    AIPerformanceMetric.timestamp >= start_date,
    AIPerformanceMetric.timestamp <= end_date
).scalar()
```

### 4. Get Workflow Success Rate

```python
total_workflows = session.query(func.count(WorkflowMetric.id)).scalar()
successful_workflows = session.query(func.count(WorkflowMetric.id)) \
    .filter_by(success=True).scalar()

success_rate = (successful_workflows / total_workflows) * 100
```

### 5. Get Session Execution Timeline

```python
logs = session.query(ExecutionLog) \
    .filter_by(session_id="sess_123") \
    .order_by(ExecutionLog.timestamp) \
    .all()

for log in logs:
    print(f"{log.timestamp} | {log.agent_name} | {log.action} | {log.execution_time_ms}ms")
```

---

## Database Maintenance

### Backup Strategy

**SQLite (Development)**:

```bash
# Copy database file
cp homerview_ai.db homerview_ai_backup_$(date +%Y%m%d).db
```

**PostgreSQL (Production)**:

```bash
# Full backup
pg_dump -U homerview_user -F c -b -v \
  -f backup_$(date +%Y%m%d).dump homerview_ai

# Restore
pg_restore -U homerview_user -d homerview_ai -v backup_20251213.dump
```

**Firestore**:

```bash
# Export to GCS
gcloud firestore export gs://homerview-backups/$(date +%Y%m%d)

# Import
gcloud firestore import gs://homerview-backups/20251213
```

---

### Cleanup Jobs

**Delete Old Execution Logs** (keep 90 days):

```python
from datetime import datetime, timedelta

cutoff_date = datetime.now() - timedelta(days=90)
session.query(ExecutionLog) \
    .filter(ExecutionLog.timestamp < cutoff_date) \
    .delete()
session.commit()
```

**Archive Old Transformations** (move to cold storage):

```python
# Move transformations older than 1 year to archive table
old_transformations = session.query(Transformation) \
    .filter(Transformation.created_at < one_year_ago) \
    .all()

for trans in old_transformations:
    # Move images to GCS cold storage
    # Update transformation record
    trans.metadata["archived"] = True
session.commit()
```

---

### Performance Optimization

**Vacuum PostgreSQL** (reclaim space):

```sql
VACUUM ANALYZE;
```

**Rebuild Indexes**:

```sql
REINDEX TABLE transformations;
REINDEX TABLE execution_logs;
```

**Update Statistics**:

```sql
ANALYZE users;
ANALYZE projects;
ANALYZE transformations;
```

---

## Migration Management

### Create Migration

```bash
cd backend
python migrate.py create "Add metadata column to transformations"
```

### Run Migrations

```bash
# Upgrade to latest
python migrate.py up

# Downgrade one version
python migrate.py down

# Check current version
python migrate.py status
```

### Example Migration

```python
"""Add metadata column to transformations"""

def upgrade(connection):
    cursor = connection.cursor()
    cursor.execute("""
        ALTER TABLE transformations
        ADD COLUMN metadata TEXT
    """)
    connection.commit()

def downgrade(connection):
    cursor = connection.cursor()
    cursor.execute("""
        ALTER TABLE transformations
        DROP COLUMN metadata
    """)
    connection.commit()
```

---

## Security Best Practices

1. **Never commit credentials**: Use `.env` files (excluded in `.gitignore`)
2. **Use parameterized queries**: SQLAlchemy ORM handles this automatically
3. **Encrypt sensitive data**: Use pgcrypto for PostgreSQL
4. **Restrict database access**: Firewall rules + VPC
5. **Enable SSL connections**: Required for production
6. **Regular backups**: Automated daily backups to GCS
7. **Audit logging**: Track all data modifications
8. **Data retention policies**: Auto-delete old data

---

## Resources

- **SQLAlchemy Docs**: https://docs.sqlalchemy.org/
- **Alembic Docs**: https://alembic.sqlalchemy.org/
- **PostgreSQL Docs**: https://www.postgresql.org/docs/
- **Firestore Docs**: https://firebase.google.com/docs/firestore

---

**Last Updated**: December 13, 2025  
**Database Version**: 2.0 (ADK-powered)
