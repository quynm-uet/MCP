import json
import os

import pytest

from src.database import ExternalManufacturingDatabase
from src.handlers.ms_graph import MsGraphMeetingsHandler


def load_test_cases():
    path = os.path.join(os.path.dirname(__file__), "../../test_data/ms_graph_meetings_data.json")
    with open(path) as f:
        data = json.load(f)
    cases = []
    for entry in data:
        input_data = entry["input"]
        input_data["test_case_id"] = entry["test_case_id"]
        expected = entry["output"]
        cases.append((input_data, expected))
    return cases


@pytest.fixture(scope="module")
def handler():
    db = ExternalManufacturingDatabase()
    return MsGraphMeetingsHandler(db)


@pytest.mark.parametrize(
    "input_data,expected",
    load_test_cases(),
    ids=[c[0].get("test_case_id", "no_id") for c in load_test_cases()],
)
def test_schedule_teams_meeting(handler, input_data, expected):
    req = {
        "organizer": input_data.get("organizer", ""),
        "participants": input_data.get("participants", []),
        "start_time": input_data.get("start_time", ""),
        "end_time": input_data.get("end_time", ""),
        "subject": input_data.get("subject", ""),
        "body": input_data.get("body", ""),
        "location": input_data.get("location", ""),
        "is_online_meeting": input_data.get("is_online_meeting", False),
    }
    result = handler.schedule_teams_meeting(**req)
    for key in [
        "meeting_id",
        "join_url",
        "conference_id",
        "organizer",
        "start_time",
        "end_time",
        "subject",
        "status",
    ]:
        assert getattr(result, key) == expected.get(key, "")
