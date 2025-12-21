"""
Test script to verify enhanced scoring with dynamic weights
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine
from app.models import Tender, Bid, Base
from app.agents.scoring_agent import ScoringAgent
from app.services.gemini_service import GeminiService

def test_enhanced_scoring():
    """Test the enhanced scoring agent with requirement extraction"""
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Get a test tender
        tender = db.query(Tender).filter(Tender.tender_id == "TEST_RB_001").first()
        
        if not tender:
            print("❌ Test tender TEST_RB_001 not found")
            print("Run: python seed_test_data.py first")
            return
        
        print(f"\n{'='*60}")
        print(f"Testing Enhanced Scoring Agent")
        print(f"{'='*60}\n")
        
        print(f"📋 Tender: {tender.title}")
        print(f"🏢 Department: {tender.department}")
        print(f"💰 Value: {tender.tender_value}")
        
        # Initialize scoring agent
        gemini_service = GeminiService()
        scoring_agent = ScoringAgent(gemini_service, db)
        
        # Get bids for this tender
        bids = db.query(Bid).filter(Bid.tender_id == tender.id).all()
        
        if not bids:
            print(f"\n❌ No bids found for tender {tender.tender_id}")
            print("Run: python seed_test_data.py first")
            return
        
        print(f"\n📊 Found {len(bids)} bids to evaluate")
        print(f"\n{'='*60}")
        print(f"Starting AI-Powered Evaluation with Dynamic Scoring...")
        print(f"{'='*60}\n")
        
        # Score all bids
        result = scoring_agent.score_tender_bids(tender.id)
        
        print(f"\n{'='*60}")
        print(f"✅ EVALUATION COMPLETE")
        print(f"{'='*60}\n")
        
        # Display scoring methodology
        if 'scoring_methodology' in result:
            methodology = result['scoring_methodology']
            print(f"📊 DYNAMIC SCORING METHODOLOGY:")
            print(f"   Tender Type: {methodology.get('tender_type', 'N/A')}")
            
            if 'scoring_weights' in methodology:
                weights = methodology['scoring_weights']
                print(f"   Weights: Financial {weights['financial']}% | Technical {weights['technical']}% | Experience {weights['experience']}%")
            
            if 'key_requirements' in methodology:
                print(f"\n   Key Requirements:")
                for req in methodology['key_requirements']:
                    print(f"   • {req}")
            
            if 'rationale' in methodology:
                print(f"\n   Rationale: {methodology['rationale']}")
        
        # Display winner
        if 'winner' in result and result['winner']:
            winner = result['winner']
            print(f"\n{'='*60}")
            print(f"🏆 RECOMMENDED WINNER")
            print(f"{'='*60}")
            print(f"   Company: {winner['bidder_company']}")
            print(f"   Bidder: {winner['bidder_name']}")
            print(f"   Overall Score: {winner['overall_score']:.1f}/100")
            print(f"   Financial Score: {winner['financial_score']}/100")
            print(f"   Technical Score: {winner['technical_score']}/100")
            print(f"   Rank: #{winner['rank']}")
        
        # Display award justification
        if 'award_justification' in result:
            print(f"\n{'='*60}")
            print(f"📝 AWARD JUSTIFICATION")
            print(f"{'='*60}")
            print(f"\n{result['award_justification']}\n")
        
        # Display all bid rankings
        print(f"\n{'='*60}")
        print(f"📊 ALL BIDS RANKING")
        print(f"{'='*60}\n")
        
        for bid in sorted(result.get('scored_bids', []), key=lambda x: x['rank']):
            print(f"   Rank #{bid['rank']}: {bid['bidder_company']}")
            print(f"      Overall: {bid['overall_score']:.1f} | Financial: {bid['financial_score']} | Technical: {bid['technical_score']}")
            print()
        
        print(f"{'='*60}")
        print(f"✅ Test completed successfully!")
        print(f"{'='*60}\n")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

if __name__ == "__main__":
    test_enhanced_scoring()
