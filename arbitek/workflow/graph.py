"""LangGraph workflow graph construction"""

from langgraph.graph import StateGraph, END
from typing import Literal

from .state import WorkflowState
from .nodes import (
    risk_validator_node,
    compliance_checker_node,
    supabase_persistor_node,
    alert_manager_node,
    telemetry_node
)


def should_continue_after_compliance(state: WorkflowState) -> Literal["persist", "end"]:
    """
    Conditional edge: decide whether to persist based on compliance status
    """
    compliance_status = state.get("compliance_status")
    
    # If compliance failed critically, skip persistence and go to telemetry
    if compliance_status == "failed":
        return "end"
    
    # Otherwise, proceed to persistence
    return "persist"


def should_send_alerts(state: WorkflowState) -> Literal["alert", "telemetry"]:
    """
    Conditional edge: decide whether to send alerts
    """
    risk_level = state.get("risk_level")
    compliance_status = state.get("compliance_status")
    
    # Send alerts for high/critical risk or compliance issues
    if risk_level in ["high", "critical"] or compliance_status in ["failed", "review_required"]:
        return "alert"
    
    # Otherwise skip to telemetry
    return "telemetry"


def create_workflow_graph() -> StateGraph:
    """
    Create the LangGraph workflow graph
    
    Graph structure:
    [Input] → [Risk Validator] → [Compliance Checker] → [Supabase Persistor] 
            → [Alert Manager] → [Telemetry] → [End]
    
    With conditional edges:
    - After Compliance: skip persistence if failed
    - After Persistence: send alerts only if needed
    """
    
    # Initialize the graph with WorkflowState
    workflow = StateGraph(WorkflowState)
    
    # Add nodes
    workflow.add_node("risk_validator", risk_validator_node)
    workflow.add_node("compliance_checker", compliance_checker_node)
    workflow.add_node("supabase_persistor", supabase_persistor_node)
    workflow.add_node("alert_manager", alert_manager_node)
    workflow.add_node("telemetry", telemetry_node)
    
    # Set entry point
    workflow.set_entry_point("risk_validator")
    
    # Add edges
    # Risk Validator → Compliance Checker
    workflow.add_edge("risk_validator", "compliance_checker")
    
    # Compliance Checker → Conditional (persist or skip)
    workflow.add_conditional_edges(
        "compliance_checker",
        should_continue_after_compliance,
        {
            "persist": "supabase_persistor",
            "end": "telemetry"
        }
    )
    
    # Supabase Persistor → Conditional (alert or skip)
    workflow.add_conditional_edges(
        "supabase_persistor",
        should_send_alerts,
        {
            "alert": "alert_manager",
            "telemetry": "telemetry"
        }
    )
    
    # Alert Manager → Telemetry
    workflow.add_edge("alert_manager", "telemetry")
    
    # Telemetry → End
    workflow.add_edge("telemetry", END)
    
    return workflow


def compile_workflow():
    """Compile the workflow graph for execution"""
    graph = create_workflow_graph()
    return graph.compile(checkpointer=None)
