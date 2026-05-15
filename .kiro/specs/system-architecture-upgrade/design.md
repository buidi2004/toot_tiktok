# Design Document: System Architecture Upgrade

## Overview

This document describes the technical design for upgrading the TikTok Automation Bot from a monolithic architecture to a clean, scalable, enterprise-grade system. The design implements all 30 requirements defined in requirements.md, focusing on clean architecture, async operations, proper database, message queue, comprehensive observability, and high availability.

## High-Level Architecture

### Clean Architecture Layers

```mermaid
graph TB
    subgraph "Presentation Layer"
        API[FastAPI REST API]
        CLI[CLI Interface]
    end
    
    subgraph "Application Layer"
        UC1[Video Processing Use Case]
        UC2[Batch Processing Use Case]
        UC3[Account Management Use Case]
        UC4[Analytics Use Case]
    end
    
    subgraph "Core Layer - Domain"
        E1[Video Entity]
        E2[Account Entity]
        E3[Task Entity]
        VS[Video Service]
        AS[Account Service]
        TS[Task Service]
    end
    
    subgraph "Core Layer - Ports"
        P1[IVideoRepository]
        P2[IAccountRepository]
        P3[ITaskRepository]
        P4[ICrawler]
        P5[IVideoEditor]
        P6[IUploader]
        P7[IAIService]
        P8[ITTSService]
        P9[ICache]
        P10[IMessageQueue]
    end

    
    subgraph "Infrastructure Layer - Adapters"
        DB[(PostgreSQL)]
        REDIS[(Redis Cache)]
        MQ[RabbitMQ]
        CRAWLER[Douyin Crawler]
        EDITOR[FFmpeg Editor]
        BOT[Playwright Bot]
        AI[OpenAI API]
        TTS[Edge-TTS]
    end
    
    API --> UC1
    API --> UC2
    CLI --> UC1
    
    UC1 --> VS
    UC1 --> TS
    UC2 --> VS
    
    VS --> P1
    VS --> P4
    VS --> P5
    VS --> P6
    VS --> P7
    VS --> P8
    
    P1 --> DB
    P4 --> CRAWLER
    P5 --> EDITOR
    P6 --> BOT
    P7 --> AI
    P8 --> TTS
    P9 --> REDIS
    P10 --> MQ
```

### System Context Diagram

```mermaid
graph LR
    USER[User/API Client]
    ADMIN[Admin Dashboard]
    
    subgraph "TikTok Automation System"
        API_GW[API Gateway]
        WORKER[Background Workers]
        DB[(Database)]
        CACHE[(Cache)]
        QUEUE[Message Queue]
    end
    
    DOUYIN[Douyin Platform]
    TIKTOK[TikTok Platform]
    OPENAI[OpenAI API]
    TELEGRAM[Telegram Bot]
    ADSPOWER[AdsPower API]
    
    USER --> API_GW
    ADMIN --> API_GW
    API_GW --> QUEUE
    QUEUE --> WORKER
    WORKER --> DB
    WORKER --> CACHE
    WORKER --> DOUYIN
    WORKER --> TIKTOK
    WORKER --> OPENAI
    WORKER --> TELEGRAM
    WORKER --> ADSPOWER
```


## Database Design

### PostgreSQL Schema

```sql
-- Videos table
CREATE TABLE videos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    video_id VARCHAR(255) UNIQUE NOT NULL,
    source_url TEXT NOT NULL,
    title VARCHAR(500),
    original_caption TEXT,
    translated_caption TEXT,
    headline VARCHAR(100),
    duration_seconds INTEGER,
    file_size_bytes BIGINT,
    raw_file_path TEXT,
    processed_file_path TEXT,
    status VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_video_id (video_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);

-- Accounts table
CREATE TABLE accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) UNIQUE NOT NULL,
    profile_id VARCHAR(255) NOT NULL,
    platform VARCHAR(50) NOT NULL,
    proxy_url TEXT,
    status VARCHAR(50) NOT NULL,
    daily_upload_count INTEGER DEFAULT 0,
    last_upload_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_status (status)
);

-- Tasks table
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_type VARCHAR(50) NOT NULL,
    video_id UUID REFERENCES videos(id),
    account_id UUID REFERENCES accounts(id),
    status VARCHAR(50) NOT NULL,
    priority INTEGER DEFAULT 0,
    progress_percent INTEGER DEFAULT 0,
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_task_type (task_type),
    INDEX idx_created_at (created_at)
);


-- Processing logs table
CREATE TABLE processing_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID REFERENCES tasks(id),
    level VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    context JSONB,
    correlation_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_task_id (task_id),
    INDEX idx_level (level),
    INDEX idx_correlation_id (correlation_id),
    INDEX idx_created_at (created_at)
);

-- Metrics table
CREATE TABLE metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    metric_name VARCHAR(255) NOT NULL,
    metric_type VARCHAR(50) NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    labels JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_metric_name (metric_name),
    INDEX idx_timestamp (timestamp)
);

-- Audit logs table
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(255),
    api_key_id VARCHAR(255),
    action VARCHAR(255) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id VARCHAR(255),
    old_value JSONB,
    new_value JSONB,
    ip_address INET,
    signature VARCHAR(512),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_action (action),
    INDEX idx_resource_type (resource_type),
    INDEX idx_created_at (created_at)
);

-- API keys table
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    key_hash VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    rate_limit_per_minute INTEGER DEFAULT 100,
    expires_at TIMESTAMP,
    revoked BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_key_hash (key_hash)
);
```


