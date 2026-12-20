"""Test mínimo para que el CI tenga algo que correr desde el día 1."""

import tracker
from tracker.main import main


def test_paquete_importa():
    assert tracker.__version__


def test_main_termina_ok(capsys):
    assert main() == 0
    assert "Rastreador" in capsys.readouterr().out
