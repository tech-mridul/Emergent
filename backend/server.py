from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, UploadFile, File
from fastapi.security import HTTPBearer
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

# Import our models and services
from .models import *
from .database import connect_to_mongo, close_mongo_connection, get_database, COLLECTIONS
from .auth import get_current_user, create_access_token, verify_password, get_password_hash
from .ai_service import ai_service

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Create the main app
app = FastAPI(title="Kerala Sustainable Farming Platform", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    await connect_to_mongo()
    await initialize_default_data()

@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo_connection()

# ==================== AUTHENTICATION ROUTES ====================

@api_router.post("/auth/register", response_model=Dict[str, Any])
async def register_user(user_data: UserCreate):
    db = await get_database()
    
    # Check if user already exists
    existing_user = await db[COLLECTIONS["users"]].find_one({"$or": [{"username": user_data.username}, {"email": user_data.email}]})
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already registered"
        )
    
    # Create user profile
    hashed_password = get_password_hash(user_data.password)
    user_profile = UserProfile(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name,
        age=user_data.age,
        date_of_birth=user_data.date_of_birth,
        phone=user_data.phone,
        farm_location=user_data.farm_location,
        farm_size=user_data.farm_size,
        primary_crops=user_data.primary_crops or [],
        farming_experience=user_data.farming_experience
    )
    
    # Save to database
    await db[COLLECTIONS["users"]].insert_one(user_profile.dict())
    
    # Create access token
    access_token = create_access_token(data={"sub": user_profile.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse(**user_profile.dict())
    }

@api_router.post("/auth/login", response_model=Dict[str, Any])
async def login_user(login_data: UserLogin):
    db = await get_database()
    
    # Find user
    user_data = await db[COLLECTIONS["users"]].find_one({"username": login_data.username})
    if not user_data or not verify_password(login_data.password, user_data["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password"
        )
    
    user_profile = UserProfile(**user_data)
    access_token = create_access_token(data={"sub": user_profile.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse(**user_profile.dict())
    }

@api_router.get("/auth/me", response_model=UserResponse)
async def get_current_user_profile(current_user: UserProfile = Depends(get_current_user)):
    return UserResponse(**current_user.dict())

# ==================== QUEST ROUTES ====================

@api_router.get("/quests", response_model=List[Quest])
async def get_all_quests(
    category: Optional[QuestCategory] = None,
    difficulty: Optional[QuestDifficulty] = None,
    current_user: UserProfile = Depends(get_current_user)
):
    db = await get_database()
    
    # Build query filter
    quest_filter = {"is_active": True}
    if category:
        quest_filter["category"] = category
    if difficulty:
        quest_filter["difficulty"] = difficulty
    
    quests_data = await db[COLLECTIONS["quests"]].find(quest_filter).to_list(100)
    return [Quest(**quest) for quest in quests_data]

@api_router.get("/quests/personalized", response_model=List[Dict[str, Any]])
async def get_personalized_quests(current_user: UserProfile = Depends(get_current_user)):
    db = await get_database()
    
    # Get existing quests
    existing_quests_data = await db[COLLECTIONS["quests"]].find({"is_active": True}).to_list(100)
    existing_quests = [Quest(**quest) for quest in existing_quests_data]
    
    # Generate personalized quests using AI
    personalized_quests = await ai_service.generate_personalized_quests(current_user, existing_quests)
    return personalized_quests

@api_router.post("/quests", response_model=Quest)
async def create_quest(
    quest_data: QuestCreate,
    current_user: UserProfile = Depends(get_current_user)
):
    # Only admins can create quests for now
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can create quests")
    
    db = await get_database()
    quest = Quest(**quest_data.dict())
    await db[COLLECTIONS["quests"]].insert_one(quest.dict())
    return quest

@api_router.post("/quests/{quest_id}/start", response_model=UserQuestProgress)
async def start_quest(quest_id: str, current_user: UserProfile = Depends(get_current_user)):
    db = await get_database()
    
    # Check if quest exists
    quest_data = await db[COLLECTIONS["quests"]].find_one({"id": quest_id, "is_active": True})
    if not quest_data:
        raise HTTPException(status_code=404, detail="Quest not found")
    
    # Check if user already started this quest
    existing_progress = await db[COLLECTIONS["user_quest_progress"]].find_one({
        "user_id": current_user.id,
        "quest_id": quest_id
    })
    if existing_progress:
        return UserQuestProgress(**existing_progress)
    
    # Create new quest progress
    quest_progress = UserQuestProgress(
        user_id=current_user.id,
        quest_id=quest_id,
        status=QuestStatus.IN_PROGRESS,
        started_at=datetime.utcnow()
    )
    
    await db[COLLECTIONS["user_quest_progress"]].insert_one(quest_progress.dict())
    return quest_progress

@api_router.put("/quests/{quest_id}/progress", response_model=UserQuestProgress)
async def update_quest_progress(
    quest_id: str,
    progress_update: QuestProgressUpdate,
    current_user: UserProfile = Depends(get_current_user)
):
    db = await get_database()
    
    # Find user's quest progress
    progress_data = await db[COLLECTIONS["user_quest_progress"]].find_one({
        "user_id": current_user.id,
        "quest_id": quest_id
    })
    if not progress_data:
        raise HTTPException(status_code=404, detail="Quest progress not found")
    
    # Update progress
    update_data = {
        "progress_percentage": progress_update.progress_percentage,
        "updated_at": datetime.utcnow()
    }
    
    if progress_update.notes:
        update_data["notes"] = progress_update.notes
    
    if progress_update.evidence_photos:
        update_data["evidence_photos"] = progress_update.evidence_photos
    
    # Check if quest is completed
    if progress_update.progress_percentage >= 100:
        update_data["status"] = QuestStatus.COMPLETED.value
        update_data["completed_at"] = datetime.utcnow()
        
        # Award points to user
        quest_data = await db[COLLECTIONS["quests"]].find_one({"id": quest_id})
        if quest_data:
            await db[COLLECTIONS["users"]].update_one(
                {"id": current_user.id},
                {
                    "$inc": {
                        "total_points": quest_data["points_reward"],
                        "sustainability_score": quest_data["points_reward"] // 10
                    }
                }
            )
    
    await db[COLLECTIONS["user_quest_progress"]].update_one(
        {"user_id": current_user.id, "quest_id": quest_id},
        {"$set": update_data}
    )
    
    # Get updated progress
    updated_progress = await db[COLLECTIONS["user_quest_progress"]].find_one({
        "user_id": current_user.id,
        "quest_id": quest_id
    })
    
    return UserQuestProgress(**updated_progress)

@api_router.get("/my-quests", response_model=List[Dict[str, Any]])
async def get_my_quests(current_user: UserProfile = Depends(get_current_user)):
    db = await get_database()
    
    # Get user's quest progress
    user_progress = await db[COLLECTIONS["user_quest_progress"]].find({
        "user_id": current_user.id
    }).to_list(100)
    
    # Get quest details for each progress
    my_quests = []
    for progress in user_progress:
        quest_data = await db[COLLECTIONS["quests"]].find_one({"id": progress["quest_id"]})
        if quest_data:
            my_quests.append({
                "quest": Quest(**quest_data),
                "progress": UserQuestProgress(**progress)
            })
    
    return my_quests

# ==================== AI RECOMMENDATION ROUTES ====================

@api_router.get("/recommendations", response_model=List[AIRecommendation])
async def get_recommendations(current_user: UserProfile = Depends(get_current_user)):
    # Generate fresh recommendations
    recommendations = await ai_service.generate_farming_recommendations(current_user)
    
    # Save to database
    db = await get_database()
    for rec in recommendations:
        await db[COLLECTIONS["ai_recommendations"]].insert_one(rec.dict())
    
    return recommendations

@api_router.post("/recommendations", response_model=List[AIRecommendation])
async def generate_recommendations(
    request: AIRecommendationRequest,
    current_user: UserProfile = Depends(get_current_user)
):
    recommendations = await ai_service.generate_farming_recommendations(current_user, request.context)
    
    # Save to database
    db = await get_database()
    for rec in recommendations:
        await db[COLLECTIONS["ai_recommendations"]].insert_one(rec.dict())
    
    return recommendations

# ==================== LEADERBOARD ROUTES ====================

@api_router.get("/leaderboard", response_model=LeaderboardResponse)
async def get_leaderboard(
    limit: int = 20,
    location_filter: Optional[str] = None,
    current_user: UserProfile = Depends(get_current_user)
):
    db = await get_database()
    
    # Build filter
    user_filter = {}
    if location_filter:
        user_filter["farm_location"] = {"$regex": location_filter, "$options": "i"}
    
    # Get top users
    users_data = await db[COLLECTIONS["users"]].find(user_filter).sort("total_points", -1).limit(limit).to_list(limit)
    
    leaderboard = []
    for rank, user_data in enumerate(users_data, 1):
        # Get user's badge count
        badge_count = await db[COLLECTIONS["user_badges"]].count_documents({"user_id": user_data["id"]})
        
        # Get completed quests count
        completed_quests = await db[COLLECTIONS["user_quest_progress"]].count_documents({
            "user_id": user_data["id"],
            "status": QuestStatus.COMPLETED
        })
        
        leaderboard.append(LeaderboardEntry(
            user_id=user_data["id"],
            username=user_data["username"],
            full_name=user_data["full_name"],
            farm_location=user_data.get("farm_location", "Kerala"),
            total_points=user_data["total_points"],
            sustainability_score=user_data["sustainability_score"],
            level=user_data["level"],
            badges_count=badge_count,
            completed_quests=completed_quests,
            rank=rank
        ))
    
    # Find current user's rank
    all_users = await db[COLLECTIONS["users"]].find(user_filter).sort("total_points", -1).to_list(1000)
    user_rank = None
    for rank, user in enumerate(all_users, 1):
        if user["id"] == current_user.id:
            user_rank = rank
            break
    
    return LeaderboardResponse(
        leaderboard=leaderboard,
        user_rank=user_rank,
        total_users=len(all_users)
    )

# ==================== DASHBOARD ROUTES ====================

@api_router.get("/dashboard", response_model=DashboardData)
async def get_dashboard_data(current_user: UserProfile = Depends(get_current_user)):
    db = await get_database()
    
    # Get active quests
    active_quests_data = await db[COLLECTIONS["user_quest_progress"]].find({
        "user_id": current_user.id,
        "status": QuestStatus.IN_PROGRESS
    }).limit(5).to_list(5)
    
    active_quests = []
    for progress in active_quests_data:
        quest_data = await db[COLLECTIONS["quests"]].find_one({"id": progress["quest_id"]})
        if quest_data:
            active_quests.append({
                "quest": Quest(**quest_data).dict(),
                "progress": UserQuestProgress(**progress).dict()
            })
    
    # Get recent badges (last 5)
    recent_badges_data = await db[COLLECTIONS["user_badges"]].find({
        "user_id": current_user.id
    }).sort("earned_at", -1).limit(5).to_list(5)
    
    recent_badges = []
    for user_badge in recent_badges_data:
        badge_data = await db[COLLECTIONS["badges"]].find_one({"id": user_badge["badge_id"]})
        if badge_data:
            recent_badges.append({
                "badge": Badge(**badge_data).dict(),
                "earned_at": user_badge["earned_at"]
            })
    
    # Get leaderboard position
    all_users = await db[COLLECTIONS["users"]].find().sort("total_points", -1).to_list(1000)
    leaderboard_position = 1
    for rank, user in enumerate(all_users, 1):
        if user["id"] == current_user.id:
            leaderboard_position = rank
            break
    
    # Get recent recommendations
    recent_recommendations = await ai_service.generate_farming_recommendations(current_user)
    
    # Calculate weekly stats
    week_ago = datetime.utcnow() - timedelta(days=7)
    weekly_completed = await db[COLLECTIONS["user_quest_progress"]].count_documents({
        "user_id": current_user.id,
        "status": QuestStatus.COMPLETED,
        "completed_at": {"$gte": week_ago}
    })
    
    weekly_stats = {
        "quests_completed": weekly_completed,
        "points_earned": weekly_completed * 50,  # Approximate
        "badges_earned": len([b for b in recent_badges if b["earned_at"] >= week_ago])
    }
    
    sustainability_progress = {
        "current_score": current_user.sustainability_score,
        "level": current_user.level,
        "total_points": current_user.total_points,
        "next_level_points": (current_user.level + 1) * 500
    }
    
    return DashboardData(
        user_profile=UserResponse(**current_user.dict()),
        active_quests=active_quests,
        recent_badges=recent_badges,
        sustainability_progress=sustainability_progress,
        leaderboard_position=leaderboard_position,
        recommendations=recent_recommendations[:3],
        weekly_stats=weekly_stats
    )

# ==================== UTILITY FUNCTIONS ====================

async def initialize_default_data():
    """Initialize default quests and badges"""
    db = await get_database()
    
    # Check if we already have data
    existing_quests = await db[COLLECTIONS["quests"]].count_documents({})
    if existing_quests > 0:
        return
    
    # Create default Kerala farming quests
    default_quests = [
        Quest(
            title="Start Composting with Kitchen Waste",
            description="Create a compost pit using kitchen waste and organic materials to improve soil health naturally.",
            category=QuestCategory.SOIL_HEALTH,
            difficulty=QuestDifficulty.BEGINNER,
            points_reward=100,
            duration_days=14,
            requirements=["Basic composting materials", "Small garden space"],
            instructions=[
                "Dig a pit of 3x3x2 feet in your garden",
                "Layer kitchen waste with dry leaves",
                "Add water to maintain moisture",
                "Turn the pile every 3 days",
                "Monitor decomposition progress"
            ],
            learning_objectives=[
                "Understanding composting basics",
                "Reducing organic waste",
                "Creating nutrient-rich soil amendment"
            ],
            applicable_crops=["vegetables", "coconut", "pepper", "banana"],
            seasonal_timing="year_round"
        ),
        Quest(
            title="Implement Drip Irrigation for Water Conservation",
            description="Set up a drip irrigation system to reduce water usage while maintaining optimal crop hydration.",
            category=QuestCategory.WATER_MANAGEMENT,
            difficulty=QuestDifficulty.INTERMEDIATE,
            points_reward=150,
            duration_days=21,
            requirements=["Drip irrigation kit", "Basic plumbing knowledge"],
            instructions=[
                "Plan irrigation layout for your crops",
                "Install main water line and connectors",
                "Place drip emitters near plant roots",
                "Set up timer for automated watering",
                "Monitor water usage and plant response"
            ],
            learning_objectives=[
                "Water conservation techniques",
                "Efficient irrigation methods",
                "Crop water requirement understanding"
            ],
            applicable_crops=["vegetables", "spices", "coconut"],
            seasonal_timing="pre_monsoon"
        ),
        Quest(
            title="Organic Pest Control with Neem",
            description="Create and apply neem-based organic pesticide to protect crops without harmful chemicals.",
            category=QuestCategory.PEST_CONTROL,
            difficulty=QuestDifficulty.BEGINNER,
            points_reward=80,
            duration_days=10,
            requirements=["Neem leaves or oil", "Spray equipment"],
            instructions=[
                "Collect fresh neem leaves or purchase neem oil",
                "Prepare neem solution (1:10 ratio with water)",
                "Add mild soap for better adherence",
                "Spray on affected plants in evening",
                "Monitor pest reduction over time"
            ],
            learning_objectives=[
                "Natural pest control methods",
                "Safe pesticide alternatives",
                "Integrated pest management"
            ],
            applicable_crops=["vegetables", "coconut", "pepper", "cardamom"],
            seasonal_timing="year_round"
        )
    ]
    
    # Insert default quests
    for quest in default_quests:
        await db[COLLECTIONS["quests"]].insert_one(quest.dict())
    
    logger.info("Default quest data initialized")

# Add your routes to the router
@api_router.get("/")
async def root():
    return {"message": "Kerala Sustainable Farming Platform API"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)
