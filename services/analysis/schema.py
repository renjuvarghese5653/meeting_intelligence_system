from typing import List
from pydantic import BaseModel


class KeyPoint(BaseModel):
    text: str
    speaker: str
    start: float
    end: float


class QuestionAnswer(BaseModel):
    question: str
    answer: str
    question_speaker: str
    answer_speaker: str
    question_start: float
    question_end: float
    answer_start: float
    answer_end: float


class ActionItem(BaseModel):
    task: str
    owner: str
    deadline: str
    speaker: str
    start: float
    end: float


class Decision(BaseModel):
    decision: str
    speaker: str
    start: float
    end: float


class FollowUp(BaseModel):
    item: str
    speaker: str
    start: float
    end: float


class Risk(BaseModel):
    risk: str
    speaker: str
    start: float
    end: float


class MeetingAnalysis(BaseModel):
    summary: str
    topics: List[str]
    key_points: List[KeyPoint]
    questions_answers: List[QuestionAnswer]
    action_items: List[ActionItem]
    decisions: List[Decision]
    follow_ups: List[FollowUp]
    risks: List[Risk]