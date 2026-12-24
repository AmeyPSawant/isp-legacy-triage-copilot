from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field

class Category(str, Enum):
    DATA_IMPORT_FAILURE = 'DATA_IMPORT_FAILURE'
    SERVICEABILITY_DISPUTE = 'SERVICEABILITY_DISPUTE'
    BILLING_SYNC_MISMATCH = 'BILLING_SYNC_MISMATCH'
    STATE_REPORTING_REQUEST = 'STATE_REPORTING_REQUEST'
    PERFORMANCE_DEGRADATION = 'PERFORMANCE_DEGRADATION'
    ONBOARDING_BLOCKER = 'ONBOARDING_BLOCKER'
    FEATURE_REQUEST = 'FEATURE_REQUEST'
    OUT_OF_SCOPE = 'OUT_OF_SCOPE'

class Severity(str, Enum):
    P0 = 'P0'
    P1 = 'P1'
    P2 = 'P2'
    P3 = 'P3'

Component = Literal['import_pipeline', 'billing_sync', 'serviceability_data', 'reporting', 'provisioning', 'network', 'none']
Route = Literal['self_serve_reply', 'support_l2', 'product_engineering', 'human_review']

class Ticket(BaseModel):
    ticket_id: str
    created_at: str
    requester_type: Literal['isp_operator', 'isp_support', 'state_office']
    org: str
    state: str | None = None
    tract_geoid: str | None = None
    subject: str
    body: str
    attachment_csv: str | None = None

class Citation(BaseModel):
    doc_id: str
    chunk_id: str

class TriageDecision(BaseModel):
    category: Category
    severity: Severity
    confidence: float = Field(ge=0, le=1)
    summary: str = Field(max_length=300)
    suspected_component: Component
    recommended_actions: list[str] = Field(min_length=1, max_length=5)
    citations: list[Citation] = []
    needs_more_info: list[str] = []
    injection_suspected: bool = False

class EscalationPacket(BaseModel):
    ticket_id: str
    route: Route
    priority: Severity
    sla_hours: int
    reasons: list[str]
    customer_impact: str
    requirement_statement: str | None = None
    risks: list[str] = []
    dependencies: list[str] = []
    decision: TriageDecision