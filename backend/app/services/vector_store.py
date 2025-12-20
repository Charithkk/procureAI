"""Qdrant vector database service for tender embeddings"""
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import logging
import uuid

logger = logging.getLogger(__name__)

class QdrantVectorStore:
    """Qdrant vector database for tender search"""
    
    COLLECTION_NAME = "tenders"
    VECTOR_SIZE = 384  # Size for all-MiniLM-L6-v2 model
    
    def __init__(self, path: str = "./qdrant_data"):
        """
        Initialize Qdrant client
        
        Args:
            path: Path to store Qdrant data locally
        """
        # Initialize Qdrant client (local storage)
        self.client = QdrantClient(path=path)
        
        # Initialize embedding model (runs locally, free)
        logger.info("Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("Embedding model loaded successfully")
        
        # Create collection if it doesn't exist
        self._ensure_collection()
    
    def _ensure_collection(self):
        """Create collection if it doesn't exist"""
        try:
            collections = self.client.get_collections().collections
            collection_names = [c.name for c in collections]
            
            if self.COLLECTION_NAME not in collection_names:
                self.client.create_collection(
                    collection_name=self.COLLECTION_NAME,
                    vectors_config=VectorParams(
                        size=self.VECTOR_SIZE,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Created collection: {self.COLLECTION_NAME}")
        except Exception as e:
            logger.error(f"Error ensuring collection: {e}")
    
    def add_tender(self, tender_id: str, tender_data: Dict):
        """
        Add or update tender in vector database
        
        Args:
            tender_id: Unique tender ID
            tender_data: Dictionary with tender information
        """
        try:
            # Create text representation for embedding
            text = self._create_tender_text(tender_data)
            
            # Generate embedding
            embedding = self.embedding_model.encode(text).tolist()
            
            # Create point
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "tender_id": tender_id,
                    "official_tender_id": tender_data.get("tender_id"),
                    "title": tender_data.get("title"),
                    "department": tender_data.get("department"),
                    "status": tender_data.get("status"),
                    "publish_date": str(tender_data.get("publish_date", "")),
                    "close_date": str(tender_data.get("close_date", "")),
                    "tender_value": tender_data.get("tender_value", ""),
                    "location": tender_data.get("location", ""),
                    "text": text
                }
            )
            
            # Upsert to Qdrant
            self.client.upsert(
                collection_name=self.COLLECTION_NAME,
                points=[point]
            )
            
            logger.info(f"Added tender {tender_id} to vector database")
            
        except Exception as e:
            logger.error(f"Error adding tender to vector DB: {e}")
    
    def search_tenders(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search tenders using natural language query
        
        Args:
            query: Natural language search query
            limit: Maximum number of results
            
        Returns:
            List of matching tender dictionaries
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Search in Qdrant
            search_results = self.client.search(
                collection_name=self.COLLECTION_NAME,
                query_vector=query_embedding,
                limit=limit
            )
            
            # Format results
            results = []
            for result in search_results:
                results.append({
                    "score": result.score,
                    "tender_id": result.payload.get("tender_id"),
                    "official_tender_id": result.payload.get("official_tender_id"),
                    "title": result.payload.get("title"),
                    "department": result.payload.get("department"),
                    "status": result.payload.get("status"),
                    "publish_date": result.payload.get("publish_date"),
                    "close_date": result.payload.get("close_date"),
                    "tender_value": result.payload.get("tender_value"),
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching tenders: {e}")
            return []
    
    def delete_tender(self, tender_id: str):
        """Delete tender from vector database"""
        try:
            # Search for points with this tender_id
            results = self.client.scroll(
                collection_name=self.COLLECTION_NAME,
                scroll_filter={
                    "must": [
                        {
                            "key": "tender_id",
                            "match": {"value": tender_id}
                        }
                    ]
                },
                limit=10
            )
            
            # Delete found points
            point_ids = [point.id for point in results[0]]
            if point_ids:
                self.client.delete(
                    collection_name=self.COLLECTION_NAME,
                    points_selector=point_ids
                )
                logger.info(f"Deleted tender {tender_id} from vector database")
                
        except Exception as e:
            logger.error(f"Error deleting tender from vector DB: {e}")
    
    def _create_tender_text(self, tender_data: Dict) -> str:
        """Create searchable text from tender data"""
        parts = []
        
        if tender_data.get("title"):
            parts.append(f"Title: {tender_data['title']}")
        
        if tender_data.get("department"):
            parts.append(f"Department: {tender_data['department']}")
        
        if tender_data.get("organization"):
            parts.append(f"Organization: {tender_data['organization']}")
        
        if tender_data.get("location"):
            parts.append(f"Location: {tender_data['location']}")
        
        if tender_data.get("tender_value"):
            parts.append(f"Value: {tender_data['tender_value']}")
        
        if tender_data.get("status"):
            parts.append(f"Status: {tender_data['status']}")
        
        return " | ".join(parts)
    
    def get_count(self) -> int:
        """Get total number of tenders in vector database"""
        try:
            collection_info = self.client.get_collection(self.COLLECTION_NAME)
            return collection_info.points_count
        except:
            return 0


# Global instance
vector_store = None

def get_vector_store() -> QdrantVectorStore:
    """Get or create vector store instance"""
    global vector_store
    if vector_store is None:
        vector_store = QdrantVectorStore()
    return vector_store
