from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from enum import Enum

# User Models
class UserRole(str, Enum):
    FARMER = "farmer"
    ADMIN = "admin"

class UserProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    email: str
    password_hash: str
    full_name: str
    age: int
    date_of_birth: datetime
    phone: str
    role: UserRole = UserRole.FARMER
    
    # Farmer specific fields
    farm_location: Optional[str] = None  # Village/District in Kerala
    farm_size: Optional[float] = None  # in acres
    primary_crops: Optional[List[str]] = []  # e.g., ["coconut", "pepper", "rice"]
    farming_experience: Optional[int] = None  # years
    sustainability_score: int = 0
    total_points: int = 0
    level: int = 1
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str
    age: int
    date_of_birth: datetime
    phone: str
    farm_location: Optional[str] = None
    farm_size: Optional[float] = None
    primary_crops: Optional[List[str]] = []
    farming_experience: Optional[int] = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: str
    age: int
    phone: str
    farm_location: Optional[str]
    farm_size: Optional[float]
    primary_crops: Optional[List[str]]
    farming_experience: Optional[int]
    sustainability_score: int
    total_points: int
    level: int
    role: UserRole

# Quest/Mission Models
class QuestCategory(str, Enum):
    SOIL_HEALTH = "soil_health"
    ORGANIC_FARMING = "organic_farming"
    WATER_MANAGEMENT = "water_management"
    CROP_ROTATION = "crop_rotation"
    PEST_CONTROL = "pest_control"
    SUSTAINABLE_PRACTICES = "sustainable_practices"

class QuestDifficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class Quest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    category: QuestCategory
    difficulty: QuestDifficulty
    points_reward: int
    duration_days: int
    requirements: List[str]  # Prerequisites
    instructions: List[str]  # Step by step instructions
    learning_objectives: List[str]
    kerala_specific: bool = True
    applicable_crops: List[str]  # Which crops this quest applies to
    seasonal_timing: Optional[str] = None  # e.g., "monsoon", "post_harvest"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

class QuestCreate(BaseModel):
    title: str
    description: str
    category: QuestCategory
    difficulty: QuestDifficulty
    points_reward: int
    duration_days: int
    requirements: List[str]
    instructions: List[str]
    learning_objectives: List[str]
    applicable_crops: List[str]
    seasonal_timing: Optional[str] = None

# User Quest Progress Models
class QuestStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class UserQuestProgress(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    quest_id: str
    status: QuestStatus = QuestStatus.NOT_STARTED
    progress_percentage: float = 0.0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None
    evidence_photos: List[str] = []  # URLs to uploaded photos
    daily_logs: List[Dict[str, Any]] = []  # Daily progress logs
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class QuestProgressUpdate(BaseModel):
    progress_percentage: float
    notes: Optional[str] = None
    evidence_photos: Optional[List[str]] = []

# Badge/Achievement Models
class BadgeType(str, Enum):
    COMPLETION = "completion"
    STREAK = "streak"
    MASTERY = "mastery"
    COMMUNITY = "community"
    SUSTAINABILITY = "sustainability"

class Badge(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    badge_type: BadgeType
    icon_url: str
    criteria: Dict[str, Any]  # Achievement criteria
    points_value: int
    rarity: str  # "common", "rare", "epic", "legendary"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserBadge(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    badge_id: str
    earned_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = {}  # Additional context about how it was earned

# Leaderboard Models
class LeaderboardEntry(BaseModel):
    user_id: str
    username: str
    full_name: str
    farm_location: str
    total_points: int
    sustainability_score: int
    level: int
    badges_count: int
    completed_quests: int
    rank: int

class LeaderboardResponse(BaseModel):
    leaderboard: List[LeaderboardEntry]
    user_rank: Optional[int] = None
    total_users: int

# AI Integration Models
class AIRecommendationRequest(BaseModel):
    user_id: str
    context: Optional[str] = None  # Additional context for recommendations

class AIRecommendation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    recommendation_text: str
    category: str
    confidence_score: float
    applicable_crops: List[str]
    seasonal_relevance: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PersonalizedQuestRequest(BaseModel):
    user_id: str
    preferences: Optional[Dict[str, Any]] = {}

# Community/Social Models
class FarmingTip(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str
    content: str
    category: QuestCategory
    likes: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

class FarmingTipCreate(BaseModel):
    title: str
    content: str
    category: QuestCategory

# Dashboard Models
class DashboardData(BaseModel):
    user_profile: UserResponse
    active_quests: List[Dict[str, Any]]
    recent_badges: List[Dict[str, Any]]
    sustainability_progress: Dict[str, Any]
    leaderboard_position: int
    recommendations: List[AIRecommendation]
    weekly_stats: Dict[str, Any]