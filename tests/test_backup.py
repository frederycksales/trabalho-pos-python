# tests/test_backup.py
import os
import pytest
from pathlib import Path
from unittest.mock import patch
from app.backup import do_backup


def test_backup_directory_with_multiple_files(tmp_path):
    """Backup de diretório com arquivos diversos (texto e binário)."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "doc.txt").write_text("texto simples")  # texto
    (source / "data.bin").write_bytes(b"\x00\x01\x02\xff")  # binário
    subdir = source / "subfolder"
    subdir.mkdir()
    (subdir / "nested.txt").write_text("arquivo aninhado")  # aninhado

    destination = tmp_path / "destination"

    result = do_backup(str(source), str(destination))
    
    backup_dir = Path(result)
    assert backup_dir.exists()
    assert (backup_dir / "doc.txt").read_text() == "texto simples"
    assert (backup_dir / "data.bin").read_bytes() == b"\x00\x01\x02\xff"
    assert (backup_dir / "subfolder" / "nested.txt").read_text() == "arquivo aninhado"


def test_backup_single_file(tmp_path):
    """Backup de um único arquivo (não diretório)."""
    source = tmp_path / "file.txt"
    source.write_text("conteudo isolado")

    destination = tmp_path / "destination"

    result = do_backup(str(source), str(destination))
    
    backup_dir = Path(result)
    assert backup_dir.exists()
    assert (backup_dir / "file.txt").read_text() == "conteudo isolado"


def test_backup_source_not_found(tmp_path):
    """Deve lançar FileNotFoundError se origem não existir."""
    source = tmp_path / "not_exists"
    destination = tmp_path / "destination"

    with pytest.raises(FileNotFoundError):
        do_backup(str(source), str(destination))


def test_backup_creates_destination_if_missing(tmp_path):
    """Destino deve ser criado automaticamente se não existir."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "file.txt").write_text("dados")

    destination = tmp_path / "new_destination"
    assert not destination.exists()

    result = do_backup(str(source), str(destination))
    
    assert destination.exists()
    backup_dir = Path(result)
    assert (backup_dir / "file.txt").read_text() == "dados"


@pytest.mark.skipif(os.geteuid() == 0, reason="Root ignora permissões de arquivo")
def test_backup_destination_not_writable(tmp_path):
    """Deve lançar PermissionError se destino não for gravável."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "file.txt").write_text("dados")

    destination = tmp_path / "readonly_dest"
    destination.mkdir()
    destination.chmod(0o444)  # somente leitura

    try:
        with pytest.raises(PermissionError):
            do_backup(str(source), str(destination))
    finally:
        destination.chmod(0o755)  # restaura para limpeza


def test_backup_destination_is_file(tmp_path):
    """Deve lançar NotADirectoryError se destino for um arquivo."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "file.txt").write_text("dados")

    destination = tmp_path / "file_not_dir.txt"
    destination.write_text("sou um arquivo")

    with pytest.raises(NotADirectoryError):
        do_backup(str(source), str(destination))


def test_backup_insufficient_disk_space(tmp_path):
    """Deve lançar OSError se não houver espaço em disco suficiente."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "file.txt").write_text("dados")

    destination = tmp_path / "destination"
    destination.mkdir()

    # Simula disco cheio (0 bytes livres)
    fake_usage = type("usage", (), {"free": 0})()
    with patch("shutil.disk_usage", return_value=fake_usage):
        with pytest.raises(OSError, match="espaço"):
            do_backup(str(source), str(destination))
