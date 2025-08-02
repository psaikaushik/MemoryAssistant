import openai
from typing import List, Dict, Any, Optional
import logging
import json
from datetime import datetime

from config.settings import settings

logger = logging.getLogger(__name__)

class OpenAIClient:
    """OpenAI API client for natural language processing."""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """Analyze a natural language query to extract intent and entities."""
        try:
            system_prompt = """
            You are a memory assistant that helps users find visual memories. 
            Analyze the user's query and extract:
            1. Primary objects they're looking for
            2. Time references (today, yesterday, last week, etc.)
            3. Location context (indoor, outdoor, specific places)
            4. Activity context (working, eating, relaxing, etc.)
            5. Query intent (find object, find activity, find location, etc.)
            
            Return a JSON object with these fields:
            {
                "objects": ["list", "of", "objects"],
                "time_reference": "time description or null",
                "location_context": "location description or null",
                "activity_context": "activity description or null",
                "intent": "find_object|find_activity|find_location|general_search",
                "confidence": 0.0-1.0
            }
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                temperature=0.1,
                max_tokens=200
            )
            
            result = json.loads(response.choices[0].message.content)
            logger.info(f"Query analysis: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing query: {e}")
            return {
                "objects": [],
                "time_reference": None,
                "location_context": None,
                "activity_context": None,
                "intent": "general_search",
                "confidence": 0.0
            }
    
    def enhance_scene_description(self, objects: List[str], 
                                basic_description: str) -> str:
        """Enhance a basic scene description using ChatGPT."""
        try:
            prompt = f"""
            Given these detected objects: {', '.join(objects)}
            And this basic description: "{basic_description}"
            
            Create a more natural, detailed description of the scene that would be useful for memory recall.
            Focus on the most important objects and their spatial relationships.
            Keep it concise but informative.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=150
            )
            
            enhanced_description = response.choices[0].message.content.strip()
            logger.info(f"Enhanced description: {enhanced_description}")
            return enhanced_description
            
        except Exception as e:
            logger.error(f"Error enhancing description: {e}")
            return basic_description
    
    def generate_memory_response(self, query: str, memories: List[Dict[str, Any]]) -> str:
        """Generate a natural language response about found memories."""
        try:
            if not memories:
                return "I couldn't find any memories matching your query. Try searching for different objects or time periods."
            
            # Prepare memory summaries
            memory_summaries = []
            for memory in memories[:5]:  # Limit to top 5 for response
                timestamp = memory['timestamp'].strftime("%B %d at %I:%M %p")
                summary = f"On {timestamp}: {memory['scene_description']}"
                memory_summaries.append(summary)
            
            prompt = f"""
            User asked: "{query}"
            
            I found these relevant memories:
            {chr(10).join(memory_summaries)}
            
            Provide a natural, helpful response that summarizes what I found.
            Mention the time periods and key details from the memories.
            If there are multiple memories, highlight the most recent or relevant ones.
            Keep the response conversational and helpful.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            result = response.choices[0].message.content.strip()
            logger.info(f"Generated response: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"I found {len(memories)} memories matching your query."
    
    def suggest_search_terms(self, query: str) -> List[str]:
        """Suggest alternative search terms based on the user's query."""
        try:
            prompt = f"""
            User searched for: "{query}"
            
            Suggest 3-5 alternative search terms or related queries that might help find relevant memories.
            Consider synonyms, related objects, or different ways to describe the same thing.
            Return only the search terms, one per line.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=100
            )
            
            suggestions = response.choices[0].message.content.strip().split('\n')
            suggestions = [s.strip() for s in suggestions if s.strip()]
            logger.info(f"Search suggestions: {suggestions}")
            return suggestions
            
        except Exception as e:
            logger.error(f"Error generating suggestions: {e}")
            return []
    
    def extract_time_reference(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract time references from text using ChatGPT."""
        try:
            prompt = f"""
            Extract time references from this text: "{text}"
            
            Look for:
            - Specific dates
            - Relative time (today, yesterday, last week)
            - Time periods (morning, afternoon, evening)
            - Duration references
            
            Return a JSON object:
            {{
                "time_type": "specific_date|relative_time|time_period|duration",
                "value": "the extracted time reference",
                "confidence": 0.0-1.0
            }}
            
            If no time reference found, return null.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=100
            )
            
            result = json.loads(response.choices[0].message.content)
            if result.get("value"):
                logger.info(f"Extracted time reference: {result}")
                return result
            return None
            
        except Exception as e:
            logger.error(f"Error extracting time reference: {e}")
            return None
    
    def validate_api_connection(self) -> bool:
        """Test the OpenAI API connection."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": "Hello"}
                ],
                max_tokens=5
            )
            logger.info("OpenAI API connection successful")
            return True
        except Exception as e:
            logger.error(f"OpenAI API connection failed: {e}")
            return False 