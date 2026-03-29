from __future__ import annotations

from fastapi import FastAPI

from ..models import ResetRequest, StepResult, TriageAction, TriageObservation, TriageState
from .environment import EmailTriageEnvironment


env = EmailTriageEnvironment()
app = FastAPI(title='OpenEnv Email Triage Environment', version='1.0.0')


@app.get('/health')
def health() -> dict[str, str]:
    return {'status': 'healthy'}


@app.post('/reset', response_model=TriageObservation)
def reset(request: ResetRequest | None = None) -> TriageObservation:
    return env.reset(request)


@app.post('/step', response_model=StepResult)
def step(action: TriageAction) -> StepResult:
    return env.step(action)


@app.get('/state', response_model=TriageState)
def state() -> TriageState:
    return env.state


@app.get('/')
def root() -> dict[str, str]:
    return {
        'name': 'openenv-email-triage',
        'docs': '/docs',
        'health': '/health',
        'reset': '/reset',
        'step': '/step',
        'state': '/state',
    }
