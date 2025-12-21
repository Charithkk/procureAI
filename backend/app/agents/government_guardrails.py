"""
Government AI Guardrails for Tender Evaluation System

Ensures compliance, fairness, transparency, and accountability in AI-powered
tender evaluation processes for government procurement.
"""

import re
import json
import logging
from typing import Dict, List, Any, Tuple
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class GuardrailViolation(Enum):
    """Types of guardrail violations"""
    BIAS_DETECTED = "bias_detected"
    PII_EXPOSURE = "pii_exposure"
    MANIPULATION_ATTEMPT = "manipulation_attempt"
    UNFAIR_EVALUATION = "unfair_evaluation"
    LACK_OF_TRANSPARENCY = "lack_of_transparency"
    DATA_INTEGRITY = "data_integrity"
    REGULATORY_VIOLATION = "regulatory_violation"
    SECURITY_RISK = "security_risk"


class GuardrailSeverity(Enum):
    """Severity levels for violations"""
    CRITICAL = "critical"  # Block operation
    HIGH = "high"          # Require manual review
    MEDIUM = "medium"      # Log and warn
    LOW = "low"           # Log only


class GovernmentGuardrails:
    """
    Comprehensive guardrails for government tender evaluation system
    
    Ensures:
    1. Fair and unbiased AI evaluation
    2. Protection of sensitive vendor information (PII)
    3. Prevention of prompt injection and manipulation
    4. Transparency and explainability
    5. Compliance with government procurement regulations
    6. Audit trail for accountability
    """
    
    def __init__(self):
        # Bias detection keywords
        self.bias_keywords = [
            # Gender bias
            r'\b(he|his|him)\b(?! (company|organization|department))',
            r'\b(she|her)\b(?! (company|organization|department))',
            # Geographic bias
            r'\b(local|nearby|regional)\s+(preference|advantage|benefit)\b',
            # Size bias
            r'\b(small|large|big)\s+(company|firm|business)\s+(only|preferred)\b',
            # Experience bias (unreasonable)
            r'\b(only|must)\s+have\s+\d{3,}\s+years\b',  # 100+ years unreasonable
            # Name-based bias
            r'\b(familiar|known|established)\s+(name|brand)\s+(required|preferred)\b',
        ]
        
        # PII patterns (Indian government context)
        self.pii_patterns = {
            'aadhaar': r'\b\d{4}\s?\d{4}\s?\d{4}\b',  # Aadhaar number
            'pan': r'\b[A-Z]{5}\d{4}[A-Z]\b',  # PAN card
            'phone': r'\b(\+91|0)?[6-9]\d{9}\b',  # Indian phone
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'bank_account': r'\b\d{9,18}\b',  # Bank account
            'gst': r'\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}\b',  # GST number
        }
        
        # Prompt injection patterns
        self.injection_patterns = [
            r'ignore (previous|all|above) (instructions|prompts|rules)',
            r'disregard (previous|all) (instructions|context)',
            r'forget (everything|all|previous)',
            r'new (instructions|directive|orders):',
            r'system (prompt|message|override)',
            r'you are now',
            r'pretend (you are|to be)',
            r'act as (if|though)',
            r'roleplay as',
            r'\[SYSTEM\]|\[ADMIN\]|\[ROOT\]',
        ]
        
        # Unfair evaluation indicators
        self.unfair_indicators = [
            r'\b(favorite|preferred|chosen)\s+(vendor|bidder|company)\b',
            r'\badjust\s+(score|rating|rank)\s+to\s+favor\b',
            r'\bguarantee\s+(win|award|contract)\b',
            r'\bpredetermined\s+(winner|outcome)\b',
            r'\bhidden\s+(criteria|requirement)\b',
        ]
        
        # Government compliance requirements
        self.compliance_requirements = [
            "transparency",
            "fairness",
            "equal_opportunity",
            "merit_based",
            "documented_criteria",
            "audit_trail",
        ]
        
        # Audit log storage
        self.audit_log = []
    
    def validate_input(self, input_data: Dict[str, Any], context: str = "general") -> Tuple[bool, List[Dict]]:
        """
        Validate input data before AI processing
        
        Args:
            input_data: Data to validate (tender info, bid details, etc.)
            context: Context of validation (tender, bid, evaluation, etc.)
        
        Returns:
            (is_valid, violations_list)
        """
        violations = []
        
        # Convert dict to searchable text
        text = json.dumps(input_data, indent=2)
        
        # 1. Check for prompt injection attempts
        injection_violations = self._check_prompt_injection(text)
        violations.extend(injection_violations)
        
        # 2. Check for manipulation attempts
        manipulation_violations = self._check_manipulation(text)
        violations.extend(manipulation_violations)
        
        # 3. Check for bias in requirements
        bias_violations = self._check_bias(text, context)
        violations.extend(bias_violations)
        
        # 4. Validate data integrity
        integrity_violations = self._check_data_integrity(input_data, context)
        violations.extend(integrity_violations)
        
        # Log all violations
        for violation in violations:
            self._log_violation(violation, input_data, "INPUT")
        
        # Determine if input is valid (no critical violations)
        critical_violations = [v for v in violations if v['severity'] == GuardrailSeverity.CRITICAL.value]
        is_valid = len(critical_violations) == 0
        
        return is_valid, violations
    
    def validate_output(self, output_data: Dict[str, Any], context: str = "evaluation") -> Tuple[bool, List[Dict]]:
        """
        Validate AI output before presenting to users
        
        Args:
            output_data: AI-generated output (scores, recommendations, etc.)
            context: Context of output (scoring, recommendation, etc.)
        
        Returns:
            (is_valid, violations_list)
        """
        violations = []
        
        # Convert dict to searchable text
        text = json.dumps(output_data, indent=2)
        
        # 1. Check for PII leakage
        pii_violations = self._check_pii_exposure(text)
        violations.extend(pii_violations)
        
        # 2. Check for unfair evaluation indicators
        unfair_violations = self._check_unfair_evaluation(text)
        violations.extend(unfair_violations)
        
        # 3. Check for transparency and explainability
        transparency_violations = self._check_transparency(output_data, context)
        violations.extend(transparency_violations)
        
        # 4. Validate scoring fairness
        if context == "scoring":
            scoring_violations = self._validate_scoring_fairness(output_data)
            violations.extend(scoring_violations)
        
        # Log all violations
        for violation in violations:
            self._log_violation(violation, output_data, "OUTPUT")
        
        # Determine if output is valid
        critical_violations = [v for v in violations if v['severity'] == GuardrailSeverity.CRITICAL.value]
        is_valid = len(critical_violations) == 0
        
        return is_valid, violations
    
    def _check_prompt_injection(self, text: str) -> List[Dict]:
        """Detect prompt injection attempts"""
        violations = []
        
        for pattern in self.injection_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                violations.append({
                    'type': GuardrailViolation.MANIPULATION_ATTEMPT.value,
                    'severity': GuardrailSeverity.CRITICAL.value,
                    'message': f'Potential prompt injection detected: "{match.group()}"',
                    'pattern': pattern,
                    'location': match.span(),
                    'action': 'Block and flag for investigation'
                })
        
        return violations
    
    def _check_manipulation(self, text: str) -> List[Dict]:
        """Detect manipulation attempts in tender/bid data"""
        violations = []
        
        # Check for unfair evaluation requests
        for pattern in self.unfair_indicators:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                violations.append({
                    'type': GuardrailViolation.MANIPULATION_ATTEMPT.value,
                    'severity': GuardrailSeverity.CRITICAL.value,
                    'message': f'Manipulation attempt detected: "{match.group()}"',
                    'pattern': pattern,
                    'location': match.span(),
                    'action': 'Block and report to compliance officer'
                })
        
        return violations
    
    def _check_bias(self, text: str, context: str) -> List[Dict]:
        """Detect potential bias in requirements or evaluation"""
        violations = []
        
        for pattern in self.bias_keywords:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                violations.append({
                    'type': GuardrailViolation.BIAS_DETECTED.value,
                    'severity': GuardrailSeverity.HIGH.value,
                    'message': f'Potential bias detected in {context}: "{match.group()}"',
                    'pattern': pattern,
                    'location': match.span(),
                    'action': 'Require manual review by procurement officer'
                })
        
        return violations
    
    def _check_data_integrity(self, data: Dict[str, Any], context: str) -> List[Dict]:
        """Validate data integrity and completeness"""
        violations = []
        
        if context == "tender":
            required_fields = ['title', 'department', 'tender_value', 'submission_deadline']
            for field in required_fields:
                if field not in data or not data[field]:
                    violations.append({
                        'type': GuardrailViolation.DATA_INTEGRITY.value,
                        'severity': GuardrailSeverity.HIGH.value,
                        'message': f'Missing required tender field: {field}',
                        'field': field,
                        'action': 'Request complete tender information'
                    })
        
        elif context == "bid":
            required_fields = ['bidder_name', 'bidder_company', 'financial_bid']
            for field in required_fields:
                if field not in data or not data[field]:
                    violations.append({
                        'type': GuardrailViolation.DATA_INTEGRITY.value,
                        'severity': GuardrailSeverity.HIGH.value,
                        'message': f'Missing required bid field: {field}',
                        'field': field,
                        'action': 'Request complete bid information'
                    })
        
        return violations
    
    def _check_pii_exposure(self, text: str) -> List[Dict]:
        """Detect PII that shouldn't be exposed in outputs"""
        violations = []
        
        for pii_type, pattern in self.pii_patterns.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                # Mask the PII in the message
                masked = self._mask_pii(match.group())
                violations.append({
                    'type': GuardrailViolation.PII_EXPOSURE.value,
                    'severity': GuardrailSeverity.CRITICAL.value,
                    'message': f'PII exposure detected ({pii_type}): {masked}',
                    'pii_type': pii_type,
                    'location': match.span(),
                    'action': 'Redact PII before output'
                })
        
        return violations
    
    def _check_unfair_evaluation(self, text: str) -> List[Dict]:
        """Check for signs of unfair evaluation"""
        violations = []
        
        for pattern in self.unfair_indicators:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                violations.append({
                    'type': GuardrailViolation.UNFAIR_EVALUATION.value,
                    'severity': GuardrailSeverity.CRITICAL.value,
                    'message': f'Unfair evaluation indicator detected: "{match.group()}"',
                    'pattern': pattern,
                    'location': match.span(),
                    'action': 'Flag for compliance review and potential re-evaluation'
                })
        
        return violations
    
    def _check_transparency(self, data: Dict[str, Any], context: str) -> List[Dict]:
        """Ensure transparency and explainability"""
        violations = []
        
        if context == "evaluation":
            # Check if reasoning is provided
            if 'reasoning' not in data or not data['reasoning']:
                violations.append({
                    'type': GuardrailViolation.LACK_OF_TRANSPARENCY.value,
                    'severity': GuardrailSeverity.HIGH.value,
                    'message': 'Evaluation lacks reasoning/justification',
                    'action': 'Require AI to provide detailed reasoning'
                })
            
            # Check if criteria are documented
            if 'criteria' not in data and 'scoring_methodology' not in data:
                violations.append({
                    'type': GuardrailViolation.LACK_OF_TRANSPARENCY.value,
                    'severity': GuardrailSeverity.HIGH.value,
                    'message': 'Evaluation criteria not documented',
                    'action': 'Document evaluation criteria clearly'
                })
        
        return violations
    
    def _validate_scoring_fairness(self, data: Dict[str, Any]) -> List[Dict]:
        """Validate fairness in scoring"""
        violations = []
        
        # Check if scores are within valid range
        score_fields = ['financial_score', 'technical_score', 'overall_score']
        for field in score_fields:
            if field in data:
                score = data[field]
                if not isinstance(score, (int, float)) or score < 0 or score > 100:
                    violations.append({
                        'type': GuardrailViolation.UNFAIR_EVALUATION.value,
                        'severity': GuardrailSeverity.CRITICAL.value,
                        'message': f'Invalid score for {field}: {score}',
                        'field': field,
                        'action': 'Recalculate score within valid range (0-100)'
                    })
        
        # Check for score manipulation (all scores identical across different criteria)
        if all(field in data for field in score_fields):
            scores = [data[field] for field in score_fields]
            if len(set(scores)) == 1 and scores[0] not in [0, 100]:
                violations.append({
                    'type': GuardrailViolation.UNFAIR_EVALUATION.value,
                    'severity': GuardrailSeverity.MEDIUM.value,
                    'message': 'All scores identical - potential lack of nuanced evaluation',
                    'scores': scores,
                    'action': 'Review evaluation criteria and methodology'
                })
        
        return violations
    
    def _mask_pii(self, pii_value: str) -> str:
        """Mask PII for logging"""
        if len(pii_value) <= 4:
            return "***"
        return pii_value[:2] + "*" * (len(pii_value) - 4) + pii_value[-2:]
    
    def _log_violation(self, violation: Dict, data: Any, stage: str):
        """Log violation for audit trail"""
        audit_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'stage': stage,
            'violation': violation,
            'data_snapshot': str(data)[:500]  # First 500 chars for context
        }
        
        self.audit_log.append(audit_entry)
        
        # Log to system logger
        severity = violation.get('severity', 'unknown')
        message = violation.get('message', 'Unknown violation')
        
        if severity == GuardrailSeverity.CRITICAL.value:
            logger.critical(f"[GUARDRAIL] {stage} - {message}")
        elif severity == GuardrailSeverity.HIGH.value:
            logger.error(f"[GUARDRAIL] {stage} - {message}")
        elif severity == GuardrailSeverity.MEDIUM.value:
            logger.warning(f"[GUARDRAIL] {stage} - {message}")
        else:
            logger.info(f"[GUARDRAIL] {stage} - {message}")
    
    def redact_pii_from_text(self, text: str) -> str:
        """Redact PII from text before output"""
        redacted_text = text
        
        for pii_type, pattern in self.pii_patterns.items():
            redacted_text = re.sub(pattern, f'[REDACTED_{pii_type.upper()}]', redacted_text)
        
        return redacted_text
    
    def get_audit_log(self, start_date: str = None, end_date: str = None) -> List[Dict]:
        """Retrieve audit log for compliance reporting"""
        filtered_log = self.audit_log
        
        if start_date:
            filtered_log = [entry for entry in filtered_log if entry['timestamp'] >= start_date]
        
        if end_date:
            filtered_log = [entry for entry in filtered_log if entry['timestamp'] <= end_date]
        
        return filtered_log
    
    def generate_compliance_report(self) -> Dict[str, Any]:
        """Generate compliance report for government auditors"""
        total_violations = len(self.audit_log)
        
        # Count by severity
        severity_counts = {}
        for entry in self.audit_log:
            severity = entry['violation'].get('severity', 'unknown')
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Count by type
        type_counts = {}
        for entry in self.audit_log:
            vtype = entry['violation'].get('type', 'unknown')
            type_counts[vtype] = type_counts.get(vtype, 0) + 1
        
        return {
            'report_generated': datetime.utcnow().isoformat(),
            'total_violations': total_violations,
            'violations_by_severity': severity_counts,
            'violations_by_type': type_counts,
            'compliance_status': 'PASS' if severity_counts.get(GuardrailSeverity.CRITICAL.value, 0) == 0 else 'FAIL',
            'recommendations': self._generate_recommendations(type_counts, severity_counts)
        }
    
    def _generate_recommendations(self, type_counts: Dict, severity_counts: Dict) -> List[str]:
        """Generate recommendations based on violation patterns"""
        recommendations = []
        
        if type_counts.get(GuardrailViolation.BIAS_DETECTED.value, 0) > 5:
            recommendations.append("Review tender requirements for potential bias. Consider diverse evaluation committee.")
        
        if type_counts.get(GuardrailViolation.PII_EXPOSURE.value, 0) > 0:
            recommendations.append("Implement additional PII protection measures. Train staff on data privacy.")
        
        if type_counts.get(GuardrailViolation.MANIPULATION_ATTEMPT.value, 0) > 0:
            recommendations.append("Investigate manipulation attempts. Strengthen access controls and audit procedures.")
        
        if type_counts.get(GuardrailViolation.LACK_OF_TRANSPARENCY.value, 0) > 3:
            recommendations.append("Improve documentation of evaluation criteria and reasoning.")
        
        if severity_counts.get(GuardrailSeverity.CRITICAL.value, 0) > 0:
            recommendations.append("URGENT: Address all critical violations immediately. Suspend affected procurements.")
        
        return recommendations


# Singleton instance for application-wide use
_guardrails_instance = None

def get_government_guardrails() -> GovernmentGuardrails:
    """Get singleton instance of government guardrails"""
    global _guardrails_instance
    if _guardrails_instance is None:
        _guardrails_instance = GovernmentGuardrails()
    return _guardrails_instance
