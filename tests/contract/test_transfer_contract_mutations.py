
import json
from pathlib import Path

from jsonschema import Draft202012Validator


SCHEMA_PATH = (
    Path(__file__).parents[2]
    / "contracts"
    / "transfer_card.schema.json"
)

SCHEMA = json.loads(SCHEMA_PATH.read_text())


def test_transfer_response_matches_json_schema(client):
    response = client.post(
        "/v1/transfers",
        json={
            "itemCode": "AMOX250",
            "fromBranch": "heliopolis",
            "toBranch": "tanta",
            "quantity": 5,
        },
    )

    assert response.status_code == 201

    Draft202012Validator(
        SCHEMA,
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    ).validate(response.json())


def test_transfer_card_uses_camel_case_field_names(client):
    response = client.post(
        "/v1/transfers",
        json={
            "itemCode": "AMOX250",
            "fromBranch": "heliopolis",
            "toBranch": "tanta",
            "quantity": 5,
        },
    )

    assert response.status_code == 201

    card = response.json()

    expected_fields = {
        "id",
        "itemCode",
        "fromBranch",
        "toBranch",
        "quantity",
        "priority",
        "status",
        "requestedAt",
    }

    assert set(card.keys()) == expected_fields


def test_requested_at_contains_utc_timezone(client):
    response = client.post(
        "/v1/transfers",
        json={
            "itemCode": "AMOX250",
            "fromBranch": "heliopolis",
            "toBranch": "tanta",
            "quantity": 5,
        },
    )

    assert response.status_code == 201

    requested_at = response.json()["requestedAt"]

    assert requested_at == "2026-11-03T09:30:00Z"
    assert requested_at.endswith("Z")