### Redis Cache Structure

```yaml
# Translation cache
translation:{hash_of_original_text}:
  value: "translated text with hashtags"
  ttl: 604800  # 7 days

# Video metadata cache
video:{video_id}:
  value: {
    "title": "...",
    "caption": "...",
    "duration": 120,
    "no_watermark_url": "..."
  }
  ttl: 86400  # 24 hours

# Rate limiting
rate_limit:{resource}:{identifier}:
  value: current_count
  ttl: 60  # 1 minute

# Distributed locks
lock:video:{video_id}:
  value: worker_id
  ttl: 300  # 5 minutes

# Circuit breaker state
circuit:{service_name}:
  value: {
    "state": "open|closed|half_open",
    "failure_count": 5,
    "last_failure": "2026-05-06T10:00:00Z"
  }
  ttl: 3600  # 1 hour
```

## Component Design

### Core Layer - Domain Entities

```python
# core/domain/entities.py
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

class VideoStatus(Enum):
    PENDING = "pending"
    CRAWLING = "crawling"
    PROCESSING = "processing"
    UPLOADING = "uploading"
    PUBLISHED = "published"
    FAILED = "failed"

@dataclass
class Video:
    id: UUID
    video_id: str
    source_url: str
    title: Optional[str]
    original_caption: Optional[str]
    translated_caption: Optional[str]
    headline: Optional[str]
    duration_seconds: Optional[int]
    file_size_bytes: Optional[int]
    raw_file_path: Optional[str]
    processed_file_path: Optional[str]
    status: VideoStatus
    created_at: datetime
    updated_at: datetime


class TaskStatus(Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class Task:
    id: UUID
    task_type: str
    video_id: Optional[UUID]
    account_id: Optional[UUID]
    status: TaskStatus
    priority: int
    progress_percent: int
    retry_count: int
    max_retries: int
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

@dataclass
class Account:
    id: UUID
    name: str
    profile_id: str
    platform: str
    proxy_url: Optional[str]
    status: str
    daily_upload_count: int
    last_upload_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
```

### Core Layer - Port Interfaces

```python
# core/ports/repositories.py
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from core.domain.entities import Video, Task, Account

class IVideoRepository(ABC):
    @abstractmethod
    async def create(self, video: Video) -> Video:
        pass
    
    @abstractmethod
    async def get_by_id(self, video_id: UUID) -> Optional[Video]:
        pass
    
    @abstractmethod
    async def get_by_video_id(self, video_id: str) -> Optional[Video]:
        pass
    
    @abstractmethod
    async def update(self, video: Video) -> Video:
        pass
    
    @abstractmethod
    async def list_by_status(self, status: str, limit: int) -> List[Video]:
        pass


class ITaskRepository(ABC):
    @abstractmethod
    async def create(self, task: Task) -> Task:
        pass
    
    @abstractmethod
    async def update(self, task: Task) -> Task:
        pass
    
    @abstractmethod
    async def get_by_id(self, task_id: UUID) -> Optional[Task]:
        pass

# core/ports/services.py
class ICrawler(ABC):
    @abstractmethod
    async def get_video_metadata(self, url: str) -> dict:
        pass
    
    @abstractmethod
    async def download_video(self, url: str, output_path: str) -> str:
        pass

class IVideoEditor(ABC):
    @abstractmethod
    async def process_video(
        self,
        input_path: str,
        voiceover_path: Optional[str],
        headline: Optional[str],
        options: dict
    ) -> str:
        pass

class IUploader(ABC):
    @abstractmethod
    async def upload_video(
        self,
        account_id: str,
        video_path: str,
        caption: str
    ) -> bool:
        pass

class IAIService(ABC):
    @abstractmethod
    async def translate_caption(self, text: str) -> str:
        pass

class ITTSService(ABC):
    @abstractmethod
    async def generate_speech(self, text: str, output_path: str) -> str:
        pass

class ICache(ABC):
    @abstractmethod
    async def get(self, key: str) -> Optional[str]:
        pass
    
    @abstractmethod
    async def set(self, key: str, value: str, ttl: int) -> bool:
        pass

class IMessageQueue(ABC):
    @abstractmethod
    async def enqueue(self, task_type: str, payload: dict, priority: int) -> str:
        pass
```

