# 🏗️ System Architecture Upgrade - Design Summary

## 📋 Tổng quan

Document này tóm tắt thiết kế kỹ thuật cho việc nâng cấp TikTok Automation Bot lên enterprise-grade architecture.

## 🎯 Kiến trúc tổng thể

### Clean Architecture - 3 Layers

```
┌─────────────────────────────────────────┐
│     Presentation Layer (FastAPI)       │
├─────────────────────────────────────────┤
│     Application Layer (Use Cases)      │
├─────────────────────────────────────────┤
│  Core Layer (Domain + Port Interfaces) │
├─────────────────────────────────────────┤
│  Infrastructure Layer (Adapters)       │
│  - PostgreSQL, Redis, RabbitMQ         │
│  - External APIs (OpenAI, TikTok, etc) │
└─────────────────────────────────────────┘
```

### Technology Stack

**Backend:**
- Python 3.11+ with async/await
- FastAPI for REST API
- SQLAlchemy 2.0 (async) for ORM
- Pydantic v2 for validation

**Data Storage:**
- PostgreSQL 15+ (primary database)
- Redis 7+ (caching + distributed locks)
- S3/MinIO (file storage)

**Message Queue:**
- RabbitMQ 3.12+ (message broker)
- Celery 5+ (task queue)

**Observability:**
- Structured logging (JSON format)
- Prometheus (metrics)
- OpenTelemetry (tracing)
- Grafana (dashboards)

**Infrastructure:**
- Docker + Docker Compose
- Kubernetes (optional for production)

## 💾 Database Design

### Core Tables

**videos** - Video metadata và processing status
**accounts** - TikTok accounts configuration
**tasks** - Background tasks tracking
**processing_logs** - Detailed operation logs
**metrics** - Time-series metrics data
**audit_logs** - Audit trail for compliance
**api_keys** - API authentication

### Indexes Strategy

- Primary keys: UUID v4
- Foreign keys với ON DELETE CASCADE
- Indexes trên: status, created_at, video_id
- Partial indexes cho active records

## 🔌 API Design

### REST Endpoints

```
POST   /api/v1/videos              # Submit video URL
GET    /api/v1/videos/{id}         # Get video status
GET    /api/v1/videos              # List videos
POST   /api/v1/batch               # Batch submit
GET    /api/v1/batch/{id}/status   # Batch status
POST   /api/v1/accounts            # Add account
GET    /api/v1/accounts            # List accounts
GET    /api/v1/tasks/{id}          # Task status
GET    /api/v1/metrics             # Prometheus metrics
GET    /health/live                # Liveness probe
GET    /health/ready               # Readiness probe
```

### Authentication

- API Key in header: `X-API-Key: <key>`
- Rate limiting: 100 req/min per key
- JWT tokens for admin dashboard

## 📨 Message Queue Design

### Task Types

1. **crawl_video** - Crawl video từ Douyin
2. **translate_caption** - Dịch caption bằng AI
3. **generate_tts** - Tạo voiceover
4. **process_video** - Edit video với FFmpeg
5. **upload_video** - Upload lên TikTok
6. **reply_comments** - Auto reply comments

### Queue Topology

```
┌──────────┐     ┌──────────┐     ┌──────────┐
│ High     │────▶│ RabbitMQ │────▶│ Worker 1 │
│ Priority │     │  Broker  │     └──────────┘
└──────────┘     │          │     ┌──────────┐
┌──────────┐     │          │────▶│ Worker 2 │
│ Normal   │────▶│          │     └──────────┘
│ Priority │     │          │     ┌──────────┐
└──────────┘     │          │────▶│ Worker N │
┌──────────┐     │          │     └──────────┘
│ Low      │────▶│          │
│ Priority │     └──────────┘
└──────────┘
```

### Retry Strategy

- Max retries: 3
- Backoff: exponential (2s, 4s, 8s)
- Dead letter queue cho failed tasks

## 🔍 Observability Design

### Structured Logging

```json
{
  "timestamp": "2026-05-06T10:00:00.000Z",
  "level": "INFO",
  "service": "video-processor",
  "correlation_id": "abc-123",
  "message": "Video processing started",
  "context": {
    "video_id": "123456",
    "duration": 120
  }
}
```

### Key Metrics

**Counters:**
- `videos_processed_total{status="success|failed"}`
- `api_requests_total{endpoint, method, status}`
- `tasks_completed_total{task_type, status}`

**Histograms:**
- `video_processing_duration_seconds`
- `api_response_time_seconds`
- `task_execution_duration_seconds`

