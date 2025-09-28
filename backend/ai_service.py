from emergentintegrations.llm.chat import LlmChat, UserMessage
from typing import List, Dict, Any, Optional
import os
import json
from datetime import datetime
from models import UserProfile, Quest, AIRecommendation, QuestCategory, QuestDifficulty
from database import get_database, COLLECTIONS
import logging
from dotenv import load_dotenv
import uuid

load_dotenv()

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.api_key = os.environ.get('EMERGENT_LLM_KEY')
        if not self.api_key:
            raise ValueError("EMERGENT_LLM_KEY environment variable is required")
    
    def _create_chat_session(self, system_message: str) -> LlmChat:
        """Create a new chat session with system message"""
        session_id = f"farming_ai_{uuid.uuid4()}"
        chat = LlmChat(
            api_key=self.api_key,
            session_id=session_id,
            system_message=system_message
        )
        # Use GPT-4o for better quality responses
        return chat.with_model("openai", "gpt-4o")
    
    async def generate_personalized_quests(self, user: UserProfile, existing_quests: List[Quest]) -> List[Dict[str, Any]]:
        """Generate personalized quests for a user based on their profile"""
        try:
            system_message = f"""
            You are an expert in sustainable farming practices specific to Kerala, India. 
            Generate personalized farming quests/missions for farmers to promote sustainable agriculture.
            
            Focus on Kerala's climate, crops, and farming practices. Consider:
            - Monsoon seasons and tropical climate
            - Common Kerala crops: coconut, pepper, cardamom, rice, banana, rubber, tea, coffee
            - Traditional Kerala farming methods
            - Sustainable practices suitable for small-scale farming
            - Water management during monsoon and dry seasons
            
            Respond with valid JSON format only.
            """
            
            user_context = f"""
            User Profile:
            - Location: {user.farm_location or 'Kerala'}
            - Farm size: {user.farm_size or 'small-scale'} acres
            - Primary crops: {', '.join(user.primary_crops) if user.primary_crops else 'mixed farming'}
            - Experience: {user.farming_experience or 'beginner'} years
            - Current level: {user.level}
            - Sustainability score: {user.sustainability_score}
            
            Generate 3 personalized quests that would be suitable for this farmer.
            Each quest should have:
            - title (string)
            - description (string, 2-3 sentences)
            - category (one of: soil_health, organic_farming, water_management, crop_rotation, pest_control, sustainable_practices)
            - difficulty (one of: beginner, intermediate, advanced)
            - points_reward (integer, 50-200 based on difficulty)
            - duration_days (integer, 7-30 days)
            - requirements (array of strings, prerequisites)
            - instructions (array of strings, step-by-step)
            - learning_objectives (array of strings)
            - applicable_crops (array of strings)
            - seasonal_timing (string or null)
            
            Return as JSON array of quest objects.
            """
            
            chat = self._create_chat_session(system_message)
            user_message = UserMessage(text=user_context)
            response = await chat.send_message(user_message)
            
            # Parse the response as JSON (handle markdown code blocks)
            try:
                # Remove markdown code blocks if present
                clean_response = response.strip()
                if clean_response.startswith('```json'):
                    clean_response = clean_response[7:]
                if clean_response.startswith('```'):
                    clean_response = clean_response[3:]
                if clean_response.endswith('```'):
                    clean_response = clean_response[:-3]
                clean_response = clean_response.strip()
                
                quests_data = json.loads(clean_response)
                return quests_data if isinstance(quests_data, list) else []
            except json.JSONDecodeError:
                logger.error(f"Failed to parse AI response as JSON: {response}")
                return []
                
        except Exception as e:
            logger.error(f"Error generating personalized quests: {e}")
            return []
    
    async def generate_farming_recommendations(self, user: UserProfile, context: Optional[str] = None) -> List[AIRecommendation]:
        """Generate AI-powered farming recommendations"""
        try:
            system_message = f"""
            You are an expert agricultural advisor specializing in Kerala farming practices.
            Provide specific, actionable farming recommendations based on the user's profile.
            
            Focus on:
            - Sustainable farming practices for Kerala's climate
            - Seasonal timing and monsoon considerations
            - Organic and eco-friendly methods
            - Pest and disease management
            - Soil health improvement
            - Water conservation techniques
            - Crop-specific advice for Kerala crops
            
            Provide recommendations as JSON array.
            """
            
            user_context = f"""
            Farmer Profile:
            - Location: {user.farm_location or 'Kerala'}
            - Farm size: {user.farm_size or 'small-scale'} acres
            - Crops: {', '.join(user.primary_crops) if user.primary_crops else 'mixed farming'}
            - Experience: {user.farming_experience or 'beginner'} years
            - Current date: {datetime.now().strftime('%B %Y')}
            
            Additional context: {context or 'General recommendations needed'}
            
            Generate 3-5 specific recommendations for this farmer.
            Each recommendation should have:
            - recommendation_text (string, detailed advice)
            - category (string, type of recommendation)
            - confidence_score (float, 0.0-1.0)
            - applicable_crops (array of strings)
            - seasonal_relevance (string or null)
            
            Return as JSON array.
            """
            
            chat = self._create_chat_session(system_message)
            user_message = UserMessage(text=user_context)
            response = await chat.send_message(user_message)
            
            # Parse and convert to AIRecommendation objects
            try:
                # Remove markdown code blocks if present
                clean_response = response.strip()
                if clean_response.startswith('```json'):
                    clean_response = clean_response[7:]
                if clean_response.startswith('```'):
                    clean_response = clean_response[3:]
                if clean_response.endswith('```'):
                    clean_response = clean_response[:-3]
                clean_response = clean_response.strip()
                
                recommendations_data = json.loads(clean_response)
                recommendations = []
                
                for rec_data in recommendations_data:
                    recommendation = AIRecommendation(
                        user_id=user.id,
                        recommendation_text=rec_data.get('recommendation_text', ''),
                        category=rec_data.get('category', 'general'),
                        confidence_score=rec_data.get('confidence_score', 0.8),
                        applicable_crops=rec_data.get('applicable_crops', []),
                        seasonal_relevance=rec_data.get('seasonal_relevance')
                    )
                    recommendations.append(recommendation)
                
                return recommendations
                
            except json.JSONDecodeError:
                logger.error(f"Failed to parse AI recommendations as JSON: {response}")
                return []
                
        except Exception as e:
            logger.error(f"Error generating farming recommendations: {e}")
            return []
    
    async def analyze_quest_progress(self, user: UserProfile, quest: Quest, progress_notes: str) -> Dict[str, Any]:
        """Analyze user's quest progress and provide feedback"""
        try:
            system_message = """
            You are an agricultural expert analyzing a farmer's progress on sustainable farming tasks.
            Provide constructive feedback, suggestions, and encouragement.
            """
            
            analysis_context = f"""
            Quest: {quest.title}
            Description: {quest.description}
            Category: {quest.category}
            
            Farmer's Progress Notes: {progress_notes}
            
            Provide analysis including:
            - Progress assessment (good/needs improvement)
            - Specific suggestions for improvement
            - Encouragement and next steps
            - Potential challenges to watch for
            
            Respond in JSON format with keys: assessment, suggestions, encouragement, challenges
            """
            
            chat = self._create_chat_session(system_message)
            user_message = UserMessage(text=analysis_context)
            response = await chat.send_message(user_message)
            
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                return {"assessment": "Progress noted", "suggestions": [], "encouragement": "Keep up the good work!", "challenges": []}
                
        except Exception as e:
            logger.error(f"Error analyzing quest progress: {e}")
            return {"assessment": "Unable to analyze", "suggestions": [], "encouragement": "", "challenges": []}

# Create global AI service instance
ai_service = AIService()