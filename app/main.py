# app/main.py
import argparse
import sys
from app.backup import do_backup
from app.logger import setup_logger

def main():
    parser = argparse.ArgumentParser(description="Ferramenta de Backup DevOps")
    parser.add_argument("source", help="Diretório de origem")
    parser.add_argument("destination", help="Diretório de destino")
    args = parser.parse_args()

    logger = setup_logger()
    
    print(f"\n🚀 Iniciando backup...")
    print(f"   📁 Origem: {args.source}")
    print(f"   📂 Destino: {args.destination}")
    
    logger.info(f"Iniciando backup de {args.source} para {args.destination}")

    try:
        backup_path = do_backup(args.source, args.destination)
        logger.info(f"Backup concluído com sucesso em {backup_path}")
        print(f"\n✅ Backup concluído com sucesso!")
        print(f"   💾 Salvo em: {backup_path}\n")
        return 0
    except Exception as e:
        logger.error(f"Erro durante o backup: {e}")
        print(f"\n❌ Erro durante o backup: {e}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
