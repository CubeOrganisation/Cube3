from django.test import Client


def test_health_repond_200(client: Client):
    reponse = client.get("/health")
    assert reponse.status_code == 200


def test_health_renvoie_status_ok(client: Client):
    reponse = client.get("/health")
    assert reponse.json() == {"status": "ok"}


def test_health_refuse_post(client: Client):
    reponse = client.post("/health")
    assert reponse.status_code == 405


def test_route_inconnue_renvoie_404(client: Client):
    reponse = client.get("/existe-pas")
    assert reponse.status_code == 404
