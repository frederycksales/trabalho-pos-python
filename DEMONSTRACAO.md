# Demonstração - Ferramenta de Backup DevOps

**Aluno:** Frederyck Sales
**Disciplina:** Python para Automação em DevOps  
**Professor:** Leandro Lessa  

---

## 1. Estrutura do Projeto

```
trabalho-pos-python/
├── app/
│   ├── backup.py      # Lógica de backup
│   ├── logger.py      # Configuração de logging
│   └── main.py        # CLI da aplicação
├── tests/
│   ├── test_backup.py # Testes do módulo backup
│   ├── test_logger.py # Testes do logger
│   └── test_main.py   # Testes da CLI
├── data/
│   ├── origem/        # Diretório de teste (origem)
│   └── destino/       # Diretório de teste (destino)
├── logs/
│   └── backup.log     # Arquivo de log
├── Dockerfile
├── requirements.txt
├── README.md
└── DEMONSTRACAO.md
```

---

## 2. Execução dos Testes (pytest)

### 2.1 Testes Locais

**Comando:**
```bash
source venv/bin/activate
pytest -v
```

**Saída esperada:**
```
======================== test session starts ========================
platform linux -- Python 3.13.3, pytest-9.0.2, pluggy-1.6.0
rootdir: /home/frederyck-sales/PARA-Folder/01-Projetos/trabalho-pos-python
collected 10 items

tests/test_backup.py::test_backup_directory_with_multiple_files PASSED
tests/test_backup.py::test_backup_single_file PASSED
tests/test_backup.py::test_backup_source_not_found PASSED
tests/test_backup.py::test_backup_creates_destination_if_missing PASSED
tests/test_backup.py::test_backup_destination_not_writable PASSED
tests/test_backup.py::test_backup_destination_is_file PASSED
tests/test_backup.py::test_backup_insufficient_disk_space PASSED
tests/test_logger.py::test_setup_logger_creates_folder_and_log_file PASSED
tests/test_main.py::test_main_backup_success PASSED
tests/test_main.py::test_main_backup_failure PASSED

======================== 10 passed in 0.15s ========================
```

![Testes Locais](screenshots/Testes%20Locais.png)

---

### 2.2 Testes no Docker

**Comando:**
```bash
docker build -t backup-tool .
docker run --rm backup-tool
```

**Saída esperada:**
```
9 passed, 1 skipped in 0.12s
```

> Nota: O teste `test_backup_destination_not_writable` é pulado no container porque o Docker roda como root, que ignora permissões de arquivo.

![Testes no Docker](screenshots/Testes%20no%20Docker.png)

---

## 3. Execução do Backup

### 3.1 Backup Local Bem-Sucedido

**Comando:**
```bash
python -m app.main data/origem data/destino
```

**Verificação:**
```bash
ls -la data/destino/
```

**Saída esperada:**
```
total 16
drwxrwxr-x 4 user user 4096 dez 26 12:06 .
drwxrwxr-x 4 user user 4096 dez 26 11:02 ..
drwxrwxr-x 3 user user 4096 dez 26 12:04 backup_origem_20251226_120501
drwxrwxr-x 3 user user 4096 dez 26 12:05 backup_origem_20251226_120604
```

![Backup Local Bem-Sucedido](screenshots/Backup%20Local%20Bem-Sucedido.png)

---

### 3.2 Estrutura do Backup Criado

**Comando:**
```bash
ls -laR data/destino/backup_origem_*
```

**Saída esperada:**
```
data/destino/backup_origem_20251226_120501:
total 20
drwxrwxr-x 3 user user 4096 dez 26 12:04 .
drwxrwxr-x 4 user user 4096 dez 26 12:06 ..
-rw-rw-r-- 1 user user    4 dez 26 12:04 binario.bin
-rw-rw-r-- 1 user user   15 dez 26 12:04 documento.txt
drwxrwxr-x 2 user user 4096 dez 26 12:04 subpasta

data/destino/backup_origem_20251226_120501/subpasta:
total 12
-rw-rw-r-- 1 user user   17 dez 26 12:04 nested.txt
```

![Estrutura do Backup Criado](screenshots/Estrutura%20do%20Backup%20Criado.png)

---

### 3.3 Simulação de Erro: Origem Inexistente

**Comando:**
```bash
python -m app.main data/nao_existe data/destino
```

**Log gerado (logs/backup.log):**
```
2025-12-26 12:06:45,107 - INFO - Iniciando backup de data/nao_existe para data/destino
2025-12-26 12:06:45,107 - ERROR - Erro durante o backup: Origem data/nao_existe não encontrada.
```

![Simulação de Erro: Origem Inexistente](screenshots/Simulação%20de%20Erro:%20Origem%20Inexistente.png)

---

### 3.4 Simulação de Erro: Sem Permissão de Escrita

**Comando:**
```bash
chmod 444 data/destino
python -m app.main data/origem data/destino
chmod 755 data/destino  # restaurar
```

**Log gerado (logs/backup.log):**
```
2025-12-26 12:07:11,871 - INFO - Iniciando backup de data/origem para data/destino
2025-12-26 12:07:11,871 - ERROR - Erro durante o backup: Sem permissão de escrita em data/destino.
```

![Simulação de Erro: Sem Permissão de Escrita](screenshots/Simulação%20de%20Erro:%20Sem%20Permissão%20de%20Escrita.png)

---

### 3.5 Simulação de Erro: Destino é Arquivo

**Comando:**
```bash
python -m app.main data/origem data/destino/arquivo_importante.txt
```

**Log gerado (logs/backup.log):**
```
2025-12-26 12:09:10,233 - INFO - Iniciando backup de data/origem para data/destino/arquivo_importante.txt
2025-12-26 12:09:10,233 - ERROR - Erro durante o backup: Destino data/destino/arquivo_importante.txt não é um diretório.
```

![Simulação de Erro: Destino é Arquivo](screenshots/Simulação%20de%20Erro:%20Destino%20é%20Arquivo.png)

---

## 4. Execução via Docker

### 4.1 Build da Imagem

**Comando:**
```bash
docker build -t backup-tool .
```

![Build da Imagem](screenshots/Build%20da%20Imagem.png)

---

### 4.2 Backup via Docker

**Comando:**
```bash
docker run --rm \
  -v $(pwd)/data/origem:/data/origem:ro \
  -v $(pwd)/data/destino:/data/destino \
  backup-tool python -m app.main /data/origem /data/destino
```

![Backup via Docker](screenshots/Backup%20via%20Docker.png)

---

## 5. Visualização dos Logs

**Comando:**
```bash
cat logs/backup.log
```

![Visualização dos Logs](screenshots/Visualização%20dos%20Logs.png)

---

## 6. Ajuda do CLI

**Comando:**
```bash
python -m app.main --help
```

**Saída:**
```
usage: main.py [-h] source destination

Ferramenta de Backup DevOps

positional arguments:
  source       Diretório de origem
  destination  Diretório de destino

options:
  -h, --help   show this help message and exit
```

![Ajuda do CLI](screenshots/Ajuda%20do%20CLI.png)

