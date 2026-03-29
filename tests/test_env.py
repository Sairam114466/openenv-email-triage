from openenv_email_triage.server.environment import EmailTriageEnvironment
from openenv_email_triage.models import ResetRequest, TriageAction


def test_reset_specific_task():
    env = EmailTriageEnvironment()
    obs = env.reset(ResetRequest(task_id='easy_refund'))
    assert obs.current_case['case_id'] == 'easy_refund'
    assert obs.progress == 0.0


def test_end_to_end_easy_task_scores_well():
    env = EmailTriageEnvironment()
    env.reset(ResetRequest(task_id='easy_refund'))
    env.step(TriageAction(action_type='analyze_email', category='refund_request', flags=['delay']))
    env.step(TriageAction(action_type='set_priority', priority='high'))
    env.step(TriageAction(action_type='assign_queue', queue='shipping'))
    env.step(TriageAction(action_type='draft_reply', tone='empathetic', reply='Sorry for the delay. We will process your refund and share the timeline today.'))
    result = env.step(TriageAction(action_type='finalize_triage'))
    assert result.done is True
    assert result.observation.score_breakdown['total'] >= 0.9
