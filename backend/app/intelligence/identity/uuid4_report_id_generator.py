"""
UUID4 Report ID Generator — Generates report identifiers using UUID4.
"""

import uuid

from app.intelligence.identity.report_id_generator import ReportIdGenerator


class Uuid4ReportIdGenerator(ReportIdGenerator):
    """Generates unique report identifiers using UUID4."""

    def generate(self) -> str:
        return str(uuid.uuid4())