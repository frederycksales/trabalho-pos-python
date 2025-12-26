# tests/test_logger.py
import os
from app.logger import setup_logger


def test_setup_logger_creates_folder_and_log_file(tmp_path):
    """Verifica se o logger cria o arquivo e escreve corretamente."""
    log_path = tmp_path / "test_backup.log"
    log_path = str(log_path)
    logger = setup_logger(log_path)
    logger.info("Teste de log")

    assert os.path.exists(log_path)
    with open(log_path, "r", encoding="utf-8") as f:
        assert "Teste de log" in f.read()
