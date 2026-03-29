from __future__ import annotations

import random
import uuid
from typing import Dict

from ..grader import grade_case
from ..models import ResetRequest, StepResult, TriageAction, TriageObservation, TriageState
from ..tasks import TASKS


class EmailTriageEnvironment:
    def __init__(self) -> None:
        self._case = TASKS['easy_refund']
        self._state = self._fresh_state(task_id=self._case.case_id)

    def _fresh_state(self, task_id: str) -> TriageState:
        return TriageState(episode_id=str(uuid.uuid4()), task_id=task_id)

    def reset(self, request: ResetRequest | None = None) -> TriageObservation:
        task_id = request.task_id if request and request.task_id else random.choice(list(TASKS.keys()))
        self._case = TASKS[task_id]
        self._state = self._fresh_state(task_id=task_id)
        return self._observation('Environment reset. Review the case and begin triage.', done=False)

    @property
    def state(self) -> TriageState:
        return self._state

    def _progress(self) -> float:
        checks = self._state.checklist
        return round(sum(1 for ok in checks.values() if ok) / len(checks), 3)

    def _observation(self, message: str, done: bool) -> TriageObservation:
        scores = grade_case(self._case, self._state)
        case_view: Dict[str, str | Dict[str, str]] = {
            'case_id': self._case.case_id,
            'customer_name': self._case.customer_name,
            'subject': self._case.subject,
            'body': self._case.body,
            'metadata': self._case.metadata,
            'difficulty': self._case.difficulty,
        }
        return TriageObservation(
            message=message,
            current_case=case_view,
            progress=self._progress(),
            checklist=self._state.checklist,
            score_breakdown=scores,
            allowed_actions=['analyze_email', 'set_priority', 'assign_queue', 'draft_reply', 'finalize_triage'],
            done=done,
        )

    def step(self, action: TriageAction) -> StepResult:
        if self._state.completed:
            obs = self._observation('Episode already completed. Call reset() to start a new task.', done=True)
            return StepResult(observation=obs, reward=0.0, done=True, info={'reason': 'already_completed'})

        self._state.step_count += 1
        reward = -0.02  # small step cost
        message = 'Action processed.'

        if action.action_type == 'analyze_email':
            self._state.category = action.category
            self._state.flags = action.flags
            self._state.notes = action.notes
            self._state.checklist['categorized'] = bool(action.category)
            reward += 0.12 if action.category else -0.05
            reward += 0.05 * min(2, len(action.flags))
            message = 'Analysis saved.'

        elif action.action_type == 'set_priority':
            self._state.priority = action.priority
            self._state.checklist['prioritized'] = bool(action.priority)
            reward += 0.12 if action.priority else -0.05
            message = 'Priority updated.'

        elif action.action_type == 'assign_queue':
            self._state.queue = action.queue
            self._state.checklist['queued'] = bool(action.queue)
            reward += 0.12 if action.queue else -0.05
            message = 'Queue assigned.'

        elif action.action_type == 'draft_reply':
            self._state.reply = action.reply
            self._state.tone = action.tone
            self._state.checklist['replied'] = bool(action.reply)
            reward += 0.15 if action.reply else -0.08
            message = 'Reply drafted.'

        elif action.action_type == 'finalize_triage':
            self._state.checklist['finalized'] = True
            scores = grade_case(self._case, self._state)
            completion_bonus = scores['total']
            reward += completion_bonus
            self._state.completed = True
            message = 'Triage finalized.'
        else:
            reward -= 0.1
            message = 'Unknown action.'

        # Penalize obvious bad behavior.
        if self._state.step_count > self._state.max_steps:
            reward -= 0.2
            self._state.completed = True
            message = 'Maximum steps exceeded.'

        self._state.accumulated_reward = round(self._state.accumulated_reward + reward, 4)
        done = self._state.completed
        obs = self._observation(message, done=done)
        info = {
            'task_id': self._case.case_id,
            'step_count': float(self._state.step_count),
            'accumulated_reward': self._state.accumulated_reward,
            'grader': obs.score_breakdown,
            'completed': done,
        }
        return StepResult(observation=obs, reward=round(reward, 4), done=done, info=info)
