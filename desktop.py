"""Abre o Sistema Escolar Pro como aplicativo desktop."""
import threading
import time
import webbrowser
from werkzeug.serving import make_server
from app import app

class ServidorLocal(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.servidor = make_server("127.0.0.1", 5000, app)

    def run(self):
        self.servidor.serve_forever()

    def parar(self):
        self.servidor.shutdown()

if __name__ == "__main__":
    servidor = ServidorLocal()
    servidor.start()
    time.sleep(0.8)
    try:
        import webview
        webview.create_window(
            "Sistema Escolar Pro",
            "http://127.0.0.1:5000",
            width=1280,
            height=820,
            min_size=(900, 620),
            background_color="#0b1020"
        )
        webview.start()
    except ImportError:
        print("pywebview não instalado. Abrindo no navegador padrão.")
        webbrowser.open("http://127.0.0.1:5000")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
    finally:
        servidor.parar()
