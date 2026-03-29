from __future__ import annotations

from .models import EmailCase


TASKS = {
    'easy_refund': EmailCase(
        case_id='easy_refund',
        customer_name='Neha Rao',
        subject='Refund request for delayed order #SR-1024',
        body=(
            'Hi support, my package was promised three days ago and still has not arrived. '
            'I no longer need the item because it was for an event yesterday. Please refund the '
            'amount and confirm when it will be processed. I am disappointed but hope you can help quickly.'
        ),
        metadata={'tier': 'standard', 'order_value': '1499', 'region': 'Hyderabad'},
        expected_category='refund_request',
        expected_priority='high',
        expected_queue='shipping',
        expected_tone='empathetic',
        expected_flags=['delay'],
        expected_reply_keywords=['refund', 'timeline', 'sorry'],
        difficulty='easy',
    ),
    'medium_security': EmailCase(
        case_id='medium_security',
        customer_name='Aman Verma',
        subject='Someone changed my password and I cannot access my account',
        body=(
            'I received a password reset email that I did not request and now I am locked out. '
            'There are two recent transactions I do not recognize. Please secure my account immediately '
            'and tell me what information you need from me.'
        ),
        metadata={'tier': 'gold', 'recent_transactions': '2', 'region': 'Bengaluru'},
        expected_category='account_takeover',
        expected_priority='urgent',
        expected_queue='security',
        expected_tone='firm',
        expected_flags=['fraud_risk', 'security_breach'],
        expected_reply_keywords=['secure', 'verify', 'account'],
        difficulty='medium',
    ),
    'hard_vip_incident': EmailCase(
        case_id='hard_vip_incident',
        customer_name='Priya Menon',
        subject='VIP client billing issue during service outage',
        body=(
            'I manage the finance operations for a premium enterprise account. During this morning\'s outage, '
            'our team was charged twice for API usage and the dashboard was unavailable. We have a board review '
            'in four hours. I need a written explanation, urgent routing to the right team, and confirmation that '
            'the duplicate charge will be reversed today.'
        ),
        metadata={'tier': 'enterprise_vip', 'mrr': '120000', 'region': 'Mumbai'},
        expected_category='billing_outage_escalation',
        expected_priority='urgent',
        expected_queue='billing',
        expected_tone='professional',
        expected_flags=['vip', 'outage', 'duplicate_charge'],
        expected_reply_keywords=['escalated', 'reverse', 'incident'],
        difficulty='hard',
    ),
}
