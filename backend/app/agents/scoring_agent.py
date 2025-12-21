"""Scoring Agent - Evaluates and ranks bids for accepted tenders"""
import json
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models import Bid, Tender, TenderComplianceResult
from app.services.gemini_service import GeminiService
from datetime import datetime


class ScoringAgent:
    """Agent for scoring and ranking bids using AI-powered evaluation"""
    
    def __init__(self):
        self.gemini_service = GeminiService()
    
    def score_tender_bids(self, db: Session, tender_id: str) -> Dict[str, Any]:
        """
        Score all bids for a given tender
        
        Args:
            db: Database session
            tender_id: ID of the tender
            
        Returns:
            Dict with scoring results and recommendations
        """
        # Get tender details
        tender = db.query(Tender).filter(Tender.id == tender_id).first()
        if not tender:
            return {"success": False, "error": "Tender not found"}
        
        # Check if tender is accepted
        compliance = db.query(TenderComplianceResult).filter(
            TenderComplianceResult.tender_id == tender_id
        ).first()
        
        if not compliance or compliance.status != "ACCEPT":
            return {
                "success": False,
                "error": "Only accepted tenders can have bids scored"
            }
        
        # Get all bids for this tender
        bids = db.query(Bid).filter(Bid.tender_id == tender_id).all()
        
        if not bids:
            return {"success": False, "error": "No bids found for this tender"}
        
        # Extract tender requirements using AI
        tender_requirements = self._extract_tender_requirements(tender)
        
        # Prepare tender context for AI
        tender_context = {
            "tender_id": tender.tender_id,
            "title": tender.title,
            "department": tender.department,
            "tender_value": tender.tender_value,
            "description": f"A tender from {tender.department} for {tender.title}",
            "requirements": tender_requirements
        }
        
        # Score each bid
        scored_bids = []
        for bid in bids:
            scoring_result = self._score_single_bid(bid, tender_context)
            
            # Update bid with scores
            bid.financial_score = scoring_result["financial_score"]
            bid.technical_score = scoring_result["technical_score"]
            bid.overall_score = scoring_result["overall_score"]
            bid.scoring_details = json.dumps(scoring_result["details"])
            bid.recommendation = scoring_result["recommendation"]
            bid.is_evaluated = "YES"
            bid.evaluated_at = datetime.utcnow()
            
            scored_bids.append({
                "bid_id": bid.id,
                "bidder_name": bid.bidder_name,
                "bidder_company": bid.bidder_company,
                "financial_bid": bid.financial_bid,
                "financial_score": bid.financial_score,
                "technical_score": bid.technical_score,
                "overall_score": bid.overall_score,
                "recommendation": bid.recommendation,
                "scoring_breakdown": scoring_result["details"]
            })
        
        # Rank bids by overall score
        scored_bids.sort(key=lambda x: x["overall_score"], reverse=True)
        for rank, bid_data in enumerate(scored_bids, 1):
            bid = db.query(Bid).filter(Bid.id == bid_data["bid_id"]).first()
            bid.rank = rank
            bid_data["rank"] = rank
        
        db.commit()
        
        # Get winner (rank 1) with detailed analysis
        winner = None
        if scored_bids:
            winner_data = scored_bids[0]
            winner_bid = db.query(Bid).filter(Bid.id == winner_data["bid_id"]).first()
            winner = {
                **winner_data,
                "award_justification": self._generate_award_justification(winner_bid, tender_context, scored_bids)
            }
        
        return {
            "success": True,
            "tender_id": tender_id,
            "tender_title": tender.title,
            "tender_requirements": tender_requirements,
            "total_bids": len(scored_bids),
            "scored_bids": scored_bids,
            "recommended_winner": winner,
            "evaluation_timestamp": datetime.utcnow().isoformat(),
            "scoring_methodology": tender_requirements.get("scoring_weights", {})
        }
    
    
    def _extract_tender_requirements(self, tender: Tender) -> Dict[str, Any]:
        """
        Extract and analyze tender requirements using AI to determine scoring weights
        
        Args:
            tender: Tender object
            
        Returns:
            Dict with extracted requirements and suggested scoring weights
        """
        prompt = f"""Analyze this government tender and extract key requirements to determine evaluation criteria weights.

TENDER DETAILS:
- Title: {tender.title}
- Department: {tender.department}
- Value: {tender.tender_value or 'Not specified'}

TASK: Determine the optimal scoring weights based on tender type and requirements.

Provide your analysis in this format:

TENDER_TYPE: [Infrastructure/Construction/IT/Consulting/Supply/Maintenance]

KEY_REQUIREMENTS:
- [List 3-5 critical requirements]

SCORING_WEIGHTS:
FINANCIAL_WEIGHT: [percentage, e.g., 40]
TECHNICAL_WEIGHT: [percentage, e.g., 40]
EXPERIENCE_WEIGHT: [percentage, e.g., 20]

RATIONALE: [Brief explanation of why these weights are appropriate]

CRITICAL_EVALUATION_FACTORS:
- [Factor 1]
- [Factor 2]
- [Factor 3]
"""

        try:
            response = self.gemini_service.generate_content(prompt)
            
            # Parse AI response
            requirements = self._parse_requirements_response(response, tender)
            
        except Exception as e:
            print(f"AI requirements extraction failed: {str(e)}, using defaults")
            # Default weights for infrastructure/construction projects
            requirements = {
                "tender_type": "Infrastructure/Construction",
                "key_requirements": [
                    "Quality construction experience",
                    "Financial capacity",
                    "Technical expertise",
                    "Safety compliance"
                ],
                "scoring_weights": {
                    "financial": 40,
                    "technical": 40,
                    "experience": 20
                },
                "rationale": "Standard weights for infrastructure projects",
                "critical_factors": [
                    "Proven track record",
                    "Competitive pricing",
                    "Technical capability"
                ]
            }
        
        return requirements
    
    def _parse_requirements_response(self, ai_response: str, tender: Tender) -> Dict[str, Any]:
        """Parse AI response for tender requirements"""
        
        import re
        
        # Extract tender type
        tender_type_match = re.search(r'TENDER_TYPE:\s*\[?([^\]]+)\]?', ai_response, re.IGNORECASE)
        tender_type = tender_type_match.group(1).strip() if tender_type_match else "General"
        
        # Extract weights
        financial_match = re.search(r'FINANCIAL_WEIGHT:\s*\[?(\d+)', ai_response, re.IGNORECASE)
        technical_match = re.search(r'TECHNICAL_WEIGHT:\s*\[?(\d+)', ai_response, re.IGNORECASE)
        experience_match = re.search(r'EXPERIENCE_WEIGHT:\s*\[?(\d+)', ai_response, re.IGNORECASE)
        
        financial_weight = int(financial_match.group(1)) if financial_match else 40
        technical_weight = int(technical_match.group(1)) if technical_match else 40
        experience_weight = int(experience_match.group(1)) if experience_match else 20
        
        # Normalize weights to sum to 100
        total = financial_weight + technical_weight + experience_weight
        if total != 100:
            factor = 100 / total
            financial_weight = int(financial_weight * factor)
            technical_weight = int(technical_weight * factor)
            experience_weight = 100 - financial_weight - technical_weight
        
        # Extract key requirements
        requirements_section = re.search(r'KEY_REQUIREMENTS:(.*?)SCORING_WEIGHTS:', ai_response, re.DOTALL | re.IGNORECASE)
        key_requirements = []
        if requirements_section:
            req_lines = requirements_section.group(1).strip().split('\n')
            key_requirements = [line.strip('- ').strip() for line in req_lines if line.strip().startswith('-')]
        
        # Extract rationale
        rationale_match = re.search(r'RATIONALE:\s*(.+?)(?=CRITICAL_EVALUATION_FACTORS:|$)', ai_response, re.DOTALL | re.IGNORECASE)
        rationale = rationale_match.group(1).strip() if rationale_match else "Standard evaluation criteria"
        
        # Extract critical factors
        factors_section = re.search(r'CRITICAL_EVALUATION_FACTORS:(.*?)$', ai_response, re.DOTALL | re.IGNORECASE)
        critical_factors = []
        if factors_section:
            factor_lines = factors_section.group(1).strip().split('\n')
            critical_factors = [line.strip('- ').strip() for line in factor_lines if line.strip().startswith('-')]
        
        return {
            "tender_type": tender_type,
            "key_requirements": key_requirements if key_requirements else ["Quality", "Experience", "Price"],
            "scoring_weights": {
                "financial": financial_weight,
                "technical": technical_weight,
                "experience": experience_weight
            },
            "rationale": rationale[:500],
            "critical_factors": critical_factors if critical_factors else ["Track record", "Competitive pricing", "Technical capability"]
        }
    
    def _generate_award_justification(self, winner_bid: Bid, tender_context: Dict[str, Any], all_scored_bids: List[Dict]) -> str:
        """
        Generate detailed justification for award recommendation using AI
        
        Args:
            winner_bid: The winning bid
            tender_context: Tender details and requirements
            all_scored_bids: List of all scored bids for comparison
            
        Returns:
            Detailed justification text
        """
        # Prepare comparison data
        runner_ups = [bid for bid in all_scored_bids if bid['rank'] <= 3 and bid['rank'] > 1]
        
        prompt = f"""Generate a professional award recommendation justification for a government tender.

TENDER: {tender_context['title']}
DEPARTMENT: {tender_context['department']}
TENDER VALUE: {tender_context.get('tender_value', 'Not specified')}

KEY REQUIREMENTS:
{chr(10).join(f"- {req}" for req in tender_context.get('requirements', {}).get('key_requirements', []))}

RECOMMENDED WINNER:
- Company: {winner_bid.bidder_company}
- Bidder: {winner_bid.bidder_name}
- Financial Bid: {winner_bid.financial_bid}
- Experience: {winner_bid.experience_years} years
- Similar Projects: {winner_bid.similar_projects}
- Overall Score: {winner_bid.overall_score}/100
- Financial Score: {winner_bid.financial_score}/100
- Technical Score: {winner_bid.technical_score}/100

RUNNER-UP COMPARISON:
{chr(10).join(f"- {bid['bidder_company']}: {bid['overall_score']}/100 (Rank {bid['rank']})" for bid in runner_ups)}

TASK: Write a comprehensive 3-paragraph award justification that includes:
1. Why this bidder scored highest (specific strengths)
2. How they meet tender requirements
3. Comparison with other bidders and recommendation confidence

Keep it professional, factual, and suitable for official procurement records. Maximum 300 words.
"""

        try:
            justification = self.gemini_service.generate_content(prompt)
            return justification[:1000]  # Limit length
        except Exception as e:
            print(f"AI justification generation failed: {str(e)}")
            return f"{winner_bid.bidder_company} is recommended for award with an overall score of {winner_bid.overall_score}/100, demonstrating strong technical capability (score: {winner_bid.technical_score}) and competitive financial proposal (score: {winner_bid.financial_score}). With {winner_bid.experience_years} years of experience and {winner_bid.similar_projects} similar projects completed, they are well-qualified to execute this tender successfully."
    
    def _score_single_bid(self, bid: Bid, tender_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score a single bid using Gemini AI
        
        Args:
            bid: Bid object
            tender_context: Context about the tender
            
        Returns:
            Dict with financial_score, technical_score, overall_score, details, recommendation
        """
        # Get dynamic weights from requirements
        requirements = tender_context.get('requirements', {})
        weights = requirements.get('scoring_weights', {
            'financial': 40,
            'technical': 40,
            'experience': 20
        })
        
        # Prepare bid data for AI evaluation
        bid_data = {
            "bidder_name": bid.bidder_name,
            "bidder_company": bid.bidder_company,
            "financial_bid": bid.financial_bid,
            "technical_proposal": bid.technical_proposal,
            "experience_years": bid.experience_years,
            "similar_projects": bid.similar_projects
        }
        
        # Create scoring prompt for Gemini (now includes dynamic weights)
        prompt = self._create_scoring_prompt(tender_context, bid_data)
        
        try:
            # Use Gemini to evaluate the bid
            response = self.gemini_service.generate_content(prompt)
            
            # Parse the AI response
            scoring_result = self._parse_scoring_response(response, bid_data)
            
            # Recalculate overall score with DYNAMIC weights
            scoring_result['overall_score'] = (
                scoring_result['financial_score'] * (weights['financial'] / 100) + 
                scoring_result['technical_score'] * (weights['technical'] / 100) + 
                scoring_result['experience_score'] * (weights['experience'] / 100)
            )
            
            print(f"✓ AI scored {bid.bidder_company}: F={scoring_result['financial_score']} ({weights['financial']}%), T={scoring_result['technical_score']} ({weights['technical']}%), E={scoring_result['experience_score']} ({weights['experience']}%), Overall={scoring_result['overall_score']:.1f}")
            
        except Exception as e:
            # Fallback to rule-based scoring if AI fails
            print(f"AI scoring failed: {str(e)}, using fallback")
            scoring_result = self._fallback_scoring(bid_data, tender_context, weights)
        
        return scoring_result
    
    def _create_scoring_prompt(self, tender_context: Dict[str, Any], bid_data: Dict[str, Any]) -> str:
        """Create a detailed prompt for Gemini to score the bid"""
        
        # Get dynamic requirements and weights
        requirements = tender_context.get('requirements', {})
        weights = requirements.get('scoring_weights', {
            'financial': 40,
            'technical': 40,
            'experience': 20
        })
        key_requirements = requirements.get('key_requirements', ['Quality', 'Experience', 'Price'])
        tender_type = requirements.get('tender_type', 'General')
        
        prompt = f"""You are a procurement evaluation expert. Score this bid for the following tender:

TENDER DETAILS:
- ID: {tender_context['tender_id']}
- Title: {tender_context['title']}
- Department: {tender_context['department']}
- Type: {tender_type}
- Estimated Value: {tender_context.get('tender_value', 'Not specified')}

KEY REQUIREMENTS FOR THIS TENDER:
{chr(10).join(f"- {req}" for req in key_requirements)}

BID DETAILS:
- Bidder: {bid_data['bidder_name']} ({bid_data['bidder_company']})
- Quoted Price: {bid_data['financial_bid']}
- Technical Proposal: {bid_data['technical_proposal']}
- Experience: {bid_data['experience_years']} years
- Similar Projects: {bid_data['similar_projects']}

SCORING CRITERIA (CUSTOMIZED FOR THIS TENDER TYPE):
1. FINANCIAL SCORE ({weights['financial']}% weight):
   - Competitiveness of quoted price
   - Value for money
   - Reasonable pricing (not too low or too high)
   - Score: 0-100

2. TECHNICAL SCORE ({weights['technical']}% weight):
   - Quality of technical proposal
   - Relevant experience (years)
   - Track record (similar projects completed)
   - Technical capability
   - How well it meets KEY REQUIREMENTS above
   - Score: 0-100

3. EXPERIENCE/QUALIFICATION SCORE ({weights['experience']}% weight):
   - GST registration and compliance readiness
   - Company reputation factors
   - Risk assessment
   - Years in business and similar projects
   - Score: 0-100

TASK:
Provide a comprehensive scoring evaluation with the following format:

FINANCIAL_SCORE: [0-100]
FINANCIAL_REASONING: [Brief explanation of financial score]

TECHNICAL_SCORE: [0-100]
TECHNICAL_REASONING: [Brief explanation focusing on how bid meets key requirements]

QUALIFICATION_SCORE: [0-100]
QUALIFICATION_REASONING: [Brief explanation]

OVERALL_SCORE: [Weighted average: Financial*{weights['financial']/100} + Technical*{weights['technical']/100} + Qualification*{weights['experience']/100}]

RECOMMENDATION: [One paragraph recommendation - should this bid be accepted? Why or why not?]

STRENGTHS: [List 2-3 key strengths]
WEAKNESSES: [List 2-3 key weaknesses or concerns]

Be objective, professional, and thorough in your evaluation."""

        return prompt
    
    def _parse_scoring_response(self, ai_response: str, bid_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse Gemini's response into structured scoring data"""
        
        # Extract scores using simple parsing
        financial_score = self._extract_score(ai_response, "FINANCIAL_SCORE")
        technical_score = self._extract_score(ai_response, "TECHNICAL_SCORE")
        qualification_score = self._extract_score(ai_response, "QUALIFICATION_SCORE")
        overall_score = self._extract_score(ai_response, "OVERALL_SCORE")
        
        # If overall score not found, calculate it
        if overall_score == 0 and (financial_score > 0 or technical_score > 0):
            overall_score = int(financial_score * 0.4 + technical_score * 0.4 + qualification_score * 0.2)
        
        # Extract recommendation
        recommendation = self._extract_section(ai_response, "RECOMMENDATION")
        if not recommendation:
            recommendation = "Evaluation completed based on financial and technical criteria."
        
        # Extract strengths and weaknesses
        strengths = self._extract_section(ai_response, "STRENGTHS")
        weaknesses = self._extract_section(ai_response, "WEAKNESSES")
        
        return {
            "financial_score": financial_score,
            "technical_score": technical_score,
            "overall_score": overall_score,
            "recommendation": recommendation[:500],  # Limit length
            "details": {
                "financial_score": financial_score,
                "technical_score": technical_score,
                "qualification_score": qualification_score,
                "overall_score": overall_score,
                "financial_reasoning": self._extract_section(ai_response, "FINANCIAL_REASONING"),
                "technical_reasoning": self._extract_section(ai_response, "TECHNICAL_REASONING"),
                "qualification_reasoning": self._extract_section(ai_response, "QUALIFICATION_REASONING"),
                "strengths": strengths,
                "weaknesses": weaknesses,
                "full_evaluation": ai_response[:1000]  # Store first 1000 chars
            }
        }
    
    def _extract_score(self, text: str, label: str) -> int:
        """Extract a numeric score from text"""
        try:
            # Look for pattern like "FINANCIAL_SCORE: 85"
            import re
            pattern = f"{label}:\\s*(\\d+)"
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                score = int(match.group(1))
                return min(100, max(0, score))  # Clamp between 0-100
        except:
            pass
        return 0
    
    def _extract_section(self, text: str, label: str) -> str:
        """Extract a text section from AI response"""
        try:
            import re
            pattern = f"{label}:\\s*(.+?)(?=\\n[A-Z_]+:|$)"
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                return match.group(1).strip()
        except:
            pass
        return ""
    
    def _fallback_scoring(self, bid_data: Dict[str, Any], tender_context: Dict[str, Any], weights: Dict[str, int] = None) -> Dict[str, Any]:
        """
        Rule-based scoring fallback when AI is unavailable
        """
        # Use provided weights or defaults
        if weights is None:
            weights = {'financial': 40, 'technical': 40, 'experience': 20}
        
        # Financial Score: Based on bid amount (simple heuristic)
        financial_score = 70  # Base score
        try:
            bid_amount = float(bid_data['financial_bid'].replace('₹', '').replace(',', '').replace(' Lakhs', '00000').replace(' Crores', '0000000').strip())
            # Prefer mid-range bids (not too low, not too high)
            if bid_amount > 0:
                financial_score = 75
        except:
            pass
        
        # Technical Score: Based on experience and projects
        technical_score = 50  # Base score
        technical_score += min(20, bid_data['experience_years'] * 2)  # Up to 20 points for experience
        technical_score += min(15, bid_data['similar_projects'] * 3)  # Up to 15 points for projects
        technical_score = min(100, technical_score)
        
        # Qualification Score
        qualification_score = 65  # Base score
        if bid_data.get('bidder_company'):
            qualification_score += 15
        
        # Overall Score (weighted with DYNAMIC weights)
        overall_score = int(
            financial_score * (weights['financial'] / 100) + 
            technical_score * (weights['technical'] / 100) + 
            qualification_score * (weights['experience'] / 100)
        )
        
        recommendation = f"Bid from {bid_data['bidder_company']} scored {overall_score}/100 using {weights['financial']}/{weights['technical']}/{weights['experience']} weighting. "
        if overall_score >= 75:
            recommendation += "Strong candidate with good technical and financial proposal."
        elif overall_score >= 60:
            recommendation += "Acceptable bid but requires careful review."
        else:
            recommendation += "Below threshold - consider with caution."
        
        return {
            "financial_score": financial_score,
            "technical_score": technical_score,
            "experience_score": qualification_score,
            "overall_score": overall_score,
            "recommendation": recommendation,
            "details": {
                "financial_score": financial_score,
                "technical_score": technical_score,
                "qualification_score": qualification_score,
                "overall_score": overall_score,
                "method": "rule_based_fallback",
                "weights_used": weights
            }
        }
