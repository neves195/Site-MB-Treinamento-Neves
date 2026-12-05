import json
from pathlib import Path

import yaml

from agent import filters
from agent.run import main

CFG = yaml.safe_load((Path(__file__).parent.parent / "config.yaml").read_text())
G, S = CFG["gpu"], CFG["ssd"]


def test_gpu_models_and_variants():
    assert filters.match_gpu("Placa RTX4060 8GB PNY", G)[0] == "rtx 4060"
    assert filters.match_gpu("RTX 4060 Ti 8GB", G)[0] == "rtx 4060 ti"
    assert filters.match_gpu("RX 7600 XT 16GB", G) is None          # 190W: fora da lista
    assert filters.match_gpu("RTX 4090", G) is None
    assert filters.match_gpu("RTX 3050 usada", G) is None


def test_ssd_rules():
    assert filters.match_ssd("SSD Kingston NV3 1TB M.2 NVMe", S) == "ssd:kingston"
    assert filters.match_ssd("SSD Kingston A400 1TB SATA", S) is None
    assert filters.match_ssd("SSD Genérico 1TB NVMe", S) is None
    assert filters.match_ssd("SSD Crucial P3 2TB NVMe", S) is None
    assert filters.match_ssd("SSD Externo Samsung T7 1TB NVMe", S) is None


def test_end_to_end_offline(capsys):
    main(["--fixtures", str(Path(__file__).parent / "fixtures")])
    out = capsys.readouterr().out
    assert "MLB-5" in out and "MLB-12" in out          # RX 7600 e WD SN580 entram
    assert "MLB-8 " not in out and not out.count("MLB-8\n")   # R$700 numa 4060: suspeito
    for bad in ("MLB-6", "MLB-7", "MLB-13", "MLB-14", "MLB-15", "MLB-16"):
        assert (bad + "\n") not in out + "\n"