## API Design

### REST API Specification

```yaml
openapi: 3.0.0
info:
  title: TikTok Automation Bot API
  version: 1.0.0
  description: Enterprise-grade TikTok automation system

servers:
  - url: https://api.tiktokbot.com/api/v1
    description: Production
  - url: http://localhost:8000/api/v1
    description: Development

security:
  - ApiKeyAuth: []

paths:
  /videos:
    post:
      summary: Submit video URL for processing
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                url:
                  type: string
                  example: "https://v.douyin.com/abc123/"
                account_id:
                  type: string
                  format: uuid
                priority:
                  type: integer
                  enum: [0, 1, 2]
                  default: 1
      responses:
        '201':
          description: Video submitted successfully
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/VideoResponse'
        '400':
          $ref: '#/components/responses/BadRequest'
        '401':
          $ref: '#/components/responses/Unauthorized'
        '429':
          $ref: '#/components/responses/RateLimitExceeded'
    
    get:
      summary: List videos
      parameters:
        - name: status
          in: query
          schema:
            type: string
            enum: [pending, processing, published, failed]
        - name: limit
          in: query
          schema:
            type: integer
            default: 20
        - name: offset
          in: query
          schema:
            type: integer
            default: 0
      responses:
        '200':
          description: List of videos
          content:
            application/json:
              schema:
                type: object
                properties:
                  items:
                    type: array
                    items:
                      $ref: '#/components/schemas/VideoResponse'
                  total:
                    type: integer
                  limit:
                    type: integer
                  offset:
                    type: integer

  /videos/{id}:
    get:
      summary: Get video details
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: string
            format: uuid
      responses:
        '200':
          description: Video details
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/VideoResponse'
        '404':
          $ref: '#/components/responses/NotFound'

  /batch:
    post:
      summary: Submit batch of videos
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                urls:
                  type: array
                  items:
                    type: string
                  maxItems: 100
                account_id:
                  type: string
                  format: uuid
                delay_minutes:
                  type: integer
                  default: 0
      responses:
        '201':
          description: Batch created
          content:
            application/json:
              schema:
                type: object
                properties:
                  batch_id:
                    type: string
                    format: uuid
                  total_count:
                    type: integer
                  estimated_completion:
                    type: string
                    format: date-time

  /health/live:
    get:
      summary: Liveness probe
      security: []
      responses:
        '200':
          description: Service is alive

  /health/ready:
    get:
      summary: Readiness probe
      security: []
      responses:
        '200':
          description: Service is ready
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    enum: [healthy, degraded]
                  checks:
                    type: object
                    properties:
                      database:
                        type: string
                        enum: [ok, error]
                      redis:
                        type: string
                        enum: [ok, error]
                      rabbitmq:
                        type: string
                        enum: [ok, error]
        '503':
          description: Service not ready

  /metrics:
    get:
      summary: Prometheus metrics
      security: []
      responses:
        '200':
          description: Metrics in Prometheus format
          content:
            text/plain:
              schema:
                type: string

components:
  securitySchemes:
    ApiKeyAuth:
      type: apiKey
      in: header
      name: X-API-Key
  
  schemas:
    VideoResponse:
      type: object
      properties:
        id:
          type: string
          format: uuid
        video_id:
          type: string
        source_url:
          type: string
        status:
          type: string
          enum: [pending, crawling, processing, uploading, published, failed]
        title:
          type: string
        translated_caption:
          type: string
        created_at:
          type: string
          format: date-time
        updated_at:
          type: string
          format: date-time
  
  responses:
    BadRequest:
      description: Invalid request
      content:
        application/json:
          schema:
            type: object
            properties:
              error:
                type: string
              details:
                type: array
                items:
                  type: object
    
    Unauthorized:
      description: Authentication required
      content:
        application/json:
          schema:
            type: object
            properties:
              error:
                type: string
                example: "Invalid or missing API key"
    
    RateLimitExceeded:
      description: Rate limit exceeded
      headers:
        X-RateLimit-Limit:
          schema:
            type: integer
        X-RateLimit-Remaining:
          schema:
            type: integer
        X-RateLimit-Reset:
          schema:
            type: integer
      content:
        application/json:
          schema:
            type: object
            properties:
              error:
                type: string
                example: "Rate limit exceeded"
    
    NotFound:
      description: Resource not found
      content:
        application/json:
          schema:
            type: object
            properties:
              error:
                type: string
```

