import datetime as dt

from pydantic import BaseModel


class Task(BaseModel):
    id: str
    title: str
    description: str
    project_name: str
    deadline_at: dt.datetime
    status: str
    status: str
