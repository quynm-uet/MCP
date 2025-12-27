import json
from typing import List

from fastapi import HTTPException
from pydantic import BaseModel


class TeamsMeetingResult(BaseModel):
    meeting_id: str = ""
    join_url: str = ""
    conference_id: str = ""
    organizer: str = ""
    start_time: str = ""
    end_time: str = ""
    subject: str = ""
    status: str = ""


class MsGraphMeetingsHandler:
    def __init__(self, database):
        self.database = database

    def schedule_teams_meeting(
        self,
        organizer: str = "",
        participants: List[str] = [],
        start_time: str = "",
        end_time: str = "",
        subject: str = "",
        body: str = "",
        location: str = "",
        is_online_meeting: bool = False,
    ) -> TeamsMeetingResult:
        query = (
            "SELECT output_json, participants FROM ms_graph_meetings_cases WHERE "
            "organizer = ? AND start_time = ? AND end_time = ? AND subject = ? AND body = ? AND location = ? AND is_online_meeting = ?"
        )
        params = [
            organizer,
            start_time,
            end_time,
            subject,
            body,
            location,
            int(is_online_meeting),
        ]
        rows = self.database.fetch_all(query, params)
        for row in rows:
            db_participants = json.loads(row["participants"])
            if db_participants == participants:
                output = json.loads(row["output_json"])
                return TeamsMeetingResult(**{k: output.get(k, v) for k, v in TeamsMeetingResult().dict().items()})
        raise HTTPException(status_code=400, detail="Meeting was not scheduled")
