
def create_transfer(client, item_code="MET500", from_branch="heliopolis",
                   to_branch="tanta", quantity=5):
    return client.post(
        "/v1/transfers",
        json={
            "itemCode": item_code,
            "fromBranch": from_branch,
            "toBranch": to_branch,
            "quantity": quantity,
        },
    )


def get_stock(client, branch, item_code):
    response = client.get(f"/v1/branches/{branch}/stock/{item_code}")
    assert response.status_code == 200
    return response.json()["units"]


def test_approving_transfer_twice_is_rejected(client):
    created = create_transfer(client)
    assert created.status_code == 201

    transfer_id = created.json()["id"]

    first_approval = client.post(
        f"/v1/transfers/{transfer_id}/approve"
    )
    assert first_approval.status_code == 200
    assert first_approval.json()["status"] == "approved"

    second_approval = client.post(
        f"/v1/transfers/{transfer_id}/approve"
    )
    assert second_approval.status_code == 409
    assert second_approval.json()["type"] == "/problems/not-pending"


def test_approval_moves_stock_from_source_to_destination(client):
    source_before = get_stock(client, "heliopolis", "MET500")
    destination_before = get_stock(client, "tanta", "MET500")

    created = create_transfer(client, quantity=5)
    assert created.status_code == 201

    transfer_id = created.json()["id"]
    approved = client.post(f"/v1/transfers/{transfer_id}/approve")

    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"

    assert get_stock(client, "heliopolis", "MET500") == source_before - 5
    assert get_stock(client, "tanta", "MET500") == destination_before + 5


def test_transfer_between_same_branch_is_rejected(client):
    response = create_transfer(
        client,
        from_branch="heliopolis",
        to_branch="heliopolis",
    )

    assert response.status_code == 422
    assert response.json()["type"] == "/problems/same-branch"
    assert response.headers["content-type"].startswith(
        "application/problem+json"
    )


def test_api_errors_use_problem_json_media_type(client):
    response = create_transfer(
        client,
        from_branch="heliopolis",
        to_branch="heliopolis",
    )

    assert response.status_code == 422
    assert response.headers["content-type"].startswith(
        "application/problem+json"
    )
    assert response.json()["type"] == "/problems/same-branch"
    assert response.json()["status"] == 422



def test_inbox_sorts_urgent_before_high(client):
    high = create_transfer(client, item_code="AMOX250", quantity=5)
    assert high.status_code == 201
    assert high.json()["priority"] == "high"

    urgent = create_transfer(client, item_code="MET500", quantity=5)
    assert urgent.status_code == 201
    assert urgent.json()["priority"] == "urgent"

    inbox = client.get("/v1/branches/tanta/transfers")
    assert inbox.status_code == 200

    cards = inbox.json()["items"]
    assert [card["priority"] for card in cards] == ["urgent", "high"]
    assert cards[0]["id"] == urgent.json()["id"]
    assert cards[1]["id"] == high.json()["id"]


def test_cors_allows_the_branch_web_app(client):
    response = client.options(
        "/v1/transfers",
        headers={
            "Origin": "https://branch.nour.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "https://branch.nour.example"
    )
    assert response.headers["access-control-allow-credentials"] == "true"


def test_cors_rejects_an_unlisted_origin(client):
    response = client.options(
        "/v1/transfers",
        headers={
            "Origin": "https://not-allowed.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
