#!/usr/bin/env bash
set -e

# Detecta usuário real e diretório do repositório
CURRENT_USER="${SUDO_USER:-$USER}"
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "==> Configurando o serviço do Homelab para o usuário: $CURRENT_USER"
echo "==> Diretório da aplicação: $APP_DIR"

# 1. Cria o serviço do systemd
sudo bash -c "cat <<EOF > /etc/systemd/system/homelab.service
[Unit]
Description=Homelab Dashboard
After=network.target

[Service]
Type=simple
User=$CURRENT_USER
WorkingDirectory=$APP_DIR
ExecStart=$APP_DIR/.venv/bin/python app.py
Restart=always
RestartSec=3
Environment=PYTHONUNBUFFERED=1
Environment=PORT=80
AmbientCapabilities=CAP_NET_BIND_SERVICE
CapabilityBoundingSet=CAP_NET_BIND_SERVICE

[Install]
WantedBy=multi-user.target
EOF"

# 2. Configura permissões no sudoers para comandos de energia e reinício do serviço
sudo bash -c "cat <<EOF > /etc/sudoers.d/homelab-power
$CURRENT_USER ALL=(ALL) NOPASSWD: /usr/bin/systemctl reboot, /usr/bin/systemctl poweroff, /usr/sbin/reboot, /usr/sbin/shutdown, /usr/bin/systemctl restart homelab
EOF"

# 3. Configura Git Hook post-merge para auto-reload após git pull
HOOK_FILE="$APP_DIR/.git/hooks/post-merge"
if [ -d "$APP_DIR/.git/hooks" ]; then
    cat << 'EOF' > "$HOOK_FILE"
#!/bin/bash
echo "🔄 Atualizando dependências (uv sync) e reiniciando o serviço homelab..."
uv sync
sudo systemctl restart homelab
echo "✅ Dashboard atualizado e reiniciado com sucesso!"
EOF
    chmod +x "$HOOK_FILE"
    echo "==> Git hook post-merge configurado em .git/hooks/post-merge"
fi

# 4. Recarrega e inicia o serviço no systemd
sudo systemctl daemon-reload
sudo systemctl enable --now homelab.service

echo "==> Serviço homelab instalado e iniciado com sucesso!"
sudo systemctl status homelab.service --no-pager
