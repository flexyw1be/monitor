from typing import Annotated

from pydantic import BaseModel, Field, model_validator

ProblemLetter = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$")]
ContestantName = Annotated[str, Field(min_length=1)]


class Run(BaseModel):
    contestant: ContestantName
    problemLetter: ProblemLetter
    timeMinutesFromStart: int = Field(ge=0)
    success: bool


class SarisLog(BaseModel):
    contestName: str
    freezeTimeMinutesFromStart: int = Field(ge=0)
    problemLetters: list[ProblemLetter] = Field(min_length=1)
    contestants: list[ContestantName] = Field(min_length=1)
    runs: list[Run]

    @model_validator(mode="after")
    def validate_standings(self) -> "SarisLog":
        contestants, problems = set(self.contestants), set(self.problemLetters)
        if len(contestants) != len(self.contestants) or len(problems) != len(self.problemLetters):
            raise ValueError("Команды и задачи должны иметь уникальные названия")
        if any(
            run.contestant not in contestants or run.problemLetter not in problems
            for run in self.runs
        ):
            raise ValueError("В посылках есть неизвестная команда или задача")
        self.runs.sort(key=lambda run: run.timeMinutesFromStart)
        return self
