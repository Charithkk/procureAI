"""RAG-based chat service for tender queries using Gemini"""
import google.generativeai as genai
from app.services.vector_store import get_vector_store
from app.config import settings
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class TenderChatService:
    """RAG-based chat service for tender queries"""
    
    def __init__(self):
        """Initialize chat service with Gemini"""
        # Configure Gemini
        api_key = getattr(settings, 'GEMINI_API_KEY', None)
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            self.gemini_enabled = True
            logger.info("Gemini configured for chat service")
        else:
            self.gemini_enabled = False
            logger.warning("Gemini API key not found - using fallback responses")
        
        self.vector_store = get_vector_store()
    
    def query(self, user_question: str) -> Dict:
        """
        Process user query with RAG
        
        Args:
            user_question: Natural language question from user
            
        Returns:
            Dictionary with answer and source tenders
        """
        try:
            # Step 1: Search similar tenders using vector search
            relevant_tenders = self.vector_store.search_tenders(user_question, limit=5)
            
            if not relevant_tenders:
                return {
                    "answer": "I couldn't find any tenders matching your query. Try different keywords or check if tenders have been scraped.",
                    "tenders": [],
                    "sources": 0
                }
            
            # Step 2: Generate answer using Gemini with RAG context
            if self.gemini_enabled:
                answer = self._generate_gemini_answer(user_question, relevant_tenders)
            else:
                answer = self._generate_fallback_answer(user_question, relevant_tenders)
            
            return {
                "answer": answer,
                "tenders": relevant_tenders,
                "sources": len(relevant_tenders)
            }
            
        except Exception as e:
            logger.error(f"Error processing chat query: {e}")
            return {
                "answer": f"Sorry, I encountered an error: {str(e)}",
                "tenders": [],
                "sources": 0
            }
    
    def _generate_gemini_answer(self, question: str, tenders: List[Dict]) -> str:
        """Generate answer using Gemini with RAG context"""
        try:
            # Create context from relevant tenders
            context = self._create_context(tenders)
            
            # Create prompt
            prompt = f"""You are a helpful assistant for the Telangana eProcurement tender system.

Based on the following tender information, answer the user's question clearly and concisely:

TENDER INFORMATION:
{context}

USER QUESTION: {question}

INSTRUCTIONS:
- Provide a clear, helpful answer based on the tender data above
- If the question asks for a list, format it nicely with numbers or bullets
- Include relevant details like tender ID, department, and closing dates
- If no exact match exists, suggest the closest alternatives
- Keep the answer professional and concise

ANSWER:"""
            
            # Get response from Gemini
            response = self.model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"Error generating Gemini answer: {e}")
            return self._generate_fallback_answer(question, tenders)
    
    def _generate_fallback_answer(self, question: str, tenders: List[Dict]) -> str:
        """Generate simple answer without LLM"""
        if not tenders:
            return "No matching tenders found."
        
        # Simple template-based response
        answer_parts = [f"I found {len(tenders)} relevant tender(s):\n"]
        
        for i, tender in enumerate(tenders, 1):
            answer_parts.append(
                f"\n{i}. **{tender['title']}**\n"
                f"   - ID: {tender['official_tender_id']}\n"
                f"   - Department: {tender['department']}\n"
                f"   - Status: {tender['status']}\n"
                f"   - Closing: {tender['close_date']}"
            )
        
        return "".join(answer_parts)
    
    def _create_context(self, tenders: List[Dict]) -> str:
        """Create context string from tender list"""
        context_parts = []
        
        for i, tender in enumerate(tenders, 1):
            context_parts.append(
                f"TENDER {i}:\n"
                f"- Official ID: {tender['official_tender_id']}\n"
                f"- Title: {tender['title']}\n"
                f"- Department: {tender['department']}\n"
                f"- Status: {tender['status']}\n"
                f"- Published: {tender['publish_date']}\n"
                f"- Closing: {tender['close_date']}\n"
                f"- Value: {tender.get('tender_value', 'Not specified')}\n"
            )
        
        return "\n".join(context_parts)
    
    def get_suggested_questions(self) -> List[str]:
        """Get suggested questions for users"""
        return [
            "What tenders are closing this week?",
            "Show me all road construction tenders",
            "Which departments have open tenders?",
            "What tenders are available from PWD?",
            "Show tenders with value above 1 crore",
            "What are the latest published tenders?",
        ]


# Global instance
chat_service = None

def get_chat_service() -> TenderChatService:
    """Get or create chat service instance"""
    global chat_service
    if chat_service is None:
        chat_service = TenderChatService()
    return chat_service
