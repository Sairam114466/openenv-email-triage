from __future__ import annotations

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


Priority = Literal['low', 'medium', 'high', 'urgent']
Queue = Literal['shipping', 'billing', 'technical', 'security', 'general']
Tone = Literal['empathetic', 'professional', 'firm']
Sentiment = Literal['calm', 'frustrated', 'angry', 'anxious']
ActionType = Literal[
    'analyze_email',
    'set_priority',
    'assign_queue',
    'draft_reply',
    'finalize_triage',
]


class EmailCase(BaseModel):
    case_id: str
    customer_name: str
    subject: str
    body: str
    metadata: Dict[str, str] = Field(default_factory=dict)
    expected_category: str
    expected_priority: Priority
    expected_queue: Queue
    expected_tone: Tone
    expected_flags: List[str] = Field(default_factory=list)
    expected_reply_keywords: List[str] = Field(default_factory=list)
    difficulty: Literal['easy', 'medium', 'hard']


class TriageAction(BaseModel):
    action_type: ActionType
    category: Optional[str] = None
    priority: Optional[Priority] = None
    queue: Optional[Queue] = None
    flags: List[str] = Field(default_factory=list)
    tone: Optional[Tone] = None
    reply: Optional[str] = None
    notes: Optional[str] = None


class TriageObservation(BaseModel):
    message: str
    current_case: Dict[str, str | Dict[str, str]]
    progress: float = Field(ge=0.0, le=1.0)
    checklist: Dict[str, bool]
    score_breakdown: Dict[str, float] = Field(default_factory=dict)
    allowed_actions: List[ActionType]
    done: bool = False


class TriageState(BaseModel):
    episode_id: str
    task_id: str
    step_count: int = 0
    max_steps: int = 6
    category: Optional[str] = None
    priority: Optional[Priority] = None
    queue: Optional[Queue] = None
    flags: List[str] = Field(default_factory=list)
    tone: Optional[Tone] = None
    reply: Optional[str] = None
    notes: Optional[str] = None
    accumulated_reward: float = 0.0
    completed: bool = False
    checklist: Dict[str, bool] = Field(
        default_factory=lambda: {
            'categorized': False,
            'prioritized': False,
            'queued': False,
            'replied': False,
            'finalized': False,
        }
    )


class ResetRequest(BaseModel):
    task_id: Optional[str] = None


class StepResult(BaseModel):
    observation: TriageObservation
    reward: float
    done: bool
    info: Dict[str, float | str | bool | Dict[str, float]] = Field(default_factory=dict)
