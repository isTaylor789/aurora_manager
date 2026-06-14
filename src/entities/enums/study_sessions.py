import enum


class StudySessionStatus(str, enum.Enum):
    STARTED = "STARTED"
    PARTIAL = "PARTIAL"
    COMPLETED = "COMPLETED"
    ABANDONED = "ABANDONED"


class CardReviewGrade(str, enum.Enum):
    AGAIN = "Again"
    HARD = "Hard"
    GOOD = "Good"
    EASY = "Easy"


class CardReviewResult(str, enum.Enum):
    CORRECT = "CORRECT"
    INCORRECT = "INCORRECT"
