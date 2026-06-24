def test_start_conversation_returns_question_or_recommendation(client):
    response = client.post("/conversation/start", json={"initial_message": "I have a mild sore throat."})
    assert response.status_code == 201
    payload = response.json()
    assert payload["conversation_id"]
    assert payload["status"] in {"IN_PROGRESS", "COMPLETED"}


def test_multi_turn_conversation_completes(client):
    start = client.post("/conversation/start", json={"initial_message": "I have a sore throat"})
    assert start.status_code == 201
    conversation_id = start.json()["conversation_id"]

    reply = client.post(
        f"/conversation/{conversation_id}/message",
        json={"message": "It has been 2 days, no fever, no trouble swallowing, and it is mild."},
    )
    assert reply.status_code == 200
    payload = reply.json()
    assert payload["disposition"] == "SELF_CARE"
    assert payload["status"] == "COMPLETED"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
