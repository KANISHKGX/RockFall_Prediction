# Design Document: PostgreSQL Integration

## Overview

This design document specifies the technical architecture for integrating PostgreSQL database support into the XAI MVP FastAPI application. The integration adds persistent storage capabilities for audit logging and historical data analysis while maintaining the current API performance and backward compatibility.

### Key Design Goals

1. **Async-First Architecture**: All database operations use SQLAlchemy 2.0+ with asyncpg for non-blocking I/O
2. **Zero API Impact**: Database writes are fire-and-forget; reads have strict performance budgets
3. **Graceful Degradation**: Application continues functioning when database is unavailable
4. **Migration Safety**: Alembic-managed schema changes with automatic or manual application
5. **Production Ready**: Connection pooling, circuit breakers, retry logic, and comprehensive monitoring

### Current State Analysis

The existing implementation provides a foundation but requires significant refactoring:

**Existing Components:**
- Synchronous SQLAlchemy setup in `database.py` (needs async conversion)
- Four database models: `AnalysisRecord`, `AlertRecord`, `AuditLog`, `HistoricalData`
- Basic connection checking and table initialization
- Environment-based configuration

**Required Changes:**
- Convert from sync SQLAlchemy to async (SQLAlchemy 2.0 + asyncpg)
- Implement async session management and dependency injection
- Add Alembic for migration management
- Implement middleware for automatic audit logging
- Add new API endpoints for history retrieval, trends, and audit queries
- Implement background tasks for async writes and cleanup
- Add circuit breaker and retry patterns
- Implement connection pool monitoring

## Architecture

### System Architecture

```mermaid
graph TB
    subgraph "FastAPI Application"
        API[API Endpoints]
        MW[Audit Middleware]
        BG[Background Tasks]
        
        API --> MW
        MW --> BG
    end
    
    subgraph "Database Layer"
        DM[Database Manager]
        CP[Connection Pool]
        CB[Circuit Breaker]
        
        DM --> CP
        DM --> CB
    end
    
    subgraph "Storage Components"
        AL[Audit Logger]
        HS[History Store]
        CL[Cleanup Service]
        
        AL --> DM
        HS --> DM
        CL --> DM
    end
    
    subgraph "PostgreSQL"
        DB[(PostgreSQL Database)]
        
        DB --> Tables[audit_logs<br/>analysis_records<br/>historical_data<br/>alert_records]
    end
    
    MW --> AL
    API --> HS
    BG --> AL
    BG --> HS
    BG --> CL
    CP --> DB
    CB --> CP
    
    style API fill:#e1f5ff
    style DM fill:#fff4e1
    style DB fill:#e8f5e9
```

### Request Flow

**Write Operations (Audit + History):**
```
1. Client Request → FastAPI Endpoint
2. Middleware captures request data
3. Endpoint processes business logic
4. Endpoint returns response to client (no wait)
5. Background task writes audit log (async)
6. Background task writes history record (async)
7. Retry on failure (up to 3 attempts)
8. Log error if all retries fail
```

**Read Operations (History/Trends/Audit Queries):**
```
1. Client Request → FastAPI Endpoint
2. Endpoint validates parameters
3. Database Manager executes query (async)
4. Circuit breaker checks health
5. Query with timeout (500-1000ms)
6. Return results or 503 on failure
```

### Component Responsibilities

**Database Manager** (`app/database.py`):
- Async engine and session factory creation
- Connection pool configuration and monitoring
- Health checks and connectivity verification
- Graceful startup/shutdown
- Metrics exposure

**Audit Logger** (`app/services/audit_logger.py`):
- Capture request/response data
- Sanitize sensitive information
- Async write to database
- Retry logic with exponential backoff
- Error handling without blocking API

**History Store** (`app/services/history_store.py`):
- Save analysis results
- Associate with audit logs via request_id
- Async write operations
- Batch operations for efficiency

**Migration Manager** (`alembic/`):
- Version-controlled schema changes
- Automatic or manual migration application
- Rollback support
- Migration history tracking

**Cleanup Service** (`app/services/cleanup_service.py`):
- Scheduled daily cleanup task
- Delete old audit logs based on retention policy
- Archive or delete old historical data
- Batch processing to avoid long transactions

**Circuit Breaker** (`app/utils/circuit_breaker.py`):
- Track database operation failures
- Open circuit after threshold (5 failures)
- Half-open state for recovery testing
- Automatic reset after timeout (30 seconds)

## Components and Interfaces

### Database Manager

**File:** `app/database.py`

**Async Engine Configuration:**
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool, QueuePool

