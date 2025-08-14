from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any
from decimal import Decimal
from enum import Enum


# Enums for various statuses and types
class ResumeStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class ResumeSource(str, Enum):
    MANUAL = "manual"
    LINKEDIN = "linkedin"
    PDF_UPLOAD = "pdf_upload"
    WORD_UPLOAD = "word_upload"


class JobApplicationStatus(str, Enum):
    NOT_APPLIED = "not_applied"
    APPLIED = "applied"
    INTERVIEW = "interview"
    REJECTED = "rejected"
    OFFER = "offer"


class OptimizationStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class OutputFormat(str, Enum):
    PDF = "pdf"
    WORD = "word"
    ATS_TEXT = "ats_text"
    JSON = "json"


# Persistent models (stored in database)
class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    full_name: str = Field(max_length=200)
    is_active: bool = Field(default=True)
    linkedin_profile_url: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    resumes: List["Resume"] = Relationship(back_populates="user")
    job_postings: List["JobPosting"] = Relationship(back_populates="user")
    optimizations: List["OptimizationAnalysis"] = Relationship(back_populates="user")


class Resume(SQLModel, table=True):
    __tablename__ = "resumes"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    status: ResumeStatus = Field(default=ResumeStatus.DRAFT)
    source: ResumeSource = Field(default=ResumeSource.MANUAL)
    is_master_template: bool = Field(default=False)

    # Content fields
    personal_info: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    summary: Optional[str] = Field(default=None, max_length=2000)
    experience: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    education: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    skills: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    certifications: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    projects: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    additional_sections: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Metadata
    raw_content: Optional[str] = Field(default=None)  # Original imported content
    file_path: Optional[str] = Field(default=None, max_length=500)  # Path to uploaded file
    linkedin_data: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))

    user_id: int = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="resumes")
    optimizations: List["OptimizationAnalysis"] = Relationship(back_populates="resume")
    tailored_versions: List["TailoredResume"] = Relationship(back_populates="base_resume")


class JobPosting(SQLModel, table=True):
    __tablename__ = "job_postings"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=300)
    company: str = Field(max_length=200)
    location: Optional[str] = Field(default=None, max_length=200)
    job_url: Optional[str] = Field(default=None, max_length=1000)

    # Job content
    description: str = Field(max_length=10000)
    requirements: Optional[str] = Field(default=None, max_length=5000)
    responsibilities: Optional[str] = Field(default=None, max_length=5000)
    salary_range: Optional[str] = Field(default=None, max_length=100)

    # Application tracking
    application_status: JobApplicationStatus = Field(default=JobApplicationStatus.NOT_APPLIED)
    application_date: Optional[datetime] = Field(default=None)
    notes: Optional[str] = Field(default=None, max_length=2000)

    # AI-extracted data
    key_skills: List[str] = Field(default=[], sa_column=Column(JSON))
    keywords: List[str] = Field(default=[], sa_column=Column(JSON))
    experience_level: Optional[str] = Field(default=None, max_length=50)

    user_id: int = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="job_postings")
    tailored_resumes: List["TailoredResume"] = Relationship(back_populates="job_posting")
    optimizations: List["OptimizationAnalysis"] = Relationship(back_populates="job_posting")


