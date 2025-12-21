"""
LangChain-based RAG Chain for Tender Document Analysis
Implements advanced RAG patterns using LangChain.
NOT CONNECTED TO WEB ROUTES - For demonstration purposes only.
"""

from langchain.chains import RetrievalQA, ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Qdrant
from langchain.chains.summarize import load_summarize_chain
from langchain.chains import LLMChain
from qdrant_client import QdrantClient
from typing import List, Dict, Any
import os


class LangChainTenderRAG:
    """
    LangChain-based RAG system for tender document analysis.
    Demonstrates advanced LangChain patterns and chains.
    """
    
    def __init__(self, gemini_api_key: str = None, qdrant_path: str = "./qdrant_data"):
        """Initialize LangChain RAG system"""
        self.api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        self.qdrant_path = qdrant_path
        
        # Initialize LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=self.api_key,
            temperature=0.3
        )
        
        # Initialize embeddings
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=self.api_key
        )
        
        # Initialize Qdrant client
        self.qdrant_client = QdrantClient(path=self.qdrant_path)
        
        # Initialize vector store
        self.vector_store = None
        self._init_vector_store()
        
        # Initialize memory for conversational chains
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
        
        # Build chains
        self.qa_chain = self._build_qa_chain()
        self.conversational_chain = self._build_conversational_chain()
        self.summarization_chain = self._build_summarization_chain()
        self.compliance_chain = self._build_compliance_chain()
    
    def _init_vector_store(self):
        """Initialize Qdrant vector store with LangChain"""
        try:
            self.vector_store = Qdrant(
                client=self.qdrant_client,
                collection_name="tenders",
                embeddings=self.embeddings
            )
            print("✅ Vector store initialized with LangChain")
        except Exception as e:
            print(f"⚠️  Vector store initialization failed: {e}")
            self.vector_store = None
    
    # ============ CHAIN BUILDERS ============
    
    def _build_qa_chain(self) -> RetrievalQA:
        """Build a retrieval QA chain"""
        
        qa_template = """You are an expert tender analyst. Use the following context to answer the question.
        If you cannot find the answer in the context, say so clearly.
        
        Context: {context}
        
        Question: {question}
        
        Provide a detailed, accurate answer based on the context:"""
        
        QA_PROMPT = PromptTemplate(
            template=qa_template,
            input_variables=["context", "question"]
        )
        
        if self.vector_store:
            chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vector_store.as_retriever(search_kwargs={"k": 5}),
                return_source_documents=True,
                chain_type_kwargs={"prompt": QA_PROMPT}
            )
            return chain
        else:
            return None
    
    def _build_conversational_chain(self) -> ConversationalRetrievalChain:
        """Build a conversational retrieval chain with memory"""
        
        if self.vector_store:
            chain = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=self.vector_store.as_retriever(search_kwargs={"k": 5}),
                memory=self.memory,
                return_source_documents=True,
                verbose=False
            )
            return chain
        else:
            return None
    
    def _build_summarization_chain(self):
        """Build a document summarization chain"""
        
        summary_template = """Write a concise summary of the following tender document:

{text}

CONCISE SUMMARY:"""
        
        SUMMARY_PROMPT = PromptTemplate(
            template=summary_template,
            input_variables=["text"]
        )
        
        chain = load_summarize_chain(
            llm=self.llm,
            chain_type="map_reduce",
            map_prompt=SUMMARY_PROMPT,
            combine_prompt=SUMMARY_PROMPT,
            verbose=False
        )
        
        return chain
    
    def _build_compliance_chain(self) -> LLMChain:
        """Build a compliance evaluation chain"""
        
        compliance_template = """You are a compliance officer evaluating government tenders.

Tender Information:
{tender_info}

Policy Rules:
{policy_rules}

Evaluate this tender against the policies and determine:
1. Compliance Status (ACCEPT/REJECT)
2. Specific policy violations (if any)
3. Risk score (0-100)
4. Detailed reasoning

Response Format:
STATUS: [ACCEPT/REJECT]
RISK_SCORE: [0-100]
VIOLATIONS: [List any violations]
REASONING: [Detailed explanation]"""
        
        COMPLIANCE_PROMPT = PromptTemplate(
            template=compliance_template,
            input_variables=["tender_info", "policy_rules"]
        )
        
        chain = LLMChain(
            llm=self.llm,
            prompt=COMPLIANCE_PROMPT,
            verbose=False
        )
        
        return chain
    
    # ============ PUBLIC API ============
    
    def query_tender_database(self, question: str) -> Dict[str, Any]:
        """
        Query tender database using RAG
        
        Args:
            question: User question
            
        Returns:
            Answer with source documents
        """
        if not self.qa_chain:
            return {
                "error": "QA chain not initialized (vector store unavailable)"
            }
        
        print(f"\n🔍 Querying: {question}")
        
        result = self.qa_chain({"query": question})
        
        return {
            "question": question,
            "answer": result["result"],
            "source_documents": [
                {
                    "content": doc.page_content[:200] + "...",
                    "metadata": doc.metadata
                }
                for doc in result.get("source_documents", [])
            ]
        }
    
    def conversational_query(self, question: str) -> Dict[str, Any]:
        """
        Query with conversation history (remembers previous questions)
        
        Args:
            question: User question
            
        Returns:
            Answer with context from conversation history
        """
        if not self.conversational_chain:
            return {
                "error": "Conversational chain not initialized"
            }
        
        print(f"\n💬 Conversational Query: {question}")
        
        result = self.conversational_chain({"question": question})
        
        return {
            "question": question,
            "answer": result["answer"],
            "source_documents": [
                {
                    "content": doc.page_content[:200] + "...",
                    "metadata": doc.metadata
                }
                for doc in result.get("source_documents", [])
            ],
            "chat_history_length": len(self.memory.chat_memory.messages)
        }
    
    def summarize_tender(self, tender_text: str) -> str:
        """
        Summarize a tender document
        
        Args:
            tender_text: Full tender text
            
        Returns:
            Concise summary
        """
        print(f"\n📄 Summarizing tender document ({len(tender_text)} chars)")
        
        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=4000,
            chunk_overlap=200
        )
        
        docs = [Document(page_content=chunk) for chunk in text_splitter.split_text(tender_text)]
        
        # Summarize
        summary = self.summarization_chain.run(docs)
        
        return summary
    
    def evaluate_compliance(self, tender_info: str, policy_rules: str) -> Dict[str, Any]:
        """
        Evaluate tender compliance using LangChain
        
        Args:
            tender_info: Tender details
            policy_rules: Policy rules to check against
            
        Returns:
            Compliance evaluation result
        """
        print(f"\n✅ Evaluating compliance with LangChain...")
        
        result = self.compliance_chain.run(
            tender_info=tender_info,
            policy_rules=policy_rules
        )
        
        # Parse result
        import re
        
        status_match = re.search(r'STATUS:\s*(\w+)', result, re.IGNORECASE)
        risk_match = re.search(r'RISK_SCORE:\s*(\d+)', result, re.IGNORECASE)
        
        return {
            "status": status_match.group(1) if status_match else "UNKNOWN",
            "risk_score": int(risk_match.group(1)) if risk_match else 50,
            "full_evaluation": result,
            "timestamp": str(os.times())
        }
    
    def add_tender_to_vectorstore(self, tender_data: Dict[str, Any]) -> bool:
        """
        Add tender document to vector store
        
        Args:
            tender_data: Tender information
            
        Returns:
            Success status
        """
        if not self.vector_store:
            print("⚠️  Vector store not available")
            return False
        
        try:
            # Create document
            content = f"""
            Tender ID: {tender_data.get('tender_id', 'N/A')}
            Title: {tender_data.get('title', 'N/A')}
            Department: {tender_data.get('department', 'N/A')}
            Value: {tender_data.get('tender_value', 'N/A')}
            Description: {tender_data.get('description', 'N/A')}
            """
            
            doc = Document(
                page_content=content,
                metadata={
                    "tender_id": tender_data.get('tender_id'),
                    "title": tender_data.get('title'),
                    "department": tender_data.get('department')
                }
            )
            
            # Add to vector store
            self.vector_store.add_documents([doc])
            
            print(f"✅ Added tender {tender_data.get('tender_id')} to vector store")
            return True
            
        except Exception as e:
            print(f"❌ Failed to add tender: {e}")
            return False