## Message Queue Design

### Celery Task Definitions

```python
# tasks/video_tasks.py
from celery import Task
from typing import Dict, Any

class BaseTask(Task):
    autoretry_for = (Exception,)
    retry_kwargs = {'max_retries': 3}
    retry_backoff = True
    retry_backoff_max = 600
    retry_jitter = True

@celery_app.task(base=BaseTask, bind=True)
async def crawl_video_task(self, video_id: str, url: str) -> Dict[str, Any]:
    """Crawl video from Douyin"""
    crawler = get_crawler()
    metadata = await crawler.get_video_metadata(url)
    file_path = await crawler.download_video(
        metadata['no_watermark_url'],
        f"data/raw/{video_id}.mp4"
    )
    return {
        "video_id": video_id,
        "metadata": metadata,
        "file_path": file_path
    }

@celery_app.task(base=BaseTask, bind=True)
async def translate_caption_task(self, video_id: str, text: str) -> str:
    """Translate caption using AI"""
    ai_service = get_ai_service()
    translated = await ai_service.translate_caption(text)
    return translated

@celery_app.task(base=BaseTask, bind=True)
async def generate_tts_task(self, video_id: str, text: str) -> str:
    """Generate TTS voiceover"""
    tts_service = get_tts_service()
    output_path = f"data/temp/tts_{video_id}.mp3"
    await tts_service.generate_speech(text, output_path)
    return output_path

@celery_app.task(base=BaseTask, bind=True)
async def process_video_task(
    self,
    video_id: str,
    input_path: str,
    voiceover_path: str,
    headline: str
) -> str:
    """Process video with FFmpeg"""
    editor = get_video_editor()
    output_path = await editor.process_video(
        input_path,
        voiceover_path,
        headline,
        options={"add_border": True, "change_speed": False}
    )
    return output_path

@celery_app.task(base=BaseTask, bind=True)
async def upload_video_task(
    self,
    video_id: str,
    account_id: str,
    video_path: str,
    caption: str
) -> bool:
    """Upload video to TikTok"""
    uploader = get_uploader()
    success = await uploader.upload_video(
        account_id,
        video_path,
        caption
    )
    return success
```

### Task Workflow

```python
# workflows/video_workflow.py
from celery import chain, group

def process_video_workflow(video_id: str, url: str, account_id: str):
    """Complete video processing workflow"""
    workflow = chain(
        # Step 1: Crawl video
        crawl_video_task.s(video_id, url),
        
        # Step 2: Parallel AI processing
        group(
            translate_caption_task.s(video_id),
            generate_tts_task.s(video_id)
        ),
        
        # Step 3: Process video
        process_video_task.s(video_id),
        
        # Step 4: Upload
        upload_video_task.s(video_id, account_id)
    )
    
    return workflow.apply_async()
```

## Observability Implementation

### Structured Logger

```python
# infrastructure/logging/structured_logger.py
import json
import logging
from datetime import datetime
from typing import Any, Dict
from contextvars import ContextVar

correlation_id_var: ContextVar[str] = ContextVar('correlation_id', default='')

class StructuredLogger:
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.logger = logging.getLogger(service_name)
    
    def _format_log(
        self,
        level: str,
        message: str,
        context: Dict[str, Any]
    ) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "service": self.service_name,
            "correlation_id": correlation_id_var.get(),
            "message": message,
            "context": context
        }
        return json.dumps(log_entry)
    
    def info(self, message: str, **context):
        self.logger.info(self._format_log("INFO", message, context))
    
    def error(self, message: str, exc_info=None, **context):
        if exc_info:
            context["exception"] = {
                "type": type(exc_info).__name__,
                "message": str(exc_info),
                "traceback": traceback.format_exc()
            }
        self.logger.error(self._format_log("ERROR", message, context))
```

### Metrics Collector

