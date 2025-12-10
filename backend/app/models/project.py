from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Enum, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import ENUM as PG_ENUM
import enum
from ..core.database import Base


# PostgreSQL ENUM types with create_type=False to prevent duplicate creation
projectdifficulty = PG_ENUM(
    "BEGINNER", "INTERMEDIATE", "ADVANCED",
    name="projectdifficulty",
    create_type=False
)

projectstatus = PG_ENUM(
    "DRAFT", "PUBLISHED", "RETIRED",
    name="projectstatus",
    create_type=False
)


class ProjectDifficulty(str, enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class ProjectStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    RETIRED = "retired"


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    brief = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    difficulty = Column(projectdifficulty, nullable=False)
    tags = Column(JSON, default=list)  # List of skill tags
    required_skills = Column(JSON, default=list)  # List of skill IDs
    milestones = Column(JSON, default=list)  # List of milestone objects
    test_spec = Column(JSON, nullable=True)  # Test specifications
    is_community = Column(Boolean, default=False)
    status = Column(projectstatus, default=ProjectStatus.DRAFT)
    estimated_hours = Column(Integer, nullable=True)
    max_team_size = Column(Integer, default=1)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    submissions = relationship("Submission", back_populates="project")
    hints = relationship("Hint", back_populates="project")
    teams = relationship("Team", back_populates="project")


class Track(Base):
    __tablename__ = "tracks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    domain = Column(String, nullable=False)  # e.g., "web-dev", "ai", "mobile"
    description = Column(Text, nullable=True)
    levels = Column(JSON, default=list)  # List of difficulty levels
    ordering = Column(JSON, default=list)  # List of project IDs in order
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
