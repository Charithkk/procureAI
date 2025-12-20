"""Google Gemini AI service integration"""
import google.generativeai as genai
from app.config import settings
import json
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)


class GeminiService:
    """Service for interacting with Google Gemini AI"""
    
    def __init__(self):
        # Using Flash Latest (GA) for stability
        self.model = genai.GenerativeModel('models/gemini-flash-latest')
    
    async def extract_tender_info(self, text: str) -> Dict[str, Any]:
        """Extract structured information from tender document"""
        prompt = f"""
You are an AI assistant helping extract structured information from a government tender document.

Extract the following information from the tender document and return it as a JSON object:
{{
    "tender_name": "string",
    "description": "string",
    "tender_date": "YYYY-MM-DD or null",
    "clauses": {{
        "legal_requirements": ["list of legal requirements"],
        "financial_requirements": ["list of financial requirements with amounts"],
        "technical_requirements": ["list of technical requirements"],
        "minimum_turnover": "number or null",
        "minimum_net_worth": "number or null",
        "minimum_experience_years": "number or null",
        "emd_required": true/false,
        "bid_validity_days": "number or null"
    }}
}}

Tender Document:
{text}

Return ONLY the JSON object, no additional text.
"""
        
        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            return json.loads(result_text.strip())
        except Exception as e:
            logger.error(f"Error extracting tender info: {e}")
            return {}
    
    async def extract_bidder_info(self, text: str) -> Dict[str, Any]:
        """Extract structured information from bidder document"""
        prompt = f"""
You are an AI assistant helping extract structured information from a vendor/bidder's proposal document.

Extract the following information and return it as a JSON object:
{{
    "bidder_name": "string",
    "gst_number": "string or null",
    "pan_number": "string or null",
    "cin_number": "string or null",
    "contact_info": {{
        "email": "string or null",
        "phone": "string or null",
        "address": "string or null"
    }},
    "bid_price": "number or null",
    "financial_facts": {{
        "average_annual_turnover": "number or null",
        "net_worth": "number or null",
        "bank_name": "string or null"
    }},
    "technical_facts": {{
        "equipment": ["list of equipment"],
        "certifications": ["list of certifications"],
        "staff_count": "number or null"
    }},
    "experience_facts": {{
        "years_in_business": "number or null",
        "similar_projects": [
            {{
                "project_name": "string",
                "client": "string",
                "value": "number or null",
                "completion_year": "number or null"
            }}
        ]
    }}
}}

Bidder Document:
{text}

Return ONLY the JSON object, no additional text.
"""
        
        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            return json.loads(result_text.strip())
        except Exception as e:
            logger.error(f"Error extracting bidder info: {e}")
            return {}
    
    async def evaluate_compliance(
        self,
        clause_text: str,
        bidder_facts: Dict[str, Any],
        criterion: str
    ) -> Dict[str, Any]:
        """Evaluate compliance against a specific criterion"""
        prompt = f"""
You are an AI assistant evaluating vendor compliance with government tender requirements.

Criterion: {criterion}

Tender Clause/Requirement:
{clause_text}

Bidder Facts:
{json.dumps(bidder_facts, indent=2)}

Evaluate if the bidder is compliant with this requirement. Return a JSON object:
{{
    "status": "PASS" | "FAIL" | "PARTIAL",
    "reasoning": "Clear explanation of why the bidder passed, failed, or partially met the requirement",
    "evidence": "Specific data points from bidder facts that support this decision"
}}

Return ONLY the JSON object, no additional text.
"""
        
        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            return json.loads(result_text.strip())
        except Exception as e:
            logger.error(f"Error evaluating compliance: {e}")
            return {
                "status": "FAIL",
                "reasoning": f"Error during evaluation: {str(e)}",
                "evidence": ""
            }
    
    async def generate_risk_explanation(
        self,
        risk_indicators: List[str],
        risk_score: float
    ) -> str:
        """Generate human-readable risk explanation"""
        prompt = f"""
You are an AI assistant explaining fraud and risk indicators in government procurement.

Risk Score: {risk_score:.2f} (0.0 = low risk, 1.0 = very high risk)

Risk Indicators Found:
{chr(10).join(f"- {indicator}" for indicator in risk_indicators)}

Generate a clear, concise explanation (2-3 sentences) suitable for audit and vigilance bodies explaining why this bidder is flagged as risky. Be specific and professional.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating risk explanation: {e}")
            return "Unable to generate risk explanation due to technical error."
    
    async def generate_bidder_explanation(
        self,
        bidder_data: Dict[str, Any],
        compliance_data: Dict[str, Any],
        risk_data: Dict[str, Any],
        external_data: Dict[str, Any]
    ) -> str:
        """Generate comprehensive explanation for bidder selection/rejection"""
        prompt = f"""
You are an AI assistant generating audit-ready explanations for government tender decisions.

Generate a comprehensive explanation for why this bidder was selected, rejected, or flagged.

Bidder Information:
{json.dumps(bidder_data, indent=2)}

Compliance Results:
{json.dumps(compliance_data, indent=2)}

Risk Assessment:
{json.dumps(risk_data, indent=2)}

External Verification:
{json.dumps(external_data, indent=2)}

Generate a clear, professional explanation that:
1. States the overall decision (qualified/not qualified)
2. Summarizes key compliance findings
3. Highlights any risk or fraud concerns
4. References specific rules/clauses
5. Is suitable for RTI requests and audit review

Keep it concise but complete (3-5 paragraphs).
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating explanation: {e}")
            return "Unable to generate explanation due to technical error."

    async def evaluate_tender_match(
        self,
        tender_data: Dict[str, Any],
        policies_text: str,
        document_text: str = ""
    ) -> Dict[str, Any]:
        """Evaluate if a tender matches internal policies"""
        prompt = f"""
You are the Chief Strategy Officer for a construction and IT contracting firm.
Your job is to screen incoming government tenders against our Internal Policy Database to decide if we should bid (ACCEPT) or skip (REJECT).

Internal Policies:
{policies_text}

Tender Metadata:
{json.dumps(tender_data, indent=2)}

Tender Document Content (Excerpt):
{document_text[:50000]} 

Task:
1. Analyze the tender metadata AND document content against EVERY policy.
2. Decide strictly: ACCEPT or REJECT.
3. Provide a reasoning.
4. Calculate a "risk_score" (0-100) based on complexity, fuzzy requirements, or policy deviations.
2. Decide strictly: ACCEPT or REJECT. (Use NEEDS_REVIEW only if critical info is missing).
3. Provide a reasoning.

Return JSON ONLY:
{{
    "status": "ACCEPT" | "REJECT" | "NEEDS_REVIEW",
    "reasoning": "Clear explanation citing specific policies.",
    "risk_score": number (0-100, where 100 is high risk/rejection certainty),
    "matched_policies": ["List of Policy Headers matched or violated"]
}}
"""
        
        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Remove markdown code blocks
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            return json.loads(result_text.strip())
        except Exception as e:
            logger.error(f"Error evaluating tender match: {e}")
            return {
                "status": "NEEDS_REVIEW",
                "reasoning": f"AI Evaluation Failed: {str(e)}",
                "risk_score": 50,
                "matched_policies": []
            }



# Singleton instance
gemini_service = GeminiService()
