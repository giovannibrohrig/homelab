import os
import sys

def main() -> None:
    """Ponto de entrada do script homelab para iniciar o dashboard Flask."""
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    if root_dir not in sys.path:
        sys.path.insert(0, root_dir)
    from app import app
    port = int(os.environ.get("PORT", 5000))
    print(f"Iniciando Homelab Dashboard na porta {port} (http://0.0.0.0:{port})...")
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    main()