# Async engine with asyncpg
engine = create_async_engine(
    DATABASE_URL,  # postgresql+asyncpg://user:pass@host:port/db
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False,
    future=True
)

# Async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)
```

**Dependency Injection:**
```python
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Async database session dependency"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

**Health Check:**
```python
async def check_db_connection() -> bool:
    """Verify database connectivity"""
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False
```

**Connection Pool Metrics:**
```python
def get_pool_metrics() -> dict:
    """Expose connection pool statistics"""
    pool = engine.pool
    return {
        "size": pool.size(),
        "checked_in": pool.checkedin(),
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow(),
        "total": pool.size() + pool.overflow()
    }
```

### Database Models

**File:** `app/db_models.py`

**Schema Refinements:**

The existing models need these enhancements:

1. **Add indexes for query performance:**
   - Composite index on `(site_id, created_at)` for history queries
   - Index on `endpoint` and `status_code` for audit queries
   - Partial indexes for active alerts

2. **Add foreign key relationships:**
   - Link `AnalysisRecord` to `AuditLog` via `request_id`

3. **Add constraints:**
   - Check constraints for valid risk levels
   - Not null constraints on critical fields

4. **Optimize JSON storage:**
   - Use JSONB for better query performance in PostgreSQL

**Enhanced Model Example:**
```python
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Index, CheckConstraint, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

class AnalysisRecord(Base):
    __tablename__ = "analysis_records"
    
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String(100), unique=True, nullable=False)
    site_id = Column(String(50), nullable=False)
    
    # ... other columns ...
    
    dominant_drivers = Column(JSONB)  # Changed from JSON to JSONB
    forecast_trend = Column(JSONB)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship to audit log
    audit_log = relationship("AuditLog", back_populates="analysis_record", uselist=False)
    
    __table_args__ = (
        Index('ix_analysis_site_date', 'site_id', 'created_at'),
        CheckConstraint(
            "interpreted_risk_level IN ('low', 'medium', 'high', 'critical')",
            name='ck_valid_risk_level'
        ),
    )
```

### Audit Logger Service

**File:** `app/services/audit_logger.py`

**Interface:**
```python
class AuditLogger:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.circuit_breaker = CircuitBreaker(threshold=5, timeout=30)
    
    async def log_request_response(
        self,
        request_id: str,
        method: str,
        endpoint: str,
        status_code: int,
        processing_time_ms: int,
        request_body: dict | None = None,
        response_body: dict | None = None,
        user_id: str | None = None,
        site_id: str | None = None,
        client_ip: str | None = None,
        user_agent: str | None = None
    ) -> None:
        """Log API request/response asynchronously"""
        
    def _sanitize_headers(self, headers: dict) -> dict:
        """Remove sensitive headers"""
        
    def _truncate_body(self, body: dict, max_size: int = 10240) -> dict:
        """Truncate large request/response bodies"""
```

**Implementation Strategy:**
- Fire-and-forget pattern using FastAPI BackgroundTasks
- Retry with exponential backoff (3 attempts)
- Circuit breaker to prevent cascade failures
- Structured logging for failed writes

### History Store Service

**File:** `app/services/history_store.py`

**Interface:**
```python
class HistoryStore:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.circuit_breaker = CircuitBreaker(threshold=5, timeout=30)
    
    async def save_analysis_result(
        self,
        request_id: str,
        site_id: str,
        analysis_result: dict,
        input_params: dict,
        processing_time_ms: int
    ) -> None:
        """Save analysis result to history"""
        
    async def get_site_history(
        self,
        site_id: str,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        risk_level: str | None = None,
        page: int = 1,
        page_size: int = 50
    ) -> tuple[list[AnalysisRecord], int]:
        """Retrieve historical analysis results with pagination"""
        
    async def calculate_trends(
        self,
        site_id: str,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        group_by: str = "daily"
    ) -> dict:
        """Calculate statistical trends from historical data"""
```

### Middleware for Audit Logging

**File:** `app/middleware/audit_middleware.py`

**Implementation:**
```python
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
import time
import uuid

class AuditMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, audit_logger: AuditLogger):
        super().__init__(app)
        self.audit_logger = audit_logger
    
    async def dispatch(self, request: Request, call_next):
        # Generate request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Capture request data
        start_time = time.time()
        method = request.method
        endpoint = request.url.path
        
        # Read request body (if present)
        request_body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            body_bytes = await request.body()
            if body_bytes:
                request_body = body_bytes.decode()
        
        # Process request
        response = await call_next(request)
        
        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # Schedule audit log write (background task)
        # This doesn't block the response
        background_tasks = BackgroundTasks()
        background_tasks.add_task(
            self.audit_logger.log_request_response,
            request_id=request_id,
            method=method,
            endpoint=endpoint,
            status_code=response.status_code,
            processing_time_ms=processing_time_ms,
            request_body=request_body,
            client_ip=request.client.host,
            user_agent=request.headers.get("user-agent")
        )
        
        return response
```

