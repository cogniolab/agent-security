"""
Security Event Logger

Logs security events for audit and compliance
"""

import json
import os
from datetime import datetime
from typing import Optional, Dict, Any


class SecurityLogger:
    """
    Logs security events to file

    In production, would integrate with:
    - Splunk, ELK Stack, CloudWatch, etc.
    - SIEM systems
    - Compliance platforms
    """

    def __init__(self, log_level: str = "info", storage_path: str = "./security_logs"):
        """
        Initialize security logger

        Args:
            log_level: Minimum log level (debug, info, warning, error)
            storage_path: Directory to store logs
        """
        self.log_level = log_level
        self.storage_path = storage_path

        # Create log directory
        os.makedirs(storage_path, exist_ok=True)

        # Log file path
        self.log_file = os.path.join(
            storage_path,
            f"security_{datetime.utcnow().strftime('%Y%m%d')}.log"
        )

    def log_threat(
        self,
        threat_type: str,
        confidence: float,
        blocked: bool,
        request_id: Optional[str] = None,
        **kwargs
    ):
        """Log a security threat"""
        self._write_log({
            "event_type": "threat_detected",
            "threat_type": threat_type,
            "confidence": confidence,
            "blocked": blocked,
            "request_id": request_id,
            **kwargs
        }, level="warning")

    def log_request(self, request_id: str, success: bool, **kwargs):
        """Log a request"""
        self._write_log({
            "event_type": "request",
            "request_id": request_id,
            "success": success,
            **kwargs
        }, level="info")

    def log_error(self, error: str, request_id: Optional[str] = None, **kwargs):
        """Log an error"""
        self._write_log({
            "event_type": "error",
            "error": error,
            "request_id": request_id,
            **kwargs
        }, level="error")

    def log_event(self, event_type: str, **kwargs):
        """Log a generic security event"""
        self._write_log({
            "event_type": event_type,
            **kwargs
        }, level="info")

    def _write_log(self, data: Dict[str, Any], level: str):
        """Write log entry to file"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            **data
        }

        with open(self.log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
