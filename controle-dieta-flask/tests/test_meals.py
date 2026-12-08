def sample_meal():
    return {
        "name": "Almoço",
        "description": "Arroz, feijão e frango",
        "date_time": "2026-12-07T12:30:00-03:00",
        "is_diet": True,
    }


def test_create_and_list_meal(client):
    response = client.post("/meals", json=sample_meal())

    assert response.status_code == 201
    created = response.get_json()
    assert created["name"] == "Almoço"
    assert created["is_diet"] is True
    assert created["date_time"] == "2026-12-07T15:30:00Z"

    list_response = client.get("/meals")
    assert list_response.status_code == 200
    assert len(list_response.get_json()) == 1


def test_get_meal_by_id(client):
    created = client.post("/meals", json=sample_meal()).get_json()

    response = client.get(f"/meals/{created['id']}")

    assert response.status_code == 200
    assert response.get_json()["id"] == created["id"]


def test_update_meal(client):
    created = client.post("/meals", json=sample_meal()).get_json()

    response = client.patch(
        f"/meals/{created['id']}",
        json={"description": "Refeição atualizada", "is_diet": False},
    )

    assert response.status_code == 200
    assert response.get_json()["description"] == "Refeição atualizada"
    assert response.get_json()["is_diet"] is False


def test_delete_meal(client):
    created = client.post("/meals", json=sample_meal()).get_json()

    response = client.delete(f"/meals/{created['id']}")

    assert response.status_code == 200
    assert client.get(f"/meals/{created['id']}").status_code == 404


def test_reject_invalid_payload(client):
    response = client.post(
        "/meals",
        json={
            "name": "",
            "description": "Teste",
            "date_time": "data inválida",
            "is_diet": "sim",
        },
    )

    assert response.status_code == 400