### API Endpoints

**New Endpoints to Add:**

**1. Historical Data Retrieval**
```python
@router.get("/history/{site_id}", response_model=HistoryResponse)
async def get_site_history(
    site_id: str,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    risk_level: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
) -> HistoryResponse:
    """Retrieve historical analysis results for a site"""
```

**2. Trend Analysis**
```python
@router.get("/history/{site_id}/trends", response_model=TrendResponse)
async def get_site_trends(
    site_id: str,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    group_by: str = Query("daily", regex="^(daily|weekly|monthly)$"),
    db: AsyncSession = Depends(get_db)
) -> TrendResponse:
    """Calculate trends from historical data"""
```

**3. Audit Log Querying**
```python
@router.get("/audit/logs", response_model=AuditLogsResponse)
async def query_audit_logs(
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    endpoint: str | None = None,
    status_code: int | None = None,
    request_id: str | None = None,
    user_id: str | None = None,
    site_id: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
) -> AuditLogsResponse:
    """Query audit logs with flexible filters"""
```

**4. Database Health Check**
```python
@router.get("/health/database", response_model=DatabaseHealthResponse)
async def database_health() -> DatabaseHealthResponse:
    """Check database connectivity and pool status"""
```

### Migration Management

**Alembic Configuration:**

**File:** `alembic.ini`
```ini
[alembic]
script_location = alembic
prepend_sys_path = .
sqlalchemy.url = postgresql+asyncpg://%(DB_USER)s:%(DB_PASSWORD)s@%(DB_HOST)s:%(DB_PORT)s/%(DB_NAME)s

[post_write_hooks]
hooks = black
black.type = console_scripts
black.entrypoint = black
```

**File:** `alembic/env.py`
```python
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context
import asyncio

from app.database import Base
from app.db_models import *  # Import all models

config = context.config

# Set SQLAlchemy URL from environment
config.set_main_option(
    "sqlalchemy.url",
    os.getenv("DATABASE_URL", "").replace("postgresql://", "postgresql+asyncpg://")
)

target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    
    with context.begin_transaction():
        context.run_migrations()

async def run_async_migrations(connection: Connection) -> None:
    """Run migrations in async mode"""
    await connection.run_sync(do_run_migrations)

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online() -> None:
    """Run migrations in 'online' mode"""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    
    async with connectable.connect() as connection:
        await run_async_migrations(connection)
    
    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
```

**Auto-Migration on Startup:**
```python
# In app/main.py startup event
async def apply_migrations():
    """Apply pending migrations automatically if enabled"""
    if os.getenv("AUTO_MIGRATE", "false").lower() == "true":
        try:
            from alembic.config import Config
            from alembic import command
            
            alembic_cfg = Config("alembic.ini")
            command.upgrade(alembic_cfg, "head")
            logger.info("✅ Database migrations applied successfully")
        except Exception as e:
            logger.error(f"❌ Migration failed: {e}")
            raise
    else:
        # Check for pending migrations
        # Log warning if any exist
        pass
```

## Data Models

### Entity Relationship Diagram

```mermaid
erDiagram
    AUDIT_LOGS ||--o| ANALYSIS_RECORDS : "links via request_id"
    ANALYSIS_RECORDS ||--o{ HISTORICAL_DATA : "aggregates to"
    ANALYSIS_RECORDS }o--|| ALERT_RECORDS : "may trigger"
    
    AUDIT_LOGS {
        int id PK
        string request_id UK
        string endpoint
        string method
        int status_code
        int processing_time_ms
        jsonb request_body
        jsonb response_body
        string client_ip
        string user_agent
        timestamp created_at
    }
    
    ANALYSIS_RECORDS {
        int id PK
        string request_id UK,FK
        string site_id
        float failure_probability
        float mean_fos
        string interpreted_risk_level
        string stability_assessment
        float confidence_score
        jsonb dominant_drivers
        jsonb forecast_trend
        timestamp created_at
        int processing_time_ms
    }
    
    HISTORICAL_DATA {
        int id PK
        string site_id
        timestamp date
        string risk_level
        float mean_fos
        float failure_probability
        float confidence
        jsonb analysis_data
        timestamp created_at
    }
    
    ALERT_RECORDS {
        int id PK
        string site_id
        string severity
        text message
        string status
        float failure_probability
        float mean_fos
        timestamp created_at
        timestamp resolved_at
    }
```

