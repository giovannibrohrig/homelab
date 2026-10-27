# Homelab Dashboard

Painel de controle e monitoramento ultraleve para homelab, desenvolvido em **Python (Flask)**, **psutil** e **subprocess**, sem frameworks pesados de frontend (Vanilla HTML5, CSS e JS puro com `fetch`).

---

## 🚀 Recursos

- **Monitoramento em Tempo Real**:
  - **Processador (CPU)**: Porcentagem de uso, contagem de núcleos físicos e lógicos, frequência (MHz).
  - **Memória RAM**: GB em uso, total, memória livre e porcentagem.
  - **Armazenamento**: Espaço em disco da partição principal (`/`), GB usados, total e livre.
  - **Informações do Servidor**: Hostname, versão do Kernel/SO, arquitetura, IP local e tempo de atividade contínuo (Uptime).
- **Diagnóstico de Rede (Ping)**:
  - Teste de conectividade com terminal embutido.
  - Atalhos rápidos (`1.1.1.1`, `8.8.8.8`, `127.0.0.1`) e campo customizável.
  - Proteção estrita contra command injection via regex e subprocess isolado.
- **Controle do Sistema (Power Actions)**:
  - Comandos seguros de **Reiniciar** e **Desligar**.
  - Modal de confirmação na tela para prevenir cliques acidentais.
  - Notificação de banner com feedback imediato.
- **Frontend Ultraleve**:
  - Tema escuro moderno e responsivo com barra de sistema e 4 cards simétricos.
  - Polling assíncrono a cada 3 segundos via `fetch()` (sem reflash ou recarregamento de página).
  - Zero dependências de pacotes Node.js/NPM.

---

## 📦 Instalação e Execução

### 1. Sincronizar Dependências com uv

```bash
uv sync
```

### 2. Configurar como Serviço do Sistema (systemd)

Para rodar o painel 24/7 em segundo plano com inicialização automática no boot e auto-restart após cada `git pull`, execute o script automatizado:

```bash
./scripts/setup-service.sh
```

O script configura:
1. O serviço systemd em `/etc/systemd/system/homelab.service`.
2. Permissões de energia no `sudoers` para permitir reboot/shutdown e restart sem travar com senha.
3. O Git Hook `post-merge` para que **qualquer `git pull` futuro sincronize com `uv sync` e reinicie o serviço automaticamente**.

### 3. Comandos Úteis do Serviço

```bash
# Ver status do serviço
sudo systemctl status homelab.service

# Ver logs em tempo real
journalctl -u homelab -f

# Reiniciar manualmente
sudo systemctl restart homelab
```

---

## 🧪 Testes

Para rodar os testes automatizados de validação de rotas, API e sanitização:

```bash
python test_app.py
```