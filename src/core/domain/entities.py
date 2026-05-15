from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

class VideoStatus(str, Enum):
    PENDING = "pending"
    CRAWLING = "crawling"
    PROCESSING = "processing"
    UPLOADING = "uploading"
    PUBLISHED = "published"
    FAILED = "failed"

@dataclass
class Video:
    video_id: str
    source_url: str
    id: UUID = field(default_factory=uuid4)
    title: Optional[str] = None
    original_caption: Optional[str] = None
    translated_caption: Optional[str] = None
    headline: Optional[str] = None
    duration_seconds: Optional[int] = None
    file_size_bytes: Optional[int] = None
    raw_file_path: Optional[str] = None
    processed_file_path: Optional[str] = None
    status: VideoStatus = VideoStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

class TaskStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class Task:
    task_type: str
    id: UUID = field(default_factory=uuid4)
    video_id: Optional[UUID] = None
    account_id: Optional[UUID] = None
    batch_id: Optional[UUID] = None
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 0
    progress_percent: int = 0
    retry_count: int = 0
    max_retries: int = 3
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

@dataclass
class Account:
    name: str
    profile_id: str
    platform: str
    id: UUID = field(default_factory=uuid4)
    proxy_url: Optional[str] = None
    status: str = "active"
    daily_upload_count: int = 0
    last_upload_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AuditLog:
    action: str
    resource_type: str
    id: UUID = field(default_factory=uuid4)
    user_id: Optional[str] = None
    api_key_id: Optional[str] = None
    resource_id: Optional[str] = None
    old_value: Optional[Dict[str, Any]] = None
    new_value: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    signature: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ApiKey:
    key_hash: str
    name: str
    id: UUID = field(default_factory=uuid4)
    rate_limit_per_minute: int = 100
    expires_at: Optional[datetime] = None
    revoked: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