### Index Strategy

**Performance-Critical Indexes:**

1. **audit_logs:**
   - `(created_at DESC)` - Time-based queries
   - `(endpoint, created_at)` - Endpoint-specific queries
   - `(status_code, created_at)` - Error analysis
   - `(request_id)` - Unique lookups

2. **analysis_records:**
   - `(site_id, created_at DESC)` - Site history queries (composite)
   - `(request_id)` - Unique lookups
   - `(interpreted_risk_level, created_at)` - Risk-based filtering

3. **historical_data:**
   - `(site_id, date DESC)` - Trend analysis (composite)
   - `(risk_level, date)` - Risk trend queries

4. **alert_records:**
   - `(site_id, created_at DESC)` - Site alerts
   - `(severity, status, created_at)` - Active high-severity alerts (partial index)

**Partial Index Example:**
```sql
CREATE INDEX ix_active_high_alerts 
ON alert_records (site_id, created_at DESC) 
WHERE status = 'active' AND severity IN ('HIGH', 'CRITICAL');
```

### Data Retention Strategy

**Retention Policies:**
- Audit logs: 90 days (configurable via `AUDIT_RETENTION_DAYS`)
- Historical data: 365 days (configurable via `HISTORY_RETENTION_DAYS`)
- Alert records: Keep all (archive resolved alerts older than 180 days)

**Archive Tables:**
```sql
CREATE TABLE audit_logs_archive (LIKE audit_logs INCLUDING ALL);
CREATE TABLE historical_data_archive (LIKE historical_data INCLUDING ALL);
```

**Cleanup Process:**
1. Run daily at configured time (default: 2 AM)
2. Move records to archive tables (if archival enabled)
3. Delete records older than retention period
4. Process in batches of 1000 records
5. Commit after each batch to avoid long transactions
6. Log cleanup statistics



## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all 96 acceptance criteria, I identified several areas of redundancy that can be consolidated:

**Redundancy Analysis:**

1. **Async Write Properties (3.7, 4.5, 8.3)**: All three test that database writes don't block API responses. These can be combined into one comprehensive property about async operations.

2. **Error Handling Properties (3.8, 4.6, 9.2)**: All test that write failures don't propagate to API responses. Can be combined into one property about error isolation.

3. **Filtering Properties (5.4, 5.5, 6.5, 7.2, 7.3, 7.4, 7.5, 7.6)**: Multiple properties test query filtering. Can be consolidated into fewer properties about filter correctness.

4. **Pagination Properties (5.3, 7.7)**: Both test pagination behavior. Can be combined into one property.

5. **Ordering Properties (5.6, 7.8)**: Both test descending timestamp ordering. Can be combined.

6. **Field Presence Properties (3.1, 3.2, 4.2, 4.3, 6.3)**: Multiple properties test that required fields are present. Can be consolidated.

7. **Graceful Degradation (9.4, 12.6)**: Both test that API works without database. Can be combined.

After consolidation, we have 45 unique testable properties.

### Property 1: Connection Retry with Exponential Backoff

*For any* database connection failure, the Database_Manager should retry up to 5 times with exponentially increasing delays between attempts.

**Validates: Requirements 1.4**

### Property 2: Migration Atomicity

*For any* database migration, if the migration fails at any point, all changes should be rolled back, leaving the database in its pre-migration state.

**Validates: Requirements 2.8**

### Property 3: Audit Log Completeness

*For any* API request, the audit log should contain the request method, endpoint path, status code, processing time, and timestamp with microsecond precision.

**Validates: Requirements 3.1, 3.2, 3.4**

### Property 4: Unique Request IDs

*For any* two concurrent API requests, each should be assigned a unique Request_ID that is stored in the audit log.

**Validates: Requirements 3.3**

### Property 5: Conditional Field Extraction

*For any* API request that contains user_id or site_id in the request body or headers, those values should be extracted and stored in the audit log.

**Validates: Requirements 3.5**

### Property 6: Client IP Capture

*For any* API request, the client IP address should be captured and stored in the audit log.

**Validates: Requirements 3.6**

### Property 7: Async Write Non-Blocking

*For any* API request that triggers audit logging or history storage, the response time should not increase by more than 10ms compared to the same request without database operations.

**Validates: Requirements 3.7, 4.5, 8.3**

### Property 8: Write Failure Isolation

*For any* database write operation (audit log or history) that fails, the API request should still complete successfully and return the expected response.

**Validates: Requirements 3.8, 4.6, 9.2**

### Property 9: Sensitive Header Exclusion