**Gauges:**
- `active_workers`
- `queue_size{priority}`
- `database_connections{state="active|idle"}`

### Distributed Tracing

- Trace ID propagation qua headers
- Spans cho mỗi operation
- Export sang Jaeger/Tempo

## 🔒 Security Design

### Secrets Management

- Environment variables cho development
- AWS Secrets Manager / HashiCorp Vault cho production
- Rotation policy: 90 days

### Rate Limiting

- Token bucket algorithm
- Redis backend
- Per API key: 100 req/min
- Per IP: 1000 req/hour

### API Authentication

```python
# Request
GET /api/v1/videos
Headers:
  X-API-Key: sk_live_abc123...

# Response
200 OK
Headers:
  X-RateLimit-Limit: 100
  X-RateLimit-Remaining: 95
  X-RateLimit-Reset: 1683360000
```

## 🚀 Deployment Architecture

### Docker Compose (Development)

```yaml
services:
  api:
    image: tiktok-bot-api:latest
    ports: ["8000:8000"]
    depends_on: [postgres, redis, rabbitmq]
  
  worker:
    image: tiktok-bot-worker:latest
    replicas: 3
    depends_on: [postgres, redis, rabbitmq]
  
  postgres:
    image: postgres:15
    volumes: ["pgdata:/var/lib/postgresql/data"]
  
  redis:
    image: redis:7
  
  rabbitmq:
    image: rabbitmq:3-management
  
  prometheus:
    image: prom/prometheus
  
  grafana:
    image: grafana/grafana
```

### Kubernetes (Production)

- API: Deployment với 3 replicas + HPA
- Workers: Deployment với 5-20 replicas + HPA
- PostgreSQL: StatefulSet hoặc managed service (RDS)
- Redis: StatefulSet hoặc managed service (ElastiCache)
- RabbitMQ: StatefulSet hoặc managed service

## 📦 Component Interfaces

### Video Processing Service

```python
class IVideoProcessor(ABC):
    @abstractmethod
    async def process(
        self,
        input_path: str,
        voiceover_path: Optional[str],
        headline: Optional[str],
        options: ProcessingOptions
    ) -> ProcessedVideo:
        """Process video with filters and audio mixing"""
        pass
```

### Crawler Service

```python
class ICrawler(ABC):
    @abstractmethod
    async def get_video_metadata(self, url: str) -> VideoMetadata:
        """Fetch video metadata from Douyin"""
        pass
    
    @abstractmethod
    async def download_video(
        self,
        url: str,
        output_path: str
    ) -> str:
        """Download video without watermark"""
        pass
```

### Upload Service

```python
class IUploader(ABC):
    @abstractmethod
    async def upload(
        self,
        account: Account,
        video_path: str,
        caption: str,
        options: UploadOptions
    ) -> UploadResult:
        """Upload video to TikTok"""
        pass
```

## 🔄 Migration Strategy

### Phase 1: Parallel Run (Week 1-2)

1. Deploy new system alongside old system
2. Dual-write: Write to both JSON and PostgreSQL
3. Read from old system (JSON)
4. Validate data consistency

### Phase 2: Data Migration (Week 3)

1. Run migration script: JSON → PostgreSQL
2. Verify data integrity (checksums, counts)
3. Switch reads to PostgreSQL
4. Keep dual-write active

### Phase 3: Cutover (Week 4)

1. Stop dual-write
2. Decommission old system
3. Monitor for issues
4. Rollback plan ready

### Migration Script

```python
async def migrate_data():
    # Read from JSON
    with open('database.json') as f:
        old_data = json.load(f)
    
    # Batch insert to PostgreSQL
    async with db.transaction():
        for video in old_data['videos']:
            await video_repo.create(
                Video.from_dict(video)
            )
    
    # Verify
    old_count = len(old_data['videos'])
    new_count = await video_repo.count()
    assert old_count == new_count
```

## 📊 Performance Targets

- API response time: < 200ms (p95)
- Video processing: < 60s (p90)
- Throughput: 1000 videos/hour
- Uptime: 99.9%
- Database queries: < 50ms (p95)
- Cache hit rate: > 80%

## ✅ Success Criteria

- [ ] All 30 requirements implemented
- [ ] 80%+ test coverage
- [ ] Zero-downtime migration completed
- [ ] Performance targets met
- [ ] Security audit passed
- [ ] Documentation complete
- [ ] Team trained on new system

---

**Next Steps:** Review design → Create implementation tasks → Begin development
