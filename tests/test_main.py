# tests/test_main.py
import sys
from unittest.mock import patch, MagicMock
from app.main import main


def test_main_backup_success():
    """Verifica se main() executa backup e retorna 0 em sucesso."""
    test_args = ["main.py", "/fake/source", "/fake/destination"]
    
    with patch.object(sys, "argv", test_args), \
         patch("app.main.do_backup", return_value="/fake/backup_path") as mock_backup, \
         patch("app.main.setup_logger") as mock_logger:
        
        mock_logger.return_value = MagicMock()
        result = main()
        
        assert result == 0
        mock_backup.assert_called_once_with("/fake/source", "/fake/destination")


def test_main_backup_failure():
    """Verifica se main() retorna 1 quando backup falha."""
    test_args = ["main.py", "/fake/source", "/fake/destination"]
    
    with patch.object(sys, "argv", test_args), \
         patch("app.main.do_backup", side_effect=FileNotFoundError("Origem não encontrada")), \
         patch("app.main.setup_logger") as mock_logger:
        
        mock_logger.return_value = MagicMock()
        result = main()
        
        assert result == 1
