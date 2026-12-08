from dataclasses import dataclass, asdict
from pathlib import Path
import argparse
import json

CAI_SUSPECTE = ("\\Temp\\", "\\Roaming\\")
SUSPECTE_ID = {4625, 1102, 7045}


@dataclass
class Proces:
    pid: int
    nume: str
    user: str
    cale: str

    def e_suspect(self) -> bool:
        return any(cale_s in self.cale for cale_s in CAI_SUSPECTE)


@dataclass
class Eveniment:
    id: int
    nivel: str
    sursa: str
    cont: str
    mesaj: str

    def e_suspect(self) -> bool:
        return (self.id in SUSPECTE_ID) or (self.nivel == "critical")


def procese_din_json(cale) -> list[Proces]:
    with open(cale, encoding="utf-8") as f:
        return [Proces(**d) for d in json.load(f)]


def evenimente_din_json(cale) -> list[Eveniment]:
    with open(cale, encoding="utf-8") as f:
        return [Eveniment(**d) for d in json.load(f)]


@dataclass
class Inventar:
    procese: list[Proces]

    @classmethod
    def din_json(cls, cale) -> "Inventar":
        with open(cale, encoding="utf-8") as f:
            return cls([Proces(**d) for d in json.load(f)])

    def __len__(self) -> int:
        return len(self.procese)

    def suspecte(self) -> list[Proces]:
        return [p for p in self.procese if p.e_suspect()]

    def pe_user(self) -> dict[str, list[str]]:
        grupare: dict[str, list[str]] = {}
        for p in self.procese:
            grupare.setdefault(p.user, []).append(p.nume)
        return grupare


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("capturi")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    baza = Path(args.capturi)
    inv = Inventar.din_json(baza / "procese.json")
    ev = evenimente_din_json(baza / "evenimente.json")

    proc_suspecte = inv.suspecte()
    alarma = [e for e in ev if e.e_suspect()]

    if args.json:
        raport = {
            "procese_suspecte": [asdict(p) for p in proc_suspecte],
            "evenimente_alarma": [asdict(e) for e in alarma],
        }
        print(json.dumps(raport, indent=2, ensure_ascii=False))
    else:
        print(f"Procese: {len(inv)} | suspecte: {len(proc_suspecte)}")
        for p in proc_suspecte:
            print(f"  [{p.pid}] {p.nume}  ({p.user})  {p.cale}")
        print(f"Evenimente: {len(ev)} | alarma: {len(alarma)}")
        for e in alarma:
            print(f"  {e.id} [{e.nivel}] {e.cont}: {e.mesaj}")


if __name__ == "__main__":
    main()