class TailoredResume(SQLModel, table=True):
    __tablename__ = "tailored_resumes"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=300)  # Usually job title + company

    # Tailored content (similar to Resume but job-specific)
    personal_info: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    summary: Optional[str] = Field(default=None, max_length=2000)
    experience: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    education: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    skills: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    certifications: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    projects: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    additional_sections: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # AI tailoring metadata
    tailoring_notes: Optional[str] = Field(default=None, max_length=2000)
    changes_made: List[str] = Field(default=[], sa_column=Column(JSON))
    match_score: Optional[Decimal] = Field(default=None, max_digits=5, decimal_places=2)

    base_resume_id: int = Field(foreign_key="resumes.id")
    job_posting_id: int = Field(foreign_key="job_postings.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    base_resume: Resume = Relationship(back_populates="tailored_versions")
    job_posting: JobPosting = Relationship(back_populates="tailored_resumes")
    outputs: List["ResumeOutput"] = Relationship(back_populates="tailored_resume")


class OptimizationAnalysis(SQLModel, table=True):
    __tablename__ = "optimization_analyses"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    status: OptimizationStatus = Field(default=OptimizationStatus.PENDING)

    # AI Analysis Results
    overall_score: Optional[Decimal] = Field(default=None, max_digits=5, decimal_places=2)
    content_score: Optional[Decimal] = Field(default=None, max_digits=5, decimal_places=2)
    format_score: Optional[Decimal] = Field(default=None, max_digits=5, decimal_places=2)
    keyword_score: Optional[Decimal] = Field(default=None, max_digits=5, decimal_places=2)

    # Detailed feedback
    strengths: List[str] = Field(default=[], sa_column=Column(JSON))
    improvement_suggestions: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    missing_keywords: List[str] = Field(default=[], sa_column=Column(JSON))
    recommended_skills: List[str] = Field(default=[], sa_column=Column(JSON))

    # AI service metadata
    ai_model_version: Optional[str] = Field(default=None, max_length=50)
    processing_time_seconds: Optional[int] = Field(default=None)
    error_message: Optional[str] = Field(default=None, max_length=1000)

    # Analysis context
    analysis_type: str = Field(max_length=50)  # "general", "job_specific"
    prompt_version: Optional[str] = Field(default=None, max_length=20)

    user_id: int = Field(foreign_key="users.id")
    resume_id: Optional[int] = Field(default=None, foreign_key="resumes.id")
    job_posting_id: Optional[int] = Field(default=None, foreign_key="job_postings.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)

    # Relationships
    user: User = Relationship(back_populates="optimizations")
    resume: Optional[Resume] = Relationship(back_populates="optimizations")
    job_posting: Optional[JobPosting] = Relationship(back_populates="optimizations")


class ResumeOutput(SQLModel, table=True):
    __tablename__ = "resume_outputs"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    format: OutputFormat
    file_name: str = Field(max_length=300)
    file_path: str = Field(max_length=500)
    file_size_bytes: Optional[int] = Field(default=None)

    # Output metadata
    generation_settings: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    template_used: Optional[str] = Field(default=None, max_length=100)
    is_ats_optimized: bool = Field(default=False)

    tailored_resume_id: int = Field(foreign_key="tailored_resumes.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    tailored_resume: TailoredResume = Relationship(back_populates="outputs")


class BatchProcessingJob(SQLModel, table=True):
    __tablename__ = "batch_processing_jobs"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    job_type: str = Field(max_length=50)  # "optimization", "tailoring", "output_generation"
    status: str = Field(max_length=20, default="pending")  # pending, processing, completed, failed

    # Job configuration
    input_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    settings: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Progress tracking
    total_items: int = Field(default=0)
    processed_items: int = Field(default=0)
    failed_items: int = Field(default=0)

    # Results
    results: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    error_messages: List[str] = Field(default=[], sa_column=Column(JSON))

    user_id: int = Field(foreign_key="users.id")
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Non-persistent schemas (for validation, forms, API requests/responses)
class UserCreate(SQLModel, table=False):
    email: str = Field(max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    full_name: str = Field(max_length=200)
    linkedin_profile_url: Optional[str] = Field(default=None, max_length=500)


class UserUpdate(SQLModel, table=False):
    full_name: Optional[str] = Field(default=None, max_length=200)
    linkedin_profile_url: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = Field(default=None)


class ResumeCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    source: ResumeSource = Field(default=ResumeSource.MANUAL)
    is_master_template: bool = Field(default=False)
    personal_info: Dict[str, Any] = Field(default={})
    summary: Optional[str] = Field(default=None, max_length=2000)
    experience: List[Dict[str, Any]] = Field(default=[])
    education: List[Dict[str, Any]] = Field(default=[])
    skills: List[Dict[str, Any]] = Field(default=[])
    certifications: List[Dict[str, Any]] = Field(default=[])
    projects: List[Dict[str, Any]] = Field(default=[])
    additional_sections: Dict[str, Any] = Field(default={})
    user_id: int


class ResumeUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=200)
    status: Optional[ResumeStatus] = Field(default=None)
    is_master_template: Optional[bool] = Field(default=None)
    personal_info: Optional[Dict[str, Any]] = Field(default=None)
    summary: Optional[str] = Field(default=None, max_length=2000)
    experience: Optional[List[Dict[str, Any]]] = Field(default=None)
    education: Optional[List[Dict[str, Any]]] = Field(default=None)
    skills: Optional[List[Dict[str, Any]]] = Field(default=None)
    certifications: Optional[List[Dict[str, Any]]] = Field(default=None)
    projects: Optional[List[Dict[str, Any]]] = Field(default=None)
    additional_sections: Optional[Dict[str, Any]] = Field(default=None)


class JobPostingCreate(SQLModel, table=False):
    title: str = Field(max_length=300)
    company: str = Field(max_length=200)
    location: Optional[str] = Field(default=None, max_length=200)
    job_url: Optional[str] = Field(default=None, max_length=1000)
    description: str = Field(max_length=10000)
    requirements: Optional[str] = Field(default=None, max_length=5000)
    responsibilities: Optional[str] = Field(default=None, max_length=5000)
    salary_range: Optional[str] = Field(default=None, max_length=100)
    user_id: int


class JobPostingUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=300)
    company: Optional[str] = Field(default=None, max_length=200)
    location: Optional[str] = Field(default=None, max_length=200)
    job_url: Optional[str] = Field(default=None, max_length=1000)
    description: Optional[str] = Field(default=None, max_length=10000)
    requirements: Optional[str] = Field(default=None, max_length=5000)
    responsibilities: Optional[str] = Field(default=None, max_length=5000)
    salary_range: Optional[str] = Field(default=None, max_length=100)
    application_status: Optional[JobApplicationStatus] = Field(default=None)
    application_date: Optional[datetime] = Field(default=None)
    notes: Optional[str] = Field(default=None, max_length=2000)


class TailoredResumeCreate(SQLModel, table=False):
    title: str = Field(max_length=300)
    base_resume_id: int
    job_posting_id: int
    personal_info: Dict[str, Any] = Field(default={})
    summary: Optional[str] = Field(default=None, max_length=2000)
    experience: List[Dict[str, Any]] = Field(default=[])
    education: List[Dict[str, Any]] = Field(default=[])
    skills: List[Dict[str, Any]] = Field(default=[])
    certifications: List[Dict[str, Any]] = Field(default=[])
    projects: List[Dict[str, Any]] = Field(default=[])
    additional_sections: Dict[str, Any] = Field(default={})


class OptimizationAnalysisCreate(SQLModel, table=False):
    analysis_type: str = Field(max_length=50)
    user_id: int
    resume_id: Optional[int] = Field(default=None)
    job_posting_id: Optional[int] = Field(default=None)


class ResumeOutputCreate(SQLModel, table=False):
    format: OutputFormat
    file_name: str = Field(max_length=300)
    file_path: str = Field(max_length=500)
    generation_settings: Dict[str, Any] = Field(default={})
    template_used: Optional[str] = Field(default=None, max_length=100)
    is_ats_optimized: bool = Field(default=False)
    tailored_resume_id: int


class BatchProcessingJobCreate(SQLModel, table=False):
    job_type: str = Field(max_length=50)
    input_data: Dict[str, Any] = Field(default={})
    settings: Dict[str, Any] = Field(default={})
    total_items: int = Field(default=0)
    user_id: int


# Response schemas for API endpoints
class ResumeResponse(SQLModel, table=False):
    id: int
    title: str
    status: ResumeStatus
    source: ResumeSource
    is_master_template: bool
    personal_info: Dict[str, Any]
    summary: Optional[str]
    experience: List[Dict[str, Any]]
    education: List[Dict[str, Any]]
    skills: List[Dict[str, Any]]
    certifications: List[Dict[str, Any]]
    projects: List[Dict[str, Any]]
    additional_sections: Dict[str, Any]
    created_at: str  # ISO format
    updated_at: str  # ISO format


class OptimizationAnalysisResponse(SQLModel, table=False):
    id: int
    status: OptimizationStatus
    overall_score: Optional[Decimal]
    content_score: Optional[Decimal]
    format_score: Optional[Decimal]
    keyword_score: Optional[Decimal]
    strengths: List[str]
    improvement_suggestions: List[Dict[str, Any]]
    missing_keywords: List[str]
    recommended_skills: List[str]
    analysis_type: str
    created_at: str  # ISO format
    completed_at: Optional[str]  # ISO format
