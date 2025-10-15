"""Prometheus metrics collection"""

from prometheus_client import Counter, Histogram, Gauge, Info
import structlog

logger = structlog.get_logger()

# Define Prometheus metrics

# Request metrics
http_requests_total = Counter(
    'arbitek_http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

http_request_duration_seconds = Histogram(
    'arbitek_http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

# Workflow metrics
workflow_executions_total = Counter(
    'arbitek_workflow_executions_total',
    'Total workflow executions',
    ['task_type', 'status']
)

workflow_duration_seconds = Histogram(
    'arbitek_workflow_duration_seconds',
    'Workflow execution duration in seconds',
    ['task_type']
)

# Node metrics
node_executions_total = Counter(
    'arbitek_node_executions_total',
    'Total node executions',
    ['node_name', 'status']
)

node_duration_seconds = Histogram(
    'arbitek_node_duration_seconds',
    'Node execution duration in seconds',
    ['node_name']
)

# Risk metrics
risk_assessments_total = Counter(
    'arbitek_risk_assessments_total',
    'Total risk assessments',
    ['risk_level']
)

risk_score_gauge = Gauge(
    'arbitek_risk_score',
    'Current risk score',
    ['task_id']
)

# Compliance metrics
compliance_checks_total = Counter(
    'arbitek_compliance_checks_total',
    'Total compliance checks',
    ['status']
)

compliance_issues_total = Counter(
    'arbitek_compliance_issues_total',
    'Total compliance issues detected',
    ['severity']
)

# Alert metrics
alerts_sent_total = Counter(
    'arbitek_alerts_sent_total',
    'Total alerts sent',
    ['channel', 'priority']
)

# System metrics
active_tasks_gauge = Gauge(
    'arbitek_active_tasks',
    'Number of currently active tasks'
)

# Application info
app_info = Info(
    'arbitek_app',
    'Application information'
)

# Set application info
app_info.info({
    'version': '0.1.0',
    'name': 'arbitek-bot'
})


class MetricsCollector:
    """
    Metrics collector for recording application metrics
    """
    
    @staticmethod
    def record_http_request(method: str, endpoint: str, status: int, duration: float):
        """Record HTTP request metrics"""
        http_requests_total.labels(method=method, endpoint=endpoint, status=status).inc()
        http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)
    
    @staticmethod
    def record_workflow_execution(task_type: str, status: str, duration: float):
        """Record workflow execution metrics"""
        workflow_executions_total.labels(task_type=task_type, status=status).inc()
        workflow_duration_seconds.labels(task_type=task_type).observe(duration)
    
    @staticmethod
    def record_node_execution(node_name: str, status: str, duration: float):
        """Record node execution metrics"""
        node_executions_total.labels(node_name=node_name, status=status).inc()
        node_duration_seconds.labels(node_name=node_name).observe(duration)
    
    @staticmethod
    def record_risk_assessment(risk_level: str, risk_score: float, task_id: str):
        """Record risk assessment metrics"""
        risk_assessments_total.labels(risk_level=risk_level).inc()
        risk_score_gauge.labels(task_id=task_id).set(risk_score)
    
    @staticmethod
    def record_compliance_check(status: str, issues: list):
        """Record compliance check metrics"""
        compliance_checks_total.labels(status=status).inc()
        
        for issue in issues:
            severity = issue.get("severity", "unknown")
            compliance_issues_total.labels(severity=severity).inc()
    
    @staticmethod
    def record_alert_sent(channel: str, priority: str):
        """Record alert sent metrics"""
        alerts_sent_total.labels(channel=channel, priority=priority).inc()
    
    @staticmethod
    def set_active_tasks(count: int):
        """Set active tasks gauge"""
        active_tasks_gauge.set(count)
