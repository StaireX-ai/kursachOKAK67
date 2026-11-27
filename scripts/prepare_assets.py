"""Устанавливает локальный Swagger из фиксированной версии с проверкой SHA256."""
import hashlib
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui-bundle.js'
SHA256 = 'c2e4a9ef08144839ff47c14202063ecfe4e59e70a4e7154a26bd50d880c88ba1'


def main():
    try:
        path = ROOT / 'dist/swagger-ui-bundle.js'
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == SHA256:
            print('Локальный Swagger уже установлен')
            return
        with urlopen(URL, timeout=60) as response:
            content = response.read(4 * 1024 * 1024)
        if hashlib.sha256(content).hexdigest() != SHA256:
            raise RuntimeError('Контрольная сумма Swagger не совпадает')
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(content)
        print('Swagger установлен; при работе сервера интернет не нужен')
    except Exception:
        raise


if __name__ == '__main__':
    main()