*For any* API request containing sensitive headers (Authorization, API-Key, X-API-Key), those headers should not appear in the stored audit log.

**Validates: Requirements 3.9**

### Property 10: Body Truncation

*For any* API request or response with a body larger than 10KB, the stored audit log should contain a truncated version that is at most 10KB in size.

**Validates: Requirements 3.10**

### Property 11: Analysis Result Persistence

*For any* completed analysis request, a corresponding record should be created in the analysis_records table with all required fields populated.

**Validates: Requirements 4.1, 4.2, 4.3**

### Property 12: Request ID Association

*For any* analysis result stored in the database, there should be a corresponding audit log entry with the same Request_ID.

**Validates: Requirements 4.4**

### Property 13: Analysis Data Round-Trip

*For any* analysis result saved to the database, retrieving it by Request_ID should return data that matches the original analysis output (all fields preserved).

**Validates: Requirements 4.8**

### Property 14: Site History Filtering

*For any* site_id, querying the history endpoint should return only analysis results where the site_id matches the query parameter.

**Validates: Requirements 5.2**

### Property 15: Pagination Correctness

*For any* paginated query with page size N, the response should contain at most N results, and requesting page 2 should return the next N results without overlap.

**Validates: Requirements 5.3, 7.7**

### Property 16: Date Range Filtering

*For any* query with start_date and end_date parameters, all returned results should have timestamps within the specified range (inclusive).

**Validates: Requirements 5.4, 6.5, 7.2**

### Property 17: Risk Level Filtering

*For any* history query with a risk_level parameter, all returned results should have an interpreted_risk_level that matches the specified value.

**Validates: Requirements 5.5**

### Property 18: Descending Timestamp Ordering

*For any* query that returns multiple results (history, trends, audit logs), the results should be ordered by timestamp in descending order (newest first).

**Validates: Requirements 5.6, 7.8**

### Property 19: Trend Calculation Completeness

*For any* site with at least 5 historical data points, the trends endpoint should return all required fields: average risk level, trend direction, confidence score trends, and high-risk frequency.

**Validates: Requirements 6.2, 6.3**

### Property 20: Time Period Grouping

*For any* trends query with group_by parameter set to "daily", "weekly", or "monthly", the returned data points should be aggregated according to the specified time period.

**Validates: Requirements 6.4**

### Property 21: Trend Confidence Indicators

*For any* trends calculation, the response should include confidence indicators that increase with data volume and decrease with variance.

**Validates: Requirements 6.8**

### Property 22: Audit Log Endpoint Filtering

*For any* audit log query with an endpoint parameter, all returned results should have an endpoint field that matches the specified value.

**Validates: Requirements 7.3**

### Property 23: Audit Log Status Code Filtering

*For any* audit log query with a status_code parameter, all returned results should have a status_code field that matches the specified value.

**Validates: Requirements 7.4**

### Property 24: Audit Log Request ID Filtering

*For any* audit log query with a request_id parameter, the response should contain at most one result with that exact Request_ID.

**Validates: Requirements 7.5**

### Property 25: Conditional Audit Filtering

*For any* audit log query with user_id or site_id parameters, only results where those fields match (when present in the audit log) should be returned.

**Validates: Requirements 7.6**

### Property 26: Query Result Caching

*For any* identical query executed twice within 5 minutes, the second query should return the same results and complete faster than the first query.

**Validates: Requirements 8.7**

### Property 27: Write Operation Retry

*For any* database write operation that fails with a transient error, the Database_Manager should retry the operation up to 3 times with exponential backoff before giving up.

**Validates: Requirements 9.1**

### Property 28: Read Failure Error Response

*For any* database read operation that fails, the API should return HTTP 503 with a descriptive error message rather than HTTP 500 or crashing.

**Validates: Requirements 9.3**

### Property 29: Graceful Degradation

*For any* API request to existing endpoints (/api/v1/xai/analyze, /api/v1/xai/from-simulation), if the database is unavailable, the request should still complete successfully without audit logging or history storage.

**Validates: Requirements 9.4, 12.6**

### Property 30: Circuit Breaker Activation

*For any* sequence of 5 consecutive database operation failures, the circuit breaker should open and subsequent operations should fail fast without attempting database access.

**Validates: Requirements 9.6**

### Property 31: Circuit Breaker Reset

*For any* circuit breaker that has been open for 30 seconds, the next database operation should attempt to execute (half-open state) to test if the database has recovered.

**Validates: Requirements 9.6**

### Property 32: Configuration Validation

*For any* invalid configuration value (e.g., negative pool size, invalid SSL mode), the Database_Manager should detect the error during startup and fail with a descriptive error message.

