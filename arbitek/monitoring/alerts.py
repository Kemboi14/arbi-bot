"""Alert management for compliance and risk notifications"""

from typing import Dict, Any, List
import httpx
import structlog
from datetime import datetime

from ..config import settings

logger = structlog.get_logger()


class AlertManager:
    """
    Alert Manager for sending notifications via:
    - Slack webhooks
    - Email (future implementation)
    - Other channels as needed
    """
    
    def __init__(self):
        self.slack_webhook_url = settings.slack_webhook_url
        self.alert_email = settings.alert_email
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def send_alert(self, alert_data: Dict[str, Any]) -> List[str]:
        """
        Send alert through configured channels
        
        Args:
            alert_data: Alert information including priority, message, etc.
        
        Returns:
            List of channels where alert was successfully sent
        """
        sent_channels = []
        
        # Send to Slack if configured
        if self.slack_webhook_url:
            success = await self._send_slack_alert(alert_data)
            if success:
                sent_channels.append("slack")
        
        # Send to Email if configured
        if self.alert_email:
            success = await self._send_email_alert(alert_data)
            if success:
                sent_channels.append("email")
        
        logger.info(
            "alert_manager.send_alert",
            task_id=alert_data.get("task_id"),
            priority=alert_data.get("priority"),
            channels=sent_channels
        )
        
        return sent_channels
    
    async def _send_slack_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Send alert to Slack"""
        try:
            priority = alert_data.get("priority", "medium")
            task_id = alert_data.get("task_id")
            risk_level = alert_data.get("risk_level")
            compliance_status = alert_data.get("compliance_status")
            
            # Build Slack message
            color = self._get_priority_color(priority)
            
            message = {
                "attachments": [
                    {
                        "color": color,
                        "title": f"🚨 Alert: {priority.upper()} Priority",
                        "fields": [
                            {
                                "title": "Task ID",
                                "value": task_id,
                                "short": True
                            },
                            {
                                "title": "Priority",
                                "value": priority.upper(),
                                "short": True
                            },
                            {
                                "title": "Risk Level",
                                "value": risk_level or "N/A",
                                "short": True
                            },
                            {
                                "title": "Compliance Status",
                                "value": compliance_status or "N/A",
                                "short": True
                            }
                        ],
                        "footer": "Arbitek Bot Alert System",
                        "ts": int(datetime.utcnow().timestamp())
                    }
                ]
            }
            
            # Add compliance issues if present
            if alert_data.get("compliance_issues"):
                issues_text = "\n".join([
                    f"• {issue.get('type', 'Unknown')}: {issue.get('message', 'No details')}"
                    for issue in alert_data["compliance_issues"][:5]  # Limit to 5
                ])
                message["attachments"][0]["fields"].append({
                    "title": "Compliance Issues",
                    "value": issues_text,
                    "short": False
                })
            
            response = await self.client.post(
                self.slack_webhook_url,
                json=message
            )
            response.raise_for_status()
            
            logger.info("alert_manager.slack_sent", task_id=task_id)
            return True
            
        except Exception as e:
            logger.error("alert_manager.slack_failed", error=str(e))
            return False
    
    async def _send_email_alert(self, alert_data: Dict[str, Any]) -> bool:
        """
        Send alert via email
        
        Placeholder implementation - integrate with email service in production
        """
        try:
            # TODO: Implement email sending via SMTP or email service API
            # For now, just log
            logger.info(
                "alert_manager.email_placeholder",
                task_id=alert_data.get("task_id"),
                to=self.alert_email
            )
            return True
        except Exception as e:
            logger.error("alert_manager.email_failed", error=str(e))
            return False
    
    def _get_priority_color(self, priority: str) -> str:
        """Get Slack color for priority level"""
        colors = {
            "critical": "#FF0000",  # Red
            "high": "#FF6600",      # Orange
            "medium": "#FFCC00",    # Yellow
            "low": "#36A64F"        # Green
        }
        return colors.get(priority, "#808080")  # Gray default
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()
