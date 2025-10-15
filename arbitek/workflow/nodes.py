"""LangGraph workflow nodes implementation"""

import time
import structlog
from typing import Dict, Any
from datetime import datetime

from .state import WorkflowState
from ..vlm.client import VLMClient
from ..db_clients.supabase_client import SupabaseClient
from ..db_clients.redis_client import RedisClient
from ..monitoring.alerts import AlertManager

logger = structlog.get_logger()


async def risk_validator_node(state: WorkflowState) -> WorkflowState:
    """
    Risk Validator Node
    Analyzes input data and VLM results to compute risk scores
    """
    start_time = time.time()
    logger.info("risk_validator_node.start", task_id=state["task_id"])
    
    try:
        # Extract relevant data
        input_data = state["input_data"]
        vlm_results = state.get("vlm_results", {})
        
        # Risk scoring logic
        risk_score = 0.0
        risk_factors = []
        
        # Check for high-value transactions
        if "amount" in input_data and input_data["amount"] > 10000:
            risk_score += 0.3
            risk_factors.append("high_value_transaction")
        
        # Check for suspicious patterns from VLM
        if vlm_results and "anomalies" in vlm_results:
            risk_score += 0.4
            risk_factors.append("vlm_anomaly_detected")
        
        # Check for blacklisted entities
        if "entities" in vlm_results:
            for entity in vlm_results["entities"]:
                if entity.get("blacklisted", False):
                    risk_score += 0.5
                    risk_factors.append(f"blacklisted_entity_{entity['name']}")
        
        # Determine risk level
        if risk_score >= 0.7:
            risk_level = "critical"
        elif risk_score >= 0.5:
            risk_level = "high"
        elif risk_score >= 0.3:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Update state
        state["risk_score"] = risk_score
        state["risk_level"] = risk_level
        state["risk_factors"] = risk_factors
        state["risk_validated"] = True
        
        # Record metrics
        elapsed = time.time() - start_time
        state["node_metrics"]["risk_validator"] = {
            "duration_ms": elapsed * 1000,
            "timestamp": datetime.utcnow().isoformat(),
            "risk_score": risk_score,
            "risk_level": risk_level
        }
        
        logger.info(
            "risk_validator_node.complete",
            task_id=state["task_id"],
            risk_score=risk_score,
            risk_level=risk_level,
            duration_ms=elapsed * 1000
        )
        
    except Exception as e:
        logger.error("risk_validator_node.error", task_id=state["task_id"], error=str(e))
        state["errors"].append({
            "node": "risk_validator",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        })
        state["risk_validated"] = False
    
    return state


async def compliance_checker_node(state: WorkflowState) -> WorkflowState:
    """
    Compliance Checker Node
    Validates data against compliance rules and regulations
    """
    start_time = time.time()
    logger.info("compliance_checker_node.start", task_id=state["task_id"])
    
    try:
        input_data = state["input_data"]
        risk_level = state.get("risk_level", "low")
        
        compliance_issues = []
        
        # Check for required fields
        required_fields = ["user_id", "timestamp", "type"]
        for field in required_fields:
            if field not in input_data:
                compliance_issues.append({
                    "type": "missing_field",
                    "field": field,
                    "severity": "high"
                })
        
        # Check for PII handling
        if "pii_data" in input_data and not input_data.get("pii_masked", False):
            compliance_issues.append({
                "type": "pii_not_masked",
                "severity": "critical",
                "message": "PII data must be masked before processing"
            })
        
        # High-risk transactions require additional approval
        if risk_level in ["high", "critical"]:
            if not input_data.get("approval_token"):
                compliance_issues.append({
                    "type": "approval_required",
                    "severity": "high",
                    "message": f"Risk level {risk_level} requires approval"
                })
        
        # Determine compliance status
        critical_issues = [i for i in compliance_issues if i["severity"] == "critical"]
        high_issues = [i for i in compliance_issues if i["severity"] == "high"]
        
        if critical_issues:
            compliance_status = "failed"
        elif high_issues:
            compliance_status = "review_required"
        else:
            compliance_status = "passed"
        
        # Update state
        state["compliance_status"] = compliance_status
        state["compliance_issues"] = compliance_issues
        state["compliance_checked"] = True
        
        # Record metrics
        elapsed = time.time() - start_time
        state["node_metrics"]["compliance_checker"] = {
            "duration_ms": elapsed * 1000,
            "timestamp": datetime.utcnow().isoformat(),
            "compliance_status": compliance_status,
            "issues_count": len(compliance_issues)
        }
        
        logger.info(
            "compliance_checker_node.complete",
            task_id=state["task_id"],
            compliance_status=compliance_status,
            issues_count=len(compliance_issues),
            duration_ms=elapsed * 1000
        )
        
    except Exception as e:
        logger.error("compliance_checker_node.error", task_id=state["task_id"], error=str(e))
        state["errors"].append({
            "node": "compliance_checker",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        })
        state["compliance_checked"] = False
    
    return state