# ============ DEMONSTRATION FUNCTION ============

def demonstrate_langchain():
    """
    Demonstration function showing LangChain capabilities.
    NOT called by any web routes - for code demonstration only.
    """
    
    print("="*70)
    print("LANGCHAIN RAG SYSTEM DEMONSTRATION")
    print("="*70)
    print("\n⚠️  NOTE: This is a standalone demonstration.")
    print("    LangChain RAG is NOT connected to web routes.\n")
    
    # Initialize RAG system
    rag = LangChainTenderRAG()
    
    # Sample tender data
    sample_tender = {
        "tender_id": "DEMO_LC_001",
        "title": "Smart City Infrastructure Development",
        "department": "Municipal Administration",
        "tender_value": "₹50 Crores",
        "description": "Development of smart city infrastructure including IoT sensors, traffic management, and public WiFi"
    }
    
    # Demonstration 1: Add tender to vector store
    print("\n" + "-"*70)
    print("1. Adding Tender to Vector Store")
    print("-"*70)
    rag.add_tender_to_vectorstore(sample_tender)
    
    # Demonstration 2: Summarization
    print("\n" + "-"*70)
    print("2. Tender Summarization")
    print("-"*70)
    tender_text = f"{sample_tender['title']} - {sample_tender['description']} " * 10
    summary = rag.summarize_tender(tender_text)
    print(f"Summary: {summary[:200]}...")
    
    # Demonstration 3: Compliance Evaluation
    print("\n" + "-"*70)
    print("3. Compliance Evaluation")
    print("-"*70)
    tender_info = f"{sample_tender['title']} - Value: {sample_tender['tender_value']}"
    policy_rules = """
    - No contracts with blacklisted companies
    - Budget must be within departmental limits
    - Timeline must be realistic
    """
    compliance_result = rag.evaluate_compliance(tender_info, policy_rules)
    print(f"Status: {compliance_result['status']}")
    print(f"Risk Score: {compliance_result['risk_score']}/100")
    
    # Demonstration 4: RAG Query (if vector store available)
    if rag.vector_store:
        print("\n" + "-"*70)
        print("4. RAG Query Example")
        print("-"*70)
        query_result = rag.query_tender_database("What tenders are related to smart city?")
        print(f"Answer: {query_result.get('answer', 'N/A')[:200]}...")
    
    print("\n" + "="*70)
    print("DEMONSTRATION COMPLETE")
    print("="*70)


if __name__ == "__main__":
    # Run demonstration when script is executed directly
    demonstrate_langchain()
