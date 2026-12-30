from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, StrictBool, field_validator
from .. import config, habit_service as svc

router = APIRouter(prefix="/api/habits", tags=["habits"])

class Habit(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    done: StrictBool = False

    @field_validator("label")
    @classmethod
    def clean_label(cls, value: str) -> str:
        clean = value.strip()
        if not clean:
            raise ValueError("Habit name cannot be blank")
        return clean

class HabitDay(BaseModel):
    items: list[Habit] = Field(min_length=1, max_length=24)
    notes: str = Field(default="", max_length=4000)

    @field_validator("items")
    @classmethod
    def unique_labels(cls, value: list[Habit]) -> list[Habit]:
        if len(set(i.label.casefold() for i in value)) != len(value):
            raise ValueError("Habit names must be unique")
        return value

def validate(day: str):
    try:
        svc.parse_day(day)
    except ValueError:
        raise HTTPException(422, "Enter a valid date (YYYY-MM-DD).")

@router.get("/{day}")
def get_day(day: str):
    validate(day)
    return svc.read_tracker(config.db_path(), day)

@router.put("/{day}")
def put_day(day: str, payload: HabitDay):
    validate(day)
    return svc.save_tracker(config.db_path(), day, [i.model_dump() for i in payload.items], payload.notes.strip())
