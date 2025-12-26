# Backup Tool

Ferramenta de backup para arquivos e diretórios com validações de segurança, logging e suporte a Docker.

## Pré-requisitos

- **Python 3.11+** (para execução local)
- **Docker** (para execução em container)

## Instalação

### Local

```bash
# Clone o repositório
git clone <url-do-repositorio>
cd trabalho-pos-python

# Crie e ative o ambiente virtual
python -m venv venv
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
```

### Docker

```bash
docker build -t backup-tool .
```

## Como Usar

### Sintaxe

```bash
python -m app.main <origem> <destino>
```

| Parâmetro | Descrição |
|-----------|-----------|
| `origem` | Caminho do arquivo ou diretório a ser copiado |
| `destino` | Caminho do diretório onde o backup será salvo |

### Execução Local

```bash
# Ative o ambiente virtual
source venv/bin/activate

# Execute o backup
python -m app.main /caminho/origem /caminho/destino
```

### Execução via Docker

```bash
# Backup básico
docker run --rm \
  -v /caminho/origem:/source:ro \
  -v /caminho/destino:/destination \
  backup-tool python -m app.main /source /destination

# Com logs persistentes
docker run --rm \
  -v /caminho/origem:/source:ro \
  -v /caminho/destino:/destination \
  -v $(pwd)/logs:/app/logs \
  backup-tool python -m app.main /source /destination
```

## Exemplos Práticos

### Backup de uma pasta de documentos

```bash
python -m app.main ~/Documentos ~/Backups
```

Resultado: cria `~/Backups/backup_Documentos_20251226_143000/` contendo cópia completa.

### Backup de um arquivo específico

```bash
python -m app.main ~/projeto/config.json ~/Backups
```

Resultado: cria `~/Backups/backup_config.json_20251226_143000/config.json`.

### Backup via Docker (pasta local)

```bash
docker run --rm \
  -v $(pwd)/data/origem:/source:ro \
  -v $(pwd)/data/destino:/destination \
  backup-tool python -m app.main /source /destination
```

## Formato do Backup

O backup é salvo com o seguinte padrão de nome:

```
backup_<nome-origem>_<AAAAMMDD_HHMMSS>/
```

Exemplo: `backup_Documentos_20251226_143052/`

## Validações de Segurança

A ferramenta valida antes de executar o backup:

| Validação | Erro |
|-----------|------|
| Origem não existe | `FileNotFoundError` |
| Destino é um arquivo | `NotADirectoryError` |
| Sem permissão de escrita | `PermissionError` |
| Espaço em disco insuficiente | `OSError` |

## Logs

Os logs são salvos em `logs/backup.log` com o formato:

```
2025-12-26 14:30:52,123 - INFO - Iniciando backup de /origem para /destino
2025-12-26 14:30:52,456 - INFO - Backup concluído com sucesso em /destino/backup_origem_20251226_143052
```

Para visualizar:

```bash
cat logs/backup.log
```

## Testes

### Local

```bash
source venv/bin/activate
pytest -v
```

### Docker

```bash
docker run --rm backup-tool
```

## Estrutura do Projeto

```
trabalho-pos-python/
├── app/
│   ├── backup.py      # Lógica de backup
│   ├── logger.py      # Configuração de logging
│   └── main.py        # CLI da aplicação
├── tests/
│   ├── test_backup.py # Testes do módulo de backup
│   ├── test_logger.py # Testes do logger
│   └── test_main.py   # Testes da CLI
├── logs/              # Arquivos de log (criado automaticamente)
├── Dockerfile
├── requirements.txt
└── README.md
```

## Licença

MIT
