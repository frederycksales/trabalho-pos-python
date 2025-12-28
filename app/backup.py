# app/backup.py
import shutil
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def _get_size(path):
    """Calcula tamanho total de arquivo ou diretório em bytes."""
    if os.path.isfile(path):
        return os.path.getsize(path)
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            total += os.path.getsize(os.path.join(root, f))
    return total


def _validate_source(source):
    """Valida se a origem existe."""
    if not os.path.exists(source):
        raise FileNotFoundError(f"Origem {source} não encontrada.")


def _validate_destination(destination, required_space):
    """Valida destino: tipo, permissão e espaço disponível."""
    if os.path.exists(destination) and not os.path.isdir(destination):
        raise NotADirectoryError(f"Destino {destination} não é um diretório.")

    os.makedirs(destination, exist_ok=True)

    if not os.access(destination, os.W_OK):
        raise PermissionError(f"Sem permissão de escrita em {destination}.")

    free_space = shutil.disk_usage(destination).free
    if required_space > free_space:
        raise OSError(f"Sem espaço em disco. Necessário: {required_space}, disponível: {free_space}.")


def _generate_backup_path(source, destination):
    """Gera caminho do backup com nome da origem e timestamp."""
    source_name = os.path.basename(source.rstrip(os.sep))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(destination, f"backup_{source_name}_{timestamp}")


def _copy_source(source, backup_path):
    """Copia origem para o caminho de backup."""
    if os.path.isdir(source):
        shutil.copytree(source, backup_path)
    else:
        os.makedirs(backup_path, exist_ok=True)
        shutil.copy2(source, os.path.join(backup_path, os.path.basename(source)))


def do_backup(source, destination):
    """Orquestra o processo de backup: valida, gera caminho e copia."""
    print("   🔍 Validando origem...")
    _validate_source(source)
    
    size = _get_size(source)
    print(f"   📊 Tamanho: {size / 1024:.2f} KB")
    
    print("   🔍 Validando destino...")
    _validate_destination(destination, size)
    
    backup_path = _generate_backup_path(source, destination)
    
    print("   📋 Copiando arquivos...")
    try:
        _copy_source(source, backup_path)
        return backup_path
    except Exception:
        logger.exception("Erro ao realizar backup de %s para %s", source, destination)
        raise