```python
# infrastructure/metrics/collector.py
from prometheus_client import Counter, Histogram, Gauge

# Counters
videos_processed_total = Counter(
    'videos_processed_total',
    'Total videos processed',
    ['status']
)

api_requests_total = Counter(
    'api_requests_total',
    'Total API requests',
    ['endpoint', 'method', 'status']
)

# Histograms
video_processing_duration = Histogram(
    'video_processing_duration_seconds',
    'Video processing duration',
    buckets=[10, 30, 60, 120, 300, 600]
)

api_response_time = Histogram(
    'api_response_time_seconds',
    'API response time',
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 5.0]
)

# Gauges
active_workers = Gauge(
    'active_workers',
    'Number of active workers'
)

queue_size = Gauge(
    'queue_size',
    'Number of tasks in queue',
    ['priority']
)

database_connections = Gauge(
    'database_connections',
    'Number of database connections',
    ['state']
)
```

### Distributed Tracer

```python
# infrastructure/tracing/tracer.py
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

def setup_tracing(service_name: str, otlp_endpoint: str):
    provider = TracerProvider()
    processor = BatchSpanProcessor(
        OTLPSpanExporter(endpoint=otlp_endpoint)
    )
    provider.add_span_processor(processor)
    trace.set_tracer_provider(provider)
    
    return trace.get_tracer(service_name)

# Usage
tracer = setup_tracing("video-processor", "http://jaeger:4317")

@tracer.start_as_current_span("process_video")
async def process_video(video_id: str):
    span = trace.get_current_span()
    span.set_attribute("video_id", video_id)
    
    # Processing logic
    result = await do_processing()
    
    span.set_attribute("output_size", len(result))
    return result
```

## Security Implementation

### Secrets Manager

```python
# infrastructure/security/secrets_manager.py
import os
from typing import Optional
import boto3
from botocore.exceptions import ClientError

class SecretsManager:
    def __init__(self, use_aws: bool = False):
        self.use_aws = use_aws
        if use_aws:
            self.client = boto3.client('secretsmanager')
    
    def get_secret(self, key: str) -> Optional[str]:
        if self.use_aws:
            try:
                response = self.client.get_secret_value(SecretId=key)
                return response['SecretString']
            except ClientError as e:
                raise Exception(f"Failed to get secret {key}: {e}")
        else:
            value = os.getenv(key)
            if not value:
                raise Exception(f"Secret {key} not found in environment")
            return value
    
    def validate_required_secrets(self, required: list[str]):
        missing = []
        for key in required:
            try:
                self.get_secret(key)
            except Exception:
                missing.append(key)
        
        if missing:
            raise Exception(f"Missing required secrets: {', '.join(missing)}")
```

### Rate Limiter

```python
# infrastructure/security/rate_limiter.py
import time
from typing import Optional
import redis.asyncio as redis

class RateLimiter:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def check_rate_limit(
        self,
        key: str,
        limit: int,
        window_seconds: int
    ) -> tuple[bool, int]:
        """
        Check if rate limit is exceeded
        Returns: (allowed, remaining)
        """
        current = int(time.time())
        window_start = current - window_seconds
        
        # Remove old entries
        await self.redis.zremrangebyscore(key, 0, window_start)
        
        # Count requests in current window
        count = await self.redis.zcard(key)
        
        if count >= limit:
            return False, 0
        
        # Add current request
        await self.redis.zadd(key, {str(current): current})
        await self.redis.expire(key, window_seconds)
        
        remaining = limit - count - 1
        return True, remaining
```

## Deployment Configuration

### Docker Compose

```yaml
version: '3.8'

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile.api
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/tiktokbot
      - REDIS_URL=redis://redis:6379/0
      - RABBITMQ_URL=amqp://user:pass@rabbitmq:5672/
      - OTLP_ENDPOINT=http://jaeger:4317
    depends_on:
      - postgres
      - redis
      - rabbitmq
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health/ready"]
      interval: 30s
      timeout: 10s
      retries: 3
  
  worker:
    build:
      context: .
      dockerfile: Dockerfile.worker
    deploy:
      replicas: 3
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/tiktokbot
      - REDIS_URL=redis://redis:6379/0
      - RABBITMQ_URL=amqp://user:pass@rabbitmq:5672/
    depends_on:
      - postgres
      - redis
      - rabbitmq
  
  postgres:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=tiktokbot
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"
  
  redis:
    image: redis:7
    ports:
      - "6379:6379"
    volumes:
      - redisdata:/data
  
  rabbitmq:
    image: rabbitmq:3-management
    environment:
      - RABBITMQ_DEFAULT_USER=user
      - RABBITMQ_DEFAULT_PASS=pass
    ports:
      - "5672:5672"
      - "15672:15672"
    volumes:
      - rabbitmqdata:/var/lib/rabbitmq
  
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheusdata:/prometheus
  
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafanadata:/var/lib/grafana
      - ./grafana/dashboards:/etc/grafana/provisioning/dashboards
  
  jaeger:
    image: jaegertracing/all-in-one:latest
    ports:
      - "16686:16686"
      - "4317:4317"

volumes:
  pgdata:
  redisdata:
  rabbitmqdata:
  prometheusdata:
  grafanadata:
```