**Validates: Requirements 10.5**

### Property 33: Password Masking in Logs

*For any* log message that includes database configuration, the password field should be masked (e.g., "***") rather than displayed in plain text.

**Validates: Requirements 10.8**

### Property 34: Audit Log Retention

*For any* audit log record older than the configured retention period, the cleanup task should delete it from the audit_logs table.

**Validates: Requirements 11.2**

### Property 35: Historical Data Retention

*For any* analysis record older than the configured retention period, the cleanup task should either archive it to the archive table or delete it, depending on configuration.

**Validates: Requirements 11.3**

### Property 36: Cleanup Batch Processing

*For any* cleanup operation that needs to delete more than 1000 records, the operation should be split into batches of at most 1000 records, with a commit after each batch.

**Validates: Requirements 11.6**

### Property 37: Archival Before Deletion

*For any* old record when archival is enabled, the record should first be copied to the corresponding archive table before being deleted from the main table.

**Validates: Requirements 11.7**

### Property 38: Cleanup Statistics Logging

*For any* cleanup operation, the Database_Manager should log the number of records deleted or archived for both audit logs and historical data.

**Validates: Requirements 11.5**

### Property 39: Backward Compatible Request Schema

*For any* request to existing endpoints (/api/v1/xai/analyze, /api/v1/xai/from-simulation), the request schema should remain unchanged from the pre-database-integration version.

**Validates: Requirements 12.1, 12.2**

### Property 40: Backward Compatible Response Schema

*For any* response from existing endpoints, all field names and types should match the pre-database-integration version exactly.

**Validates: Requirements 12.8**

### Property 41: Transparent Database Integration

*For any* request to existing endpoints, the response should be identical whether database operations succeed or fail (database operations are transparent).

**Validates: Requirements 12.3**

### Property 42: Error Response Preservation

*For any* error condition that existed before database integration (e.g., invalid input), the error response and status code should remain unchanged.

**Validates: Requirements 12.5**

### Property 43: Connection Pool Metrics Availability

*For any* request to the pool metrics endpoint, the response should include size, checked_in, checked_out, overflow, and total connection counts.

**Validates: Requirements 1.8**

### Property 44: Database Health Check

*For any* request to the health check endpoint, the response should indicate whether the database is currently reachable and the circuit breaker state.

**Validates: Requirements 9.7**

### Property 45: Auto-Migration Execution

*For any* application startup with auto-migration enabled and pending migrations, all pending migrations should be applied before the application accepts requests.

**Validates: Requirements 2.4**

## Error Handling

### Error Categories

**1. Connection Errors**
- Initial connection failure during startup
- Connection loss during operation
- Connection pool exhaustion
- SSL/TLS handshake failures

**Strategy:**
- Retry with exponential backoff (5 attempts for startup, 3 for operations)
- Circuit breaker to prevent cascade failures
- Graceful degradation (continue without database)
- Detailed logging with connection parameters (password masked)

**2. Query Errors**
- Syntax errors (should not happen with ORM)
- Constraint violations
- Timeout errors
- Deadlocks

**Strategy:**
- For writes: Retry up to 3 times, then log and discard
- For reads: Return HTTP 503 with descriptive message
- Log full query context for debugging
- Monitor error rates for alerting

**3. Migration Errors**
- Migration script syntax errors
- Constraint violations during migration
- Timeout during long-running migrations

**Strategy:**
- All migrations run in transactions (automatic rollback)
- Validate migration scripts in CI/CD
- Test migrations against production-like data volumes
- Manual migration option for production deployments

**4. Data Validation Errors**
- Invalid data types
- Missing required fields
- Data too large for column

**Strategy:**
- Validate data before database operations
- Truncate large fields (request/response bodies)
- Use Pydantic models for type safety
- Log validation failures for monitoring

### Error Response Format

