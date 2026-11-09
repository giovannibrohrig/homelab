import json
from app import app

def test_routes():
    client = app.test_client()

    # 1. Página inicial (Dashboard)
    res_home = client.get("/")
    assert res_home.status_code == 200
    assert b"Painel do Homelab" in res_home.data
    assert b"Processador (CPU)" in res_home.data
    assert b"Memoria RAM" in res_home.data or b"Mem\xc3\xb3ria RAM" in res_home.data
    assert b"Armazenamento (/)" in res_home.data
    assert b"Dashboard" in res_home.data
    assert b"Servi\xc3\xa7os" in res_home.data

    # 2. Página de Aplicações (/apps)
    res_apps = client.get("/apps")
    assert res_apps.status_code == 200
    for service_name in ("Jellyfin", "File Browser", "qBittorrent", "Radarr", "Sonarr", "Lidarr", "Bazarr", "Prowlarr", "Seerr", "Suwayomi"):
        assert service_name.encode("utf-8") in res_apps.data
    assert b"http://debianserver.local:8096" in res_apps.data
    assert b"http://debianserver.local:8080" in res_apps.data
    assert b"http://debianserver.local:7878" in res_apps.data
    assert b"http://debianserver.local:5055" in res_apps.data
    assert b"http://debianserver.local:4567" in res_apps.data

    # 2. Endpoint de métricas
    res_metrics = client.get("/api/metrics")
    assert res_metrics.status_code == 200
    data = json.loads(res_metrics.data)
    for section in ("cpu", "memory", "disk", "system"):
        assert section in data
    assert "os" in data["system"]
    assert "ip" in data["system"]
    assert "kernel_short" in data["system"]
    assert "load_str" in data["system"]

    # 3. Proteção contra Command Injection no Ping
    res_bad = client.post("/api/action/ping", json={"host": "127.0.0.1; whoami"})
    assert res_bad.status_code == 200
    data_bad = json.loads(res_bad.data)
    assert data_bad["success"] is False
    assert "inválido" in data_bad["output"]

    # 4. Execução de Ping seguro
    res_ping = client.post("/api/action/ping", json={"host": "1.1.1.1"})
    assert res_ping.status_code == 200
    data_ping = json.loads(res_ping.data)
    assert "output" in data_ping

    # 5. Tratamento de Ações de Energia
    res_reboot = client.post("/api/action/reboot")
    assert res_reboot.status_code == 200
    assert "message" in json.loads(res_reboot.data)

    res_shutdown = client.post("/api/action/shutdown")
    assert res_shutdown.status_code == 200
    assert "message" in json.loads(res_shutdown.data)

    print("Todos os testes passaram com sucesso!")

if __name__ == "__main__":
    test_routes()
