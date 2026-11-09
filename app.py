import os
import platform
import re
import socket
import subprocess
import sys
import time
from flask import Flask, jsonify, render_template, request
import psutil

app = Flask(__name__)

HOST_REGEX = re.compile(r"^[a-zA-Z0-9.-]{1,255}$")

def format_uptime(seconds: float) -> str:
    """Formata segundos em formato legível e amigável."""
    days, rem = divmod(int(seconds), 86400)
    hours, rem = divmod(rem, 3600)
    minutes, _ = divmod(rem, 60)
    if days > 0:
        return f"{days}d {hours}h {minutes}m"
    if hours > 0:
        return f"{hours}h {minutes}m"
    return f"{minutes} min"

def get_system_metrics() -> dict:
    """Coleta métricas completas e organizadas do homelab."""
    # CPU
    cpu_pct = psutil.cpu_percent(interval=0.1)
    cpu_logical = psutil.cpu_count(logical=True) or 1
    cpu_physical = psutil.cpu_count(logical=False) or cpu_logical
    freq = psutil.cpu_freq()
    cpu_freq_current = round(freq.current, 1) if freq and freq.current else None

    # Memória RAM
    mem = psutil.virtual_memory()
    mem_total_gb = round(mem.total / (1024 ** 3), 2)
    mem_used_gb = round(mem.used / (1024 ** 3), 2)
    mem_free_gb = round(mem.available / (1024 ** 3), 2)
    mem_pct = round(mem.percent, 1)

    # Armazenamento (Partição raiz '/')
    try:
        disk = psutil.disk_usage("/")
        disk_total_gb = round(disk.total / (1024 ** 3), 2)
        disk_used_gb = round(disk.used / (1024 ** 3), 2)
        disk_free_gb = round(disk.free / (1024 ** 3), 2)
        disk_pct = round(disk.percent, 1)
    except Exception:
        disk_total_gb = 0
        disk_used_gb = 0
        disk_free_gb = 0
        disk_pct = 0

    # Informações de Distribuição / SO
    distro = ""
    try:
        os_rel = platform.freedesktop_os_release()
        distro = os_rel.get("PRETTY_NAME") or os_rel.get("NAME") or ""
    except Exception:
        pass
    if not distro:
        distro = f"{platform.system()} {platform.release()}"

    kernel_raw = platform.release()
    kernel_short = kernel_raw.split("-")[0] if "-" in kernel_raw else kernel_raw

    # IP local na rede
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.3)
        s.connect(("1.1.1.1", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = "127.0.0.1"

    # Carga média (Load Average)
    try:
        load1, load5, load15 = os.getloadavg()
        load_avg = [round(load1, 2), round(load5, 2), round(load15, 2)]
        load_str = f"{load_avg[0]:.2f}, {load_avg[1]:.2f}, {load_avg[2]:.2f}"
    except Exception:
        load_avg = [0.0, 0.0, 0.0]
        load_str = "N/A"

    boot_time = psutil.boot_time()
    uptime_sec = time.time() - boot_time
    uptime_str = format_uptime(uptime_sec)
    hostname = platform.node()

    return {
        "cpu": {
            "percent": cpu_pct,
            "cores_physical": cpu_physical,
            "cores_logical": cpu_logical,
            "freq_mhz": cpu_freq_current,
        },
        "memory": {
            "total_gb": mem_total_gb,
            "used_gb": mem_used_gb,
            "free_gb": mem_free_gb,
            "percent": mem_pct,
        },
        "disk": {
            "total_gb": disk_total_gb,
            "used_gb": disk_used_gb,
            "free_gb": disk_free_gb,
            "percent": disk_pct,
            "mountpoint": "/",
        },
        "system": {
            "hostname": hostname,
            "os": distro,
            "os_pretty": distro,
            "kernel": kernel_raw,
            "kernel_short": kernel_short,
            "arch": platform.machine(),
            "ip": local_ip,
            "uptime": uptime_str,
            "uptime_sec": int(uptime_sec),
            "load_avg": load_avg,
            "load_str": load_str,
        }
    }

def execute_ping(host: str, count: int = 4) -> dict:
    """Executa comando de ping seguro via subprocess com sanitização rigorosa."""
    host = host.strip()
    if not host or not HOST_REGEX.match(host) or ".." in host or host.startswith("-"):
        return {
            "success": False,
            "host": host,
            "output": f"Erro: Destino '{host}' inválido. Forneça um IP ou domínio válido (ex: 1.1.1.1, google.com)."
        }

    try:
        res = subprocess.run(
            ["ping", "-c", str(count), "-W", "2", host],
            capture_output=True,
            text=True,
            timeout=8
        )
        output = res.stdout
        if res.stderr:
            output = f"{output}\n{res.stderr}".strip() if output else res.stderr.strip()

        return {
            "success": res.returncode == 0,
            "host": host,
            "returncode": res.returncode,
            "output": output if output else f"Comando concluído com código {res.returncode}"
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "host": host,
            "output": f"Tempo limite excedido (timeout) ao tentar pingar '{host}'."
        }
    except Exception as e:
        return {
            "success": False,
            "host": host,
            "output": f"Falha na execução do ping: {str(e)}"
        }

def system_power(action: str) -> dict:
    """Executa comandos de energia (reboot/shutdown) com fallback seguro via subprocess."""
    if action not in ("reboot", "shutdown"):
        return {"success": False, "message": "Ação inválida solicitada."}

    if action == "reboot":
        command_list = [
            ["systemctl", "reboot"],
            ["sudo", "reboot"],
            ["reboot"],
        ]
        label = "reiniciado"
    else:
        command_list = [
            ["systemctl", "poweroff"],
            ["sudo", "shutdown", "-h", "now"],
            ["poweroff"],
        ]
        label = "desligado"

    last_error = ""
    for cmd in command_list:
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if res.returncode == 0:
                return {
                    "success": True,
                    "message": f"Comando disparado com sucesso ({' '.join(cmd)}). O servidor está sendo {label}..."
                }
            last_error = res.stderr.strip() or res.stdout.strip()
        except FileNotFoundError:
            continue
        except Exception as e:
            last_error = str(e)

    return {
        "success": False,
        "message": f"Não foi possível executar a ação ({last_error or 'permissão negada'}). Caso necessário, conceda privilégios de sudo/systemctl ao usuário."
    }

HOMELAB_SERVICES = [
    {
        "name": "Jellyfin",
        "url": "http://debianserver.local:8096",
        "icon": "jellyfin",
        "accent": "#aa5cc3",
    },
    {
        "name": "File Browser",
        "url": "http://debianserver.local:1234",
        "icon": "filebrowser",
        "accent": "#0ea5eb",
    },
    {
        "name": "qBittorrent",
        "url": "http://debianserver.local:8080",
        "icon": "qbittorrent",
        "accent": "#2f679f",
    },
    {
        "name": "Radarr",
        "url": "http://debianserver.local:7878",
        "icon": "radarr",
        "accent": "#ffc230",
    },
    {
        "name": "Sonarr",
        "url": "http://debianserver.local:8989",
        "icon": "sonarr",
        "accent": "#00c4fa",
    },
    {
        "name": "Lidarr",
        "url": "http://debianserver.local:8686",
        "icon": "lidarr",
        "accent": "#00cf85",
    },
    {
        "name": "Bazarr",
        "url": "http://debianserver.local:6767",
        "icon": "bazarr",
        "accent": "#a238ff",
    },
    {
        "name": "Prowlarr",
        "url": "http://debianserver.local:9696",
        "icon": "prowlarr",
        "accent": "#ea580c",
    },
    {
        "name": "Seerr",
        "url": "http://debianserver.local:5055",
        "icon": "seerr",
        "accent": "#8b5cf6",
    },
    {
        "name": "Suwayomi",
        "url": "http://debianserver.local:4567",
        "icon": "suwayomi",
        "accent": "#35d4d5",
    },
]

@app.route("/")
def index():
    metrics = get_system_metrics()
    return render_template("index.html", metrics=metrics, active_page="dashboard")

@app.route("/apps")
def apps():
    return render_template("apps.html", services=HOMELAB_SERVICES, active_page="apps")

@app.route("/api/metrics")
def api_metrics():
    return jsonify(get_system_metrics())

@app.route("/api/action/ping", methods=["POST"])
def api_ping():
    data = request.get_json(silent=True) or {}
    host = data.get("host") or request.form.get("host") or "1.1.1.1"
    result = execute_ping(host)
    return jsonify(result)

@app.route("/api/action/reboot", methods=["POST"])
def api_reboot():
    result = system_power("reboot")
    return jsonify(result)

@app.route("/api/action/shutdown", methods=["POST"])
def api_shutdown():
    result = system_power("shutdown")
    return jsonify(result)

if __name__ == "__main__":
    is_test = "--test" in sys.argv or os.environ.get("ENV") == "test" or os.environ.get("TEST") == "1"
    default_port = 5000 if is_test else 80
    port = int(os.environ.get("PORT", default_port))

    if is_test:
        print(f"🚀 Modo de teste local ativado (--test): escutando em http://0.0.0.0:{port}")

    app.run(host="0.0.0.0", port=port, debug=True)



