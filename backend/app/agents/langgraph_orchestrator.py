"""
LangGraph-based Agent Orchestrator for Tender Evaluation
This implements a stateful graph workflow using LangGraph for agent coordination.
NOT CONNECTED TO WEB ROUTES - For demonstration purposes only.
"""

from typing import TypedDict, Annotated, Sequence, List, Dict, Any
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor, ToolInvocation
from langchain.tools import Tool
import operator
import os
from datetime import datetime


class AgentState(TypedDict):
    """State object for the agent graph"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    tender_data: Dict[str, Any]
    compliance_result: Dict[str, Any]
    risk_assessment: Dict[str, Any]
    scoring_result: Dict[str, Any]
    next_agent: str
    final_decision: str


class LangGraphTenderOrchestrator:
    """
    LangGraph-based orchestrator for tender evaluation workflow.
    Implements a graph-based agent workflow with state management.
    """
    
    def __init__(self, gemini_api_key: str = None):
        """Initialize the LangGraph orchestrator"""
        self.api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        
        # Initialize LangChain LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=self.api_key,
            temperature=0.7
        )
        
        # Build the workflow graph
        self.workflow = self._build_workflow()
        self.app = self.workflow.compile()
    
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for tender evaluation"""
        
        # Create the state graph
        workflow = StateGraph(AgentState)
        
        # Add nodes (agents) to the graph
        workflow.add_node("intake", self._intake_node)
        workflow.add_node("compliance_check", self._compliance_node)
        workflow.add_node("risk_assessment", self._risk_node)
        workflow.add_node("scoring", self._scoring_node)
        workflow.add_node("final_decision", self._decision_node)
        
        # Define the workflow edges
        workflow.set_entry_point("intake")
        
        # Conditional routing based on compliance
        workflow.add_conditional_edges(
            "intake",
            self._route_after_intake,
            {
                "compliance_check": "compliance_check",
                "end": END
            }
        )
        
        workflow.add_conditional_edges(
            "compliance_check",
            self._route_after_compliance,
            {
                "risk_assessment": "risk_assessment",
                "final_decision": "final_decision",
                "end": END
            }
        )
        
        workflow.add_edge("risk_assessment", "scoring")
        workflow.add_edge("scoring", "final_decision")
        workflow.add_edge("final_decision", END)
        
        return workflow
    
    # ============ NODE IMPLEMENTATIONS ============
    
    def _intake_node(self, state: AgentState) -> AgentState:
        """Initial intake and tender data processing"""
        print("📥 Intake Node: Processing tender data...")
        
        tender_data = state.get("tender_data", {})
        
        # Create intake message
        intake_message = HumanMessage(
            content=f"""Analyze this tender for initial processing:
            
Tender ID: {tender_data.get('tender_id', 'N/A')}
Title: {tender_data.get('title', 'N/A')}
Department: {tender_data.get('department', 'N/A')}
Value: {tender_data.get('tender_value', 'N/A')}

Provide a brief summary of key points to check."""
        )
        
        # Get LLM response
        response = self.llm.invoke([intake_message])
        
        state["messages"] = [intake_message, AIMessage(content=response.content)]
        state["next_agent"] = "compliance_check"
        
        print(f"✅ Intake complete. Next: {state['next_agent']}")
        return state
    
    def _compliance_node(self, state: AgentState) -> AgentState:
        """Compliance and policy checking"""
        print("📋 Compliance Node: Checking policies...")
        
        tender_data = state.get("tender_data", {})
        
        # Compliance check prompt
        compliance_prompt = f"""Evaluate this tender against compliance policies:

Tender: {tender_data.get('title', 'N/A')}
Department: {tender_data.get('department', 'N/A')}

Check for:
1. Blacklist risk (any red flags?)
2. Policy violations
3. Budget appropriateness
4. Timeline feasibility

Respond with: ACCEPT or REJECT and reasoning."""
        
        compliance_message = HumanMessage(content=compliance_prompt)
        response = self.llm.invoke(state["messages"] + [compliance_message])
        
        # Parse compliance result
        is_compliant = "ACCEPT" in response.content.upper()
        
        state["compliance_result"] = {
            "status": "ACCEPT" if is_compliant else "REJECT",
            "reasoning": response.content,
            "timestamp": datetime.now().isoformat()
        }
        
        state["messages"].append(compliance_message)
        state["messages"].append(AIMessage(content=response.content))
        state["next_agent"] = "risk_assessment" if is_compliant else "final_decision"
        
        print(f"✅ Compliance: {state['compliance_result']['status']}")
        return state
    
    def _risk_node(self, state: AgentState) -> AgentState:
        """Risk assessment using LLM"""
        print("⚠️ Risk Node: Assessing risks...")
        
        tender_data = state.get("tender_data", {})
        
        risk_prompt = f"""Assess risks for this accepted tender:

Tender: {tender_data.get('title', 'N/A')}
Value: {tender_data.get('tender_value', 'N/A')}
Department: {tender_data.get('department', 'N/A')}

Evaluate:
1. Financial risk (0-100 score)
2. Execution risk
3. Reputational risk
4. Overall risk level (LOW/MEDIUM/HIGH)

Provide scores and brief explanations."""
        
        risk_message = HumanMessage(content=risk_prompt)
        response = self.llm.invoke(state["messages"] + [risk_message])
        
        # Extract risk score (simplified)
        import re
        score_match = re.search(r'(\d+)/100', response.content)
        risk_score = int(score_match.group(1)) if score_match else 50
        
        state["risk_assessment"] = {
            "risk_score": risk_score,
            "analysis": response.content,
            "level": "HIGH" if risk_score > 70 else "MEDIUM" if risk_score > 40 else "LOW",
            "timestamp": datetime.now().isoformat()
        }
        
        state["messages"].append(risk_message)
        state["messages"].append(AIMessage(content=response.content))
        state["next_agent"] = "scoring"
        
        print(f"✅ Risk Score: {risk_score}/100 ({state['risk_assessment']['level']})")
        return state
    
    def _scoring_node(self, state: AgentState) -> AgentState:
        """Scoring and ranking for accepted tenders"""
        print("📊 Scoring Node: Evaluating bids...")
        
        tender_data = state.get("tender_data", {})
        risk_data = state.get("risk_assessment", {})
        
        scoring_prompt = f"""Score this tender opportunity:

Tender: {tender_data.get('title', 'N/A')}
Risk Level: {risk_data.get('level', 'UNKNOWN')}

Provide scores for:
1. Strategic Fit (0-100)
2. Profitability Potential (0-100)
3. Execution Feasibility (0-100)
4. Overall Attractiveness (0-100)

Include brief justification for each."""
        
        scoring_message = HumanMessage(content=scoring_prompt)
        response = self.llm.invoke(state["messages"] + [scoring_message])
        
        state["scoring_result"] = {
            "analysis": response.content,
            "timestamp": datetime.now().isoformat()
        }
        
        state["messages"].append(scoring_message)
        state["messages"].append(AIMessage(content=response.content))
        state["next_agent"] = "final_decision"
        
        print("✅ Scoring complete")
        return state
    
    def _decision_node(self, state: AgentState) -> AgentState:
        """Final decision aggregation"""
        print("🎯 Decision Node: Making final recommendation...")
        
        compliance = state.get("compliance_result", {})
        risk = state.get("risk_assessment", {})
        scoring = state.get("scoring_result", {})
        
        decision_prompt = f"""Make a final recommendation based on all analysis:

COMPLIANCE: {compliance.get('status', 'UNKNOWN')}
RISK LEVEL: {risk.get('level', 'UNKNOWN')} ({risk.get('risk_score', 0)}/100)

Provide:
1. Final recommendation (PURSUE / REJECT / CONDITIONAL)
2. Key reasons
3. Next steps
4. Confidence level (0-100%)"""
        
        decision_message = HumanMessage(content=decision_prompt)
        response = self.llm.invoke(state["messages"] + [decision_message])
        
        state["final_decision"] = response.content
        state["messages"].append(decision_message)
        state["messages"].append(AIMessage(content=response.content))
        
        print(f"✅ Final Decision Made")
        return state
    
    # ============ ROUTING FUNCTIONS ============
    
    def _route_after_intake(self, state: AgentState) -> str:
        """Route after intake node"""
        tender_data = state.get("tender_data", {})
        
        # If no tender data, end
        if not tender_data or not tender_data.get("title"):
            return "end"
        
        return "compliance_check"
    
    def _route_after_compliance(self, state: AgentState) -> str:
        """Route after compliance check"""
        compliance = state.get("compliance_result", {})
        
        if compliance.get("status") == "ACCEPT":
            return "risk_assessment"
        elif compliance.get("status") == "REJECT":
            return "final_decision"
        else:
            return "end"
    
    # ============ PUBLIC API ============
    
    def evaluate_tender(self, tender_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a tender through the LangGraph workflow
        
        Args:
            tender_data: Dictionary containing tender information
            
        Returns:
            Complete evaluation result with all agent outputs
        """
        print("\n" + "="*60)
        print("🚀 Starting LangGraph Tender Evaluation")
        print("="*60 + "\n")
        
        # Initialize state
        initial_state = {
            "messages": [],
            "tender_data": tender_data,
            "compliance_result": {},
            "risk_assessment": {},
            "scoring_result": {},
            "next_agent": "intake",
            "final_decision": ""
        }
        
        # Run the workflow
        final_state = self.app.invoke(initial_state)
        
        # Compile results
        result = {
            "tender_id": tender_data.get("tender_id"),
            "tender_title": tender_data.get("title"),
            "workflow_completed": True,
            "compliance": final_state.get("compliance_result", {}),
            "risk_assessment": final_state.get("risk_assessment", {}),
            "scoring": final_state.get("scoring_result", {}),
            "final_decision": final_state.get("final_decision", ""),
            "message_history": [
                {"role": "human" if isinstance(m, HumanMessage) else "ai", 
                 "content": m.content}
                for m in final_state.get("messages", [])
            ]
        }
        
        print("\n" + "="*60)
        print("✅ LangGraph Evaluation Complete")
        print("="*60 + "\n")
        
        return result


# ============ DEMONSTRATION FUNCTION ============

def demonstrate_langgraph():
    """
    Demonstration function showing LangGraph capabilities.
    NOT called by any web routes - for code demonstration only.
    """
    
    # Sample tender data
    sample_tender = {
        "tender_id": "DEMO_2025_001",
        "title": "Construction of Urban Road Network",
        "department": "Roads & Buildings Department",
        "tender_value": "₹15 Crores",
        "description": "Development of 10km urban road network with modern infrastructure"
    }
    
    print("="*70)
    print("LANGGRAPH TENDER EVALUATION DEMONSTRATION")
    print("="*70)
    print("\n⚠️  NOTE: This is a standalone demonstration.")
    print("    LangGraph orchestrator is NOT connected to web routes.\n")
    
    # Initialize orchestrator
    orchestrator = LangGraphTenderOrchestrator()
    
    # Run evaluation
    result = orchestrator.evaluate_tender(sample_tender)
    
    # Display results
    print("\n" + "="*70)
    print("EVALUATION RESULTS")
    print("="*70)
    print(f"\nTender: {result['tender_title']}")
    print(f"Status: {result['compliance']['status']}")
    print(f"Risk Level: {result['risk_assessment'].get('level', 'N/A')}")
    print(f"\nFinal Decision:\n{result['final_decision']}")
    print("\n" + "="*70)
    
    return result


if __name__ == "__main__":
    # Run demonstration when script is executed directly
    demonstrate_langgraph()
