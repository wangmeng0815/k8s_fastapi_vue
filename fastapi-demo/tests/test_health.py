def test_health_status_code(client):
    response = client.get("/health")

    assert response.status_code == 200


def test_health_response_body(client):
    response = client.get("/health")

    assert response.json() == {"status": "ok"}


def test_health_content_type(client):
    response = client.get("/health")

    assert response.headers["content-type"].startswith(
        "application/json"
    )


def test_health_does_not_modify_tasks(client):
    before = client.get("/tasks")

    assert before.status_code == 200

    for _ in range(3):
        response = client.get("/health")
        assert response.status_code == 200

    after = client.get("/tasks")

    assert after.status_code == 200
    assert after.json() == before.json()