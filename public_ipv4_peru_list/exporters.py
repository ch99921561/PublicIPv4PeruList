import csv
from pathlib import Path
from typing import Iterable

from .models import PrefixRow


class OutputWriter:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def write_csv(self, prefixes: Iterable[PrefixRow], csv_name: str) -> Path:
        csv_path = self.output_dir / csv_name
        rows = list(prefixes)

        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["asn", "asn_name", "network", "asn_url"])
            for row in rows:
                writer.writerow([row.asn, row.asn_name, row.network, row.asn_url])

        return csv_path

    def write_txt(self, prefixes: Iterable[PrefixRow], txt_name: str) -> Path:
        txt_path = self.output_dir / txt_name
        rows = list(prefixes)

        with txt_path.open("w", encoding="utf-8") as f:
            for row in rows:
                f.write(f"AS{row.asn}\t{row.network}\t{row.asn_name}\n")

        return txt_path