async def supabase_persistor_node(state: WorkflowState) -> WorkflowState:
    """
    Supabase Persistor Node
    Persists workflow state and results to Supabase
    """
    start_time = time.time()
    logger.info("supabase_persistor_node.start", task_id=state["task_id"])
    
    try:
        supabase_client = SupabaseClient()
        
        # Prepare data for persistence
        task_record = {
            "task_id": state["task_id"],
            "task_type": state["task_type"],
            "user_id": state.get("user_id"),
            "session_id": state.get("session_id"),
            "input_data": state["input_data"],
            "risk_score": state.get("risk_score"),
            "risk_level": state.get("risk_level"),
            "risk_factors": state.get("risk_factors"),
            "compliance_status": state.get("compliance_status"),
            "compliance_issues": state.get("compliance_issues"),
            "status": state["status"],
            "created_at": state["timestamp"],
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Insert into tasks table
        result = await supabase_client.insert_task(task_record)
        
        if result:
            state["persisted"] = True
            state["database_id"] = result.get("id")
            
            # Also log to compliance_logs if there are issues
            if state.get("compliance_issues"):
                await supabase_client.insert_compliance_log({
                    "task_id": state["task_id"],
                    "compliance_status": state["compliance_status"],
                    "issues": state["compliance_issues"],
                    "timestamp": datetime.utcnow().isoformat()
                })
            
            # Store risk scores
            if state.get("risk_score") is not None:
                await supabase_client.insert_risk_score({
                    "task_id": state["task_id"],
                    "score": state["risk_score"],
                    "level": state["risk_level"],
                    "factors": state["risk_factors"],
                    "timestamp": datetime.utcnow().isoformat()
                })
        
        # Record metrics
        elapsed = time.time() - start_time
        state["node_metrics"]["supabase_persistor"] = {
            "duration_ms": elapsed * 1000,
            "timestamp": datetime.utcnow().isoformat(),
            "persisted": state["persisted"]
        }
        
        logger.info(
            "supabase_persistor_node.complete",
            task_id=state["task_id"],
            database_id=state.get("database_id"),
            duration_ms=elapsed * 1000
        )
        
    except Exception as e:
        logger.error("supabase_persistor_node.error", task_id=state["task_id"], error=str(e))
        state["errors"].append({
            "node": "supabase_persistor",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        })
        state["persisted"] = False
    
    return state


async def alert_manager_node(state: WorkflowState) -> WorkflowState:
    """
    Alert Manager Node
    Sends alerts based on risk level and compliance status
    """
    start_time = time.time()
    logger.info("alert_manager_node.start", task_id=state["task_id"])
    
    try:
        alert_manager = AlertManager()
        alert_channels = []
        
        # Determine if alerts should be sent
        should_alert = False
        alert_priority = "low"
        
        # Critical risk or compliance failure triggers alerts
        if state.get("risk_level") == "critical":
            should_alert = True
            alert_priority = "critical"
        elif state.get("risk_level") == "high":
            should_alert = True
            alert_priority = "high"
        
        if state.get("compliance_status") == "failed":
            should_alert = True
            alert_priority = "critical"
        elif state.get("compliance_status") == "review_required":
            should_alert = True
            if alert_priority != "critical":
                alert_priority = "medium"
        
        if should_alert:
            alert_data = {
                "task_id": state["task_id"],
                "task_type": state["task_type"],
                "risk_level": state.get("risk_level"),
                "risk_score": state.get("risk_score"),
                "compliance_status": state.get("compliance_status"),
                "compliance_issues": state.get("compliance_issues"),
                "priority": alert_priority,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Send alerts through configured channels
            sent_channels = await alert_manager.send_alert(alert_data)
            alert_channels.extend(sent_channels)
        
        state["alerts_sent"] = should_alert
        state["alert_channels"] = alert_channels
        
        # Record metrics
        elapsed = time.time() - start_time
        state["node_metrics"]["alert_manager"] = {
            "duration_ms": elapsed * 1000,
            "timestamp": datetime.utcnow().isoformat(),
            "alerts_sent": should_alert,
            "channels": alert_channels
        }
        
        logger.info(
            "alert_manager_node.complete",
            task_id=state["task_id"],
            alerts_sent=should_alert,
            channels=alert_channels,
            duration_ms=elapsed * 1000
        )
        
    except Exception as e:
        logger.error("alert_manager_node.error", task_id=state["task_id"], error=str(e))
        state["errors"].append({
            "node": "alert_manager",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        })
    
    return state


async def telemetry_node(state: WorkflowState) -> WorkflowState:
    """
    Telemetry & Feedback Loop Node
    Collects metrics and provides feedback for system improvement
    """
    start_time = time.time()
    logger.info("telemetry_node.start", task_id=state["task_id"])
    
    try:
        redis_client = RedisClient()
        
        # Calculate total workflow duration
        workflow_start = datetime.fromisoformat(state["timestamp"])
        workflow_end = datetime.utcnow()
        total_duration = (workflow_end - workflow_start).total_seconds()
        
        # Aggregate node metrics
        node_durations = {
            node: metrics.get("duration_ms", 0)
            for node, metrics in state["node_metrics"].items()
        }
        
        # Determine final status
        if state["errors"]:
            state["status"] = "failed"
        elif state.get("compliance_status") == "failed":
            state["status"] = "failed"
        elif state.get("persisted", False):
            state["status"] = "completed"
        else:
            state["status"] = "processing"
        
        # Build result summary
        state["result"] = {
            "task_id": state["task_id"],
            "status": state["status"],
            "risk_assessment": {
                "score": state.get("risk_score"),
                "level": state.get("risk_level"),
                "factors": state.get("risk_factors")
            },
            "compliance": {
                "status": state.get("compliance_status"),
                "issues_count": len(state.get("compliance_issues", []))
            },
            "persisted": state.get("persisted", False),
            "database_id": state.get("database_id"),
            "alerts_sent": state.get("alerts_sent", False),
            "total_duration_seconds": total_duration,
            "node_durations_ms": node_durations,
            "errors": state["errors"]
        }
        
        # Store telemetry in Redis for real-time monitoring
        await redis_client.store_telemetry(state["task_id"], {
            "timestamp": datetime.utcnow().isoformat(),
            "task_type": state["task_type"],
            "status": state["status"],
            "duration": total_duration,
            "node_metrics": state["node_metrics"],
            "errors": state["errors"]
        })
        
        # Record metrics
        elapsed = time.time() - start_time
        state["node_metrics"]["telemetry"] = {
            "duration_ms": elapsed * 1000,
            "timestamp": datetime.utcnow().isoformat(),
            "total_workflow_duration": total_duration
        }
        
        logger.info(
            "telemetry_node.complete",
            task_id=state["task_id"],
            final_status=state["status"],
            total_duration=total_duration,
            duration_ms=elapsed * 1000
        )
        
    except Exception as e:
        logger.error("telemetry_node.error", task_id=state["task_id"], error=str(e))
        state["errors"].append({
            "node": "telemetry",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        })
    
    return state
