from abc import ABC, abstractmethod
from typing import List, Optional
try:
    from domain.models import Member, Workout, TrainingPhase, Metric
except ImportError:
    from ..domain.models import Member, Workout, TrainingPhase, Metric

class MemberRepository(ABC):
    """Port: Interface for member data persistence."""

    @abstractmethod
    def save(self, member: Member) -> None:
        pass

    @abstractmethod
    def find_by_id(self, member_id: str) -> Optional[Member]:
        pass

    @abstractmethod
    def list_all(self) -> List[Member]:
        pass

class TrainingPlanService:
    """Application Service: Orchestrates business logic for training."""

    def __init__(self, repo: MemberRepository):
        self.repo = repo

    def assign_workout(self, member_id: str, workout: Workout) -> None:
        member = self.repo.find_by_id(member_id)
        if not member:
            raise ValueError(f"Member {member_id} not found")

        member.workouts.append(workout)
        self.repo.save(member)

    def complete_workout(self, member_id: str, workout_id: str, completed: bool, rpe: int, notes: str = None) -> None:
        if not 1 <= rpe <= 10:
            raise ValueError(f"RPE must be between 1 and 10, got {rpe}")

        member = self.repo.find_by_id(member_id)
        if not member:
            raise ValueError(f"Member {member_id} not found")

        found = False
        for w in member.workouts:
            if w.id == workout_id:
                w.completed = completed
                w.actual_rpe = rpe if completed else None
                w.notes = notes
                found = True
                break

        if not found:
            raise ValueError(f"Workout {workout_id} not found for member {member_id}")

        self.repo.save(member)
