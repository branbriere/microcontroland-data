# Convertit un relevé de l'Œil (.jsonl) en fichier binaire pour sts 2.1.2 : bits bruts des lignes {"t":"f"} dans l'ordre,
# en ne gardant que la source demandée (champ "src", par défaut S6). Écrit par Claude, 08/12/2026.
# Usage : python -I -X utf8 jsonl_vers_bin.py releve.jsonl sortie.bin [S6]
import json, sys
src_voulue = sys.argv[3] if len(sys.argv) > 3 else "S6"
n = autres = 0
with open(sys.argv[2], "wb") as out:
    for ligne in open(sys.argv[1], encoding="utf-8"):
        try:
            o = json.loads(ligne)
        except ValueError:
            continue
        if o.get("t") != "f":
            continue
        if o.get("src", "V5") != src_voulue:
            autres += 1
            continue
        b = bytes.fromhex(o["brut"])
        assert len(b) == 1024, "bloc incomplet"
        out.write(b)
        n += 1
print(f"{n} blocs {src_voulue} écrits ({n * 8192} bits), {autres} blocs d'une autre source ignorés")
