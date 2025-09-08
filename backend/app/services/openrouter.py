import httpx
import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class OpenRouterService:
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        self.model = os.getenv("GPT5_MODEL", "openai/gpt-5")
        
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable is required")
    
    async def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        max_tokens: int = 1000,
        temperature: float = 0.7,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Send a chat completion request to OpenRouter
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            max_tokens: Maximum number of tokens to generate
            temperature: Sampling temperature (0-2)
            stream: Whether to stream the response
            
        Returns:
            Response from OpenRouter API
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",  # Optional: for analytics
            "X-Title": "MyChat Application"  # Optional: for analytics
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": stream
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                return response.json()
            
            except httpx.HTTPStatusError as e:
                error_detail = f"OpenRouter API error: {e.response.status_code}"
                try:
                    error_body = e.response.json()
                    error_detail += f" - {error_body.get('error', {}).get('message', 'Unknown error')}"
                except:
                    error_detail += f" - {e.response.text}"
                raise Exception(error_detail)
            
            except httpx.TimeoutException:
                raise Exception("OpenRouter API request timed out")
            
            except Exception as e:
                raise Exception(f"OpenRouter API request failed: {str(e)}")
    
    async def get_available_models(self) -> List[Dict[str, Any]]:
        """
        Get list of available models from OpenRouter
        
        Returns:
            List of available models
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.get(
                    f"{self.base_url}/models",
                    headers=headers
                )
                response.raise_for_status()
                return response.json().get("data", [])
            
            except Exception as e:
                raise Exception(f"Failed to fetch models: {str(e)}")
    
    def format_messages_for_api(self, chat_messages: List[Any]) -> List[Dict[str, str]]:
        """
        Format chat messages for OpenRouter API
        
        Args:
            chat_messages: List of ChatMessage objects from database
            
        Returns:
            List of formatted messages for API
        """
        formatted_messages = []
        
        for msg in chat_messages:
            formatted_messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        return formatted_messages
    
    async def generate_response(self, conversation_history: List[Any], user_message: str) -> str:
        """
        Generate a response using GPT-5 via OpenRouter
        
        Args:
            conversation_history: Previous messages in the conversation
            user_message: The new user message
            
        Returns:
            AI-generated response
        """
        # Format conversation history
        messages = self.format_messages_for_api(conversation_history)
        
        # Add the new user message
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        # Add system message if this is the start of conversation
        if len(messages) == 1:
            system_message = {
                "role": "system",
                "content": "You are a helpful AI assistant. Provide clear, accurate, and helpful responses to user questions."
            }
            messages.insert(0, system_message)
        
        try:
            response = await self.chat_completion(messages)
            
            # Extract the assistant's response
            if "choices" in response and len(response["choices"]) > 0:
                return response["choices"][0]["message"]["content"]
            else:
                return "I apologize, but I couldn't generate a response. Please try again."
                
        except Exception as e:
            return f"I encountered an error while processing your request: {str(e)}"

# Global instance
openrouter_service = OpenRouterService()