### Configuration File

```yaml
# config/production.yaml
app:
  name: "tiktok-automation-bot"
  version: "2.0.0"
  environment: "production"
  debug: false

database:
  url: "${DATABASE_URL}"
  pool_size: 20
  max_overflow: 10
  pool_timeout: 30
  pool_recycle: 3600

redis:
  url: "${REDIS_URL}"
  max_connections: 50
  socket_timeout: 5
  socket_connect_timeout: 5

rabbitmq:
  url: "${RABBITMQ_URL}"
  prefetch_count: 10
  task_acks_late: true

logging:
  level: "INFO"
  format: "json"
  rotation:
    max_bytes: 104857600  # 100MB
    backup_count: 30

metrics:
  enabled: true
  port: 9090
  path: "/metrics"

tracing:
  enabled: true
  otlp_endpoint: "${OTLP_ENDPOINT}"
  sample_rate: 0.1

security:
  api_key_header: "X-API-Key"
  rate_limit:
    per_key: 100
    per_ip: 1000
    window_seconds: 60

video_processing:
  max_workers: 4
  ffmpeg_preset: "faster"
  hardware_acceleration: true
  output_format: "mp4"
  output_codec: "h264"

external_services:
  openai:
    api_key: "${OPENAI_API_KEY}"
    model: "gpt-4o"
    max_tokens: 200
    timeout: 30
  
  adspower:
    api_url: "http://local.adspower.net:50325"
    timeout: 60
  
  telegram:
    bot_token: "${TELEGRAM_BOT_TOKEN}"
    chat_id: "${TELEGRAM_CHAT_ID}"
```

## Migration Plan

### Phase 1: Infrastructure Setup (Week 1)

1. **Day 1-2**: Setup PostgreSQL, Redis, RabbitMQ
2. **Day 3-4**: Deploy new API and workers (read-only mode)
3. **Day 5-7**: Setup monitoring (Prometheus, Grafana, Jaeger)

### Phase 2: Dual-Write Mode (Week 2)

1. **Day 1-3**: Implement dual-write logic
2. **Day 4-5**: Deploy dual-write to production
3. **Day 6-7**: Monitor and validate data consistency

### Phase 3: Data Migration (Week 3)

1. **Day 1-2**: Run migration script (JSON → PostgreSQL)
2. **Day 3-4**: Verify data integrity
3. **Day 5**: Switch reads to PostgreSQL
4. **Day 6-7**: Monitor performance and fix issues

### Phase 4: Cutover (Week 4)

1. **Day 1-2**: Stop dual-write
2. **Day 3**: Decommission old system
3. **Day 4-7**: Monitor and optimize

### Rollback Plan

If issues occur:
1. Switch reads back to JSON file
2. Stop new system
3. Restart old system
4. Investigate and fix issues
5. Retry migration

## Success Metrics

### Performance Metrics

- API response time < 200ms (p95)
- Video processing < 60s (p90)
- Throughput: 1000 videos/hour
- Database query time < 50ms (p95)
- Cache hit rate > 80%

### Reliability Metrics

- Uptime: 99.9%
- Error rate < 1%
- Task success rate > 95%
- Zero data loss

### Quality Metrics

- Test coverage > 80%
- Code review approval rate > 95%
- Security vulnerabilities: 0 critical, < 5 high
- Documentation completeness: 100%

## Conclusion

This design provides a comprehensive blueprint for upgrading the TikTok Automation Bot to an enterprise-grade system. The clean architecture ensures maintainability, the async operations improve performance, the proper database provides reliability, and the comprehensive observability enables effective monitoring and debugging.

The phased migration strategy minimizes risk and allows for rollback if issues occur. The success metrics provide clear targets for measuring the effectiveness of the upgrade.

Next step: Create detailed implementation tasks in tasks.md.
