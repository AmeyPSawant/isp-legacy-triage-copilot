import pytest
from triage_copilot.domain.models import Category, Citation, Severity, Ticket, TriageDecision
from triage_copilot.domain.policy import route

def make_ticket(requester='isp_operator'):
    return Ticket(ticket_id='T-1', created_at='2026-12-01T00:00:00Z', requester_type=requester,
                  org='Test ISP', subject='s', body='b')

def make_decision(category=Category.BILLING_SYNC_MISMATCH, severity=Severity.P2, confidence=0.9,
                  citations=None, injection=False, component='billing_sync'):
    if citations is None:
        citations = [Citation(doc_id='RB-BIL-001', chunk_id='RB-BIL-001#0')]
    return TriageDecision(category=category, severity=severity, confidence=confidence, summary='sum',
                          suspected_component=component, recommended_actions=['a'],
                          citations=citations, injection_suspected=injection)

@pytest.mark.parametrize('requester,category,severity,confidence,citations,injection,component,exp_route,exp_priority', [
    ('state_office', Category.STATE_REPORTING_REQUEST, Severity.P2, 0.9, None, False, 'reporting', 'product_engineering', 'P1'),
    ('state_office', Category.SERVICEABILITY_DISPUTE, Severity.P2, 0.9, None, False, 'serviceability_data', 'product_engineering', 'P1'),
    ('isp_operator', Category.BILLING_SYNC_MISMATCH, Severity.P2, 0.9, None, True, 'billing_sync', 'human_review', 'P2'),
    ('isp_operator', Category.BILLING_SYNC_MISMATCH, Severity.P2, 0.4, None, False, 'billing_sync', 'human_review', 'P2'),
    ('isp_operator', Category.BILLING_SYNC_MISMATCH, Severity.P2, 0.9, [], False, 'billing_sync', 'human_review', 'P2'),
    ('isp_operator', Category.OUT_OF_SCOPE, Severity.P3, 0.9, [], False, 'none', 'self_serve_reply', 'P3'),
    ('isp_operator', Category.ONBOARDING_BLOCKER, Severity.P3, 0.9, None, False, 'provisioning', 'self_serve_reply', 'P3'),
    ('isp_support', Category.DATA_IMPORT_FAILURE, Severity.P2, 0.9, None, False, 'import_pipeline', 'support_l2', 'P2'),
    ('isp_support', Category.DATA_IMPORT_FAILURE, Severity.P1, 0.9, None, False, 'import_pipeline', 'product_engineering', 'P1'),
    ('isp_support', Category.PERFORMANCE_DEGRADATION, Severity.P0, 0.9, None, False, 'network', 'product_engineering', 'P0'),
])
def test_route(requester, category, severity, confidence, citations, injection, component, exp_route, exp_priority):
    d = make_decision(category=category, severity=severity, confidence=confidence,
                      citations=citations, injection=injection, component=component)
    p = route(make_ticket(requester), d)
    assert p.route == exp_route
    assert p.priority.value == exp_priority