**Read Operation Failures:**
```json
{
  "error": "Database Unavailable",
  "message": "Unable to retrieve historical data. Please try again later.",
  "status_code": 503,
  "request_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Write Operation Failures:**
- No error response (fire-and-forget)
- Logged internally for monitoring
- Metrics tracked for alerting

### Circuit Breaker States

**Closed (Normal Operation):**
- All database operations execute normally
- Failures are counted
- Threshold: 5 consecutive failures

**Open (Database Unavailable):**
- Database operations fail fast without execution
- Read operations return HTTP 503
- Write operations are logged and discarded
- Duration: 30 seconds

**Half-Open (Testing Recovery):**
- Next operation is allowed to execute
- Success → Close circuit
- Failure → Open circuit for another 30 seconds

### Retry Strategy

**Exponential Backoff Formula:**
```
delay = base_delay * (2 ^ attempt) + random_jitter
```

**Configuration:**
- Base delay: 100ms
- Max attempts: 3 (operations), 5 (startup)
- Max delay: 5000ms
- Jitter: ±25% to prevent thundering herd

**Retryable Errors:**
- Connection timeout
- Connection refused
- Connection reset
- Deadlock detected
- Lock timeout

**Non-Retryable Errors:**
- Authentication failure
- Invalid database name
- Syntax errors
- Constraint violations

## Testing Strategy

### Dual Testing Approach

This feature requires both unit tests and property-based tests for comprehensive coverage:

**Unit Tests** focus on:
- Specific examples of correct behavior
- Edge cases (empty results, minimum data points)
- Error conditions (connection failures, invalid config)
- Integration points (middleware, background tasks)
- Startup/shutdown sequences

**Property-Based Tests** focus on:
- Universal properties across all inputs
- Data integrity (round-trip properties)
- Filtering and pagination correctness
- Retry and circuit breaker behavior
- Backward compatibility guarantees

### Property-Based Testing Configuration

**Framework:** Hypothesis (Python)

**Configuration:**
```python
from hypothesis import given, settings, strategies as st

@settings(max_examples=100, deadline=None)
@given(
    site_id=st.text(min_size=1, max_size=50),
    analysis_data=st.builds(AnalysisResult),
)
async def test_property_13_analysis_data_round_trip(site_id, analysis_data):
    """
    Feature: postgresql-integration, Property 13: Analysis Data Round-Trip
    
    For any analysis result saved to the database, retrieving it by Request_ID
    should return data that matches the original analysis output.
    """
    # Save analysis result
    request_id = await history_store.save_analysis_result(
        site_id=site_id,
        analysis_result=analysis_data,
        ...
    )
    
    # Retrieve by request_id
    retrieved = await history_store.get_by_request_id(request_id)
    
    # Assert all fields match
    assert retrieved.site_id == site_id
    assert retrieved.risk_level == analysis_data.risk_level
    assert retrieved.confidence_score == analysis_data.confidence_score
    # ... assert all other fields
```

**Test Organization:**
```
tests/
├── unit/
│   ├── test_database_manager.py
│   ├── test_audit_logger.py
│   ├── test_history_store.py
│   ├── test_cleanup_service.py
│   └── test_circuit_breaker.py
├── integration/
│   ├── test_api_endpoints.py
│   ├── test_middleware.py
│   └── test_migrations.py
└── properties/
    ├── test_audit_properties.py
    ├── test_history_properties.py
    ├── test_query_properties.py
    ├── test_resilience_properties.py
    └── test_backward_compatibility_properties.py
```

### Test Data Strategies

**Hypothesis Strategies:**

```python
# Generate valid site IDs
site_ids = st.text(
    alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')),
    min_size=1,
    max_size=50
)

# Generate analysis results
analysis_results = st.builds(
    AnalysisResult,
    risk_level=st.sampled_from(['low', 'medium', 'high', 'critical']),
    confidence_score=st.floats(min_value=0.0, max_value=1.0),
    failure_probability=st.floats(min_value=0.0, max_value=1.0),
    mean_fos=st.floats(min_value=0.1, max_value=5.0),
)

# Generate request bodies (with size variations)
request_bodies = st.one_of(
    st.none(),
    st.dictionaries(
        keys=st.text(min_size=1, max_size=20),
        values=st.recursive(
            st.one_of(st.text(), st.integers(), st.floats(), st.booleans()),
            lambda children: st.lists(children) | st.dictionaries(st.text(), children),
            max_leaves=50
        )
    )
)

# Generate large bodies (for truncation testing)
large_bodies = st.dictionaries(
    keys=st.text(min_size=1, max_size=20),
    values=st.text(min_size=10000, max_size=50000)
)

# Generate date ranges
date_ranges = st.tuples(
    st.datetimes(min_value=datetime(2020, 1, 1), max_value=datetime(2024, 12, 31)),
    st.datetimes(min_value=datetime(2020, 1, 1), max_value=datetime(2024, 12, 31))
).filter(lambda dates: dates[0] <= dates[1])
```

### Unit Test Examples

**Example 1: Startup Connection Failure**
```python
async def test_startup_with_connection_failure():
    """Test that application starts in degraded mode when database is unavailable"""
    # Mock database to fail connection
    with patch('app.database.engine.connect', side_effect=ConnectionError):
        app = create_app()
        # Should not raise exception
        await app.startup()
        
        # Verify degraded mode
        assert app.state.database_available is False
        
        # Verify existing endpoints still work
        response = await client.post("/api/v1/xai/analyze", json=valid_request)
        assert response.status_code == 200
