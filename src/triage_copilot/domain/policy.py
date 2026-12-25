from .models import Category, EscalationPacket, Severity, Ticket, TriageDecision

SLA = {'P0': 4, 'P1': 8, 'P2': 24, 'P3': 72}
ORDER = ['P0', 'P1', 'P2', 'P3']
RISK_MAP = {
    'import_pipeline': (['Customer export schema may have changed'], ['Customer legacy export format']),
    'billing_sync': (['Wrong bills until sync is fixed'], ['Billing system plan and promo tables']),
    'serviceability_data': (['Wrong eligibility or availability shown'], ['Provider-reported availability data']),
    'reporting': (['Missed state filing deadline'], ['State reporting template']),
    'provisioning': (['Subscribers stuck without service'], ['Provisioning integration']),
    'network': (['Customer-visible degradation'], ['Customer network team']),
    'none': ([], []),
}

def bump(sev: Severity, n: int = 1) -> Severity:
    return Severity(ORDER[max(ORDER.index(sev.value) - n, 0)])

def route(ticket: Ticket, d: TriageDecision) -> EscalationPacket:
    sev, reasons = d.severity, []
    if ticket.requester_type == 'state_office' and d.category in (Category.STATE_REPORTING_REQUEST, Category.SERVICEABILITY_DISPUTE):
        sev = bump(sev)
        reasons.append('state office customer: severity raised one level')
    if d.injection_suspected:
        r = 'human_review'; reasons.append('suspected prompt injection in ticket')
    elif d.confidence < 0.55 or (not d.citations and d.category != Category.OUT_OF_SCOPE):
        r = 'human_review'; reasons.append('low confidence or no supporting runbook')
    elif d.category == Category.OUT_OF_SCOPE:
        r = 'self_serve_reply'; reasons.append('outside product scope')
    elif d.category == Category.FEATURE_REQUEST:
        r = 'product_engineering'; reasons.append('feature request: requirement captured')
    elif sev in (Severity.P0, Severity.P1):
        r = 'product_engineering'; reasons.append('high priority: engineering visibility')
    elif sev == Severity.P3:
        r = 'self_serve_reply'; reasons.append('low priority with runbook answer')
    else:
        r = 'support_l2'; reasons.append('standard support path')
    risks, deps = RISK_MAP[d.suspected_component]
    req = ('As a ' + ticket.requester_type + ', I need: ' + d.summary) if d.category == Category.FEATURE_REQUEST else None
    return EscalationPacket(ticket_id=ticket.ticket_id, route=r, priority=sev, sla_hours=SLA[sev.value], reasons=reasons,
                            customer_impact=d.summary, requirement_statement=req, risks=risks, dependencies=deps, decision=d)