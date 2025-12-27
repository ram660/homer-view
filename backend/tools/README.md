# 🛠️ Tools Directory

This directory contains utility scripts for monitoring, analytics, and validation of the HomeView AI platform.

## Directory Structure

```
tools/
├── monitoring/       # Production monitoring and dashboards
├── analytics/        # Data analysis and insights
└── validation/       # Database and system validation
```

---

## 📊 Monitoring Tools (`tools/monitoring/`)

### `accuracy_dashboard.py`
**Purpose**: Real-time accuracy monitoring dashboard for AI predictions

**Usage**:
```bash
cd backend
python tools/monitoring/accuracy_dashboard.py
```

**Features**:
- ✅ Tracks transformation accuracy
- ✅ Monitors cost prediction accuracy
- ✅ Displays material detection performance
- ✅ Shows real-time metrics

**When to use**:
- Monitor production accuracy
- Debug AI model performance
- Generate accuracy reports

---

## 📈 Analytics Tools (`tools/analytics/`)

### `analyze_transformations.py`
**Purpose**: Analyze transformation patterns and success rates

**Usage**:
```bash
cd backend
python tools/analytics/analyze_transformations.py
```

**Features**:
- ✅ Transformation success rates
- ✅ Popular transformation types
- ✅ User behavior patterns
- ✅ Performance metrics

**When to use**:
- Understand user preferences
- Identify popular features
- Optimize transformation pipeline

---

### `analyze_workflows.py`
**Purpose**: Analyze customer workflows and journey patterns

**Usage**:
```bash
cd backend
python tools/analytics/analyze_workflows.py
```

**Features**:
- ✅ User journey analysis (315 lines)
- ✅ Workflow completion rates
- ✅ Drop-off points identification
- ✅ Feature usage statistics

**When to use**:
- Improve user experience
- Identify bottlenecks
- Optimize conversion funnel

---

## ✅ Validation Tools (`tools/validation/`)

### `check_db.py`
**Purpose**: Quick database health check and table verification

**Usage**:
```bash
cd backend
python tools/validation/check_db.py
```

**Features**:
- ✅ Lists all database tables
- ✅ Shows table schemas
- ✅ Verifies migrations
- ✅ Checks data integrity

**When to use**:
- After running migrations
- Debugging database issues
- Verifying production setup

---

### `check_sessions.py`
**Purpose**: Display and validate project sessions in database

**Usage**:
```bash
cd backend
python tools/validation/check_sessions.py
```

**Features**:
- ✅ Lists all project sessions
- ✅ Shows session details
- ✅ Validates session data
- ✅ Identifies orphaned sessions

**When to use**:
- Debug session issues
- Monitor active sessions
- Clean up old sessions

---

## Best Practices

### Running Tools in Production

1. **Use Read-Only Mode**: Most tools should run in read-only mode in production
2. **Schedule Analytics**: Run analytics tools during off-peak hours
3. **Monitor Performance**: Track tool execution time and resource usage
4. **Log Output**: Redirect output to log files for auditing

### Example Production Usage

```bash
# Run analytics weekly
0 2 * * 0 cd /app/backend && python tools/analytics/analyze_workflows.py >> /var/log/analytics.log 2>&1

# Check database health daily
0 6 * * * cd /app/backend && python tools/validation/check_db.py >> /var/log/db_health.log 2>&1

# Monitor accuracy hourly
0 * * * * cd /app/backend && python tools/monitoring/accuracy_dashboard.py >> /var/log/accuracy.log 2>&1
```

---

## Adding New Tools

When adding a new tool:

1. **Choose the right category**:
   - `monitoring/` - Real-time dashboards and alerts
   - `analytics/` - Data analysis and insights
   - `validation/` - Health checks and verification

2. **Follow naming convention**: `<action>_<subject>.py`
   - ✅ `check_database.py`
   - ✅ `analyze_costs.py`
   - ✅ `monitor_performance.py`

3. **Add documentation**:
   - Purpose
   - Usage instructions
   - Example output
   - When to use

4. **Include error handling**:
   - Graceful failures
   - Helpful error messages
   - Exit codes

5. **Make it configurable**:
   - Use environment variables
   - Accept command-line arguments
   - Provide sensible defaults

---

## Dependencies

Most tools use the same dependencies as the main application:
```bash
pip install -r requirements.txt
```

---

**Last Updated**: 2025-12-18  
**Total Tools**: 5 scripts

