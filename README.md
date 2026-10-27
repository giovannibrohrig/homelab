# Homelab Dashboard

Painel de controle e monitoramento ultraleve para homelab, desenvolvido em **Python (Flask)**, **psutil** e **subprocess**, sem frameworks pesados de frontend (Vanilla HTML5, CSS e JS puro com `fetch`).

---

## 🚀 Recursos

- **Monitoramento em Tempo Real**:
  - **Processador (CPU)**: Porcentagem de uso, contagem de núcleos físicos e lógicos, frequência (MHz).
  - **Memória RAM**: GB em uso, total, memória livre e porcentagem.
  - **Armazenamento**: Espaço em disco da partição principal (`/`), GB usados, total e livre.
  - **Informações do Servidor**: Hostname, versão do Kernel/SO e tempo de atividade contínuo (Uptime).
- **Diagnóstico de Rede (Ping)**:
  - Teste de conectividade com terminal embutido.
  - Atalhos rápidos (`1.1.1.1`, `8.8.8.8`, `127.0.0.1`) e campo customizável.
  - Proteção estrita contra command injection via regex e argumentos de subprocesso isolados.
- **Controle do Sistema (Power Actions)**:
  - Comandos seguros de **Reiniciar** e **Desligar**.
  - Modal de confirmação na tela para prevenir cliques acidentais.
  - Notificação de banner com feedback imediato.
- **Frontend Ultraleve**:
  - Tema escuro moderno e responsivo.
  - Polling assíncrono a cada 3 segundos via `fetch()` (sem reflash ou recarregamento de página).
  - Zero dependências de pacotes Node.js/NPM.

---

## 📦 Como Executar

### 1. Pré-requisitos
Ambiente com Python >= 3.12/3.13 e as dependências instaladas:

```bash
# Caso utilize uv:
uv sync

# Ou com pip:
pip install flask psutil
```

### 2. Iniciar o Dashboard

```bash
# Executar diretamente com Python:
python app.py

# Ou pelo entrypoint do projeto:
python -m homelab
```

O dashboard estará disponível em:
**`http://localhost:5000`** (ou `http://<IP_DO_HOMELAB>:5000` em outros dispositivos da sua rede local).

---

## 🔒 Configuração de Permissões para Reboot e Shutdown (Opcional)

Por padrão, distribuições Linux exigem privilégios elevados (`root` ou `sudo`) para reiniciar ou desligar a máquina.

Se você executar o Flask com um usuário comum (ex: `anubis`), você pode permitir que esse usuário execute os comandos de energia sem pedir senha via `sudoers`:

1. Abra o arquivo de configuração do sudo:
   ```bash
   sudo visudo -f /etc/sudoers.d/homelab-power
   ```
2. Adicione a seguinte linha (substitua `anubis` pelo seu usuário, se diferente):
   ```text
   anubis ALL=(ALL) NOPASSWD: /usr/bin/systemctl reboot, /usr/bin/systemctl poweroff, /usr/sbin/reboot, /usr/sbin/shutdown
   ```
3. Salve o arquivo. Agora o painel conseguirá executar o reboot e shutdown com um clique.

---

## 🧪 Testes

Para rodar os testes automatizados de validação de rotas, API e sanitização:

```bash
python test_app.py
```