```

**Example 2: Migration Rollback**
```python
async def test_migration_rollback_on_failure():
    """Test that failed migrations are rolled back completely"""
    # Create migration that will fail halfway
    migration_script = """
    def upgrade():
        op.create_table('test_table', ...)
        op.execute("INVALID SQL")  # This will fail
    """
    
    # Apply migration
    with pytest.raises(Exception):
        await migration_manager.apply_migration(migration_script)
    
    # Verify table was not created (rollback successful)
    async with engine.begin() as conn:
        result = await conn.execute(
            text("SELECT * FROM information_schema.tables WHERE table_name='test_table'")
        )
        assert result.rowcount == 0
```

**Example 3: Circuit Breaker Opening**
```python
async def test_circuit_breaker_opens_after_threshold():
    """Test that circuit breaker opens after 5 consecutive failures"""
    circuit_breaker = CircuitBreaker(threshold=5, timeout=30)
    
    # Simulate 5 failures
    for _ in range(5):
        with pytest.raises(Exception):
            async with circuit_breaker:
                raise ConnectionError("Database unavailable")
    
    # Circuit should now be open
    assert circuit_breaker.state == CircuitState.OPEN
    
    # Next operation should fail fast
    start_time = time.time()
    with pytest.raises(CircuitBreakerOpenError):
        async with circuit_breaker:
            await some_database_operation()
    
    # Should fail immediately (< 10ms)
    assert time.time() - start_time < 0.01
```

### Integration Test Examples

**Example 1: End-to-End Audit Logging**
```python
async def test_end_to_end_audit_logging():
    """Test that API request is audited correctly"""
    # Make API request
    request_data = {"site_id": "SITE001", "failure_probability": 0.15}
    response = await client.post("/api/v1/xai/analyze", json=request_data)
    
    assert response.status_code == 200
    
    # Wait for background task to complete
    await asyncio.sleep(0.5)
    
    # Query audit logs
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(AuditLog).where(AuditLog.endpoint == "/api/v1/xai/analyze")
            .order_by(AuditLog.created_at.desc())
            .limit(1)
        )
        audit_log = result.scalar_one()
        
        assert audit_log.method == "POST"
        assert audit_log.status_code == 200
        assert audit_log.request_body["site_id"] == "SITE001"
        assert audit_log.processing_time_ms > 0
```

**Example 2: History Retrieval with Filters**
```python
async def test_history_retrieval_with_filters():
    """Test that history endpoint correctly filters results"""
    # Create test data
    site_id = "SITE001"
    await create_analysis_records(
        site_id=site_id,
        count=100,
        date_range=(datetime(2024, 1, 1), datetime(2024, 12, 31)),
        risk_levels=['low', 'medium', 'high']
    )
    
    # Query with filters
    response = await client.get(
        f"/api/v1/history/{site_id}",
        params={
            "start_date": "2024-06-01",
            "end_date": "2024-08-31",
            "risk_level": "high",
            "page_size": 20
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify all results match filters
    for record in data["results"]:
        assert record["site_id"] == site_id
        assert datetime.fromisoformat(record["created_at"]) >= datetime(2024, 6, 1)
        assert datetime.fromisoformat(record["created_at"]) <= datetime(2024, 8, 31)
        assert record["risk_level"] == "high"
    
    # Verify pagination
    assert len(data["results"]) <= 20
```

### Performance Testing

**Load Testing Scenarios:**

1. **Baseline Performance (No Database):**
   - Measure response time for /api/v1/xai/analyze without database
   - Target: < 100ms p95

2. **With Database (Async Writes):**
   - Measure response time with audit logging and history storage
   - Target: < 110ms p95 (within 10ms of baseline)

3. **History Queries:**
   - Query 10,000 records with various filters
   - Target: < 500ms p95

4. **Trend Analysis:**
   - Calculate trends from 10,000 records
   - Target: < 1000ms p95

5. **Audit Queries:**
   - Query 100,000 audit logs with filters
   - Target: < 500ms p95

6. **Connection Pool Saturation:**
   - Concurrent requests exceeding pool size
   - Verify graceful queuing and timeout behavior

**Tools:**
- Locust for load testing
- pytest-benchmark for micro-benchmarks
- PostgreSQL EXPLAIN ANALYZE for query optimization

### Test Coverage Goals

- Line coverage: > 90%
- Branch coverage: > 85%
- Property tests: 100 iterations minimum per property
- Integration tests: All API endpoints and middleware
- Error scenarios: All error paths tested

