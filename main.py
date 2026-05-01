import argparse
import sys
from pathlib import Path

from public_ipv4_peru_list.client import DbIpHttpClient
from public_ipv4_peru_list.config import (
    DEFAULT_COUNTRY_URL,
    DEFAULT_CSV_NAME,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_SLEEP_SECONDS,
    DEFAULT_TIMEOUT_SECONDS,
    DEFAULT_TXT_NAME,
)
from public_ipv4_peru_list.exporters import OutputWriter
from public_ipv4_peru_list.service import PeruIpv4Collector


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Extrae ASN de https://db-ip.com/country/PE, ingresa a cada ASN y "
            "consolida prefijos IPv4 de la columna Network."
        )
    )
    parser.add_argument("--country-url", default=DEFAULT_COUNTRY_URL)
    parser.add_argument("--sleep", type=float, default=DEFAULT_SLEEP_SECONDS)
    parser.add_argument("--csv", default=DEFAULT_CSV_NAME)
    parser.add_argument("--txt", default=DEFAULT_TXT_NAME)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    print(f"[INFO] Leyendo ASN desde: {args.country_url}")
    client = DbIpHttpClient(timeout_seconds=args.timeout)
    collector = PeruIpv4Collector(client)

    try:
        consolidated, asn_count, limited_asns = collector.collect_from_country(
            country_url=args.country_url,
            sleep_seconds=args.sleep,
        )
    except RuntimeError as exc:
        print(f"[ERROR] {exc}")
        return 1

    writer = OutputWriter(output_dir=Path(args.output_dir))
    csv_path = writer.write_csv(consolidated, args.csv)
    txt_path = writer.write_txt(consolidated, args.txt)

    print(f"[OK] ASN procesados: {asn_count}")
    print(f"[OK] Prefijos IPv4 consolidados: {len(consolidated)}")
    print(f"[OK] Archivo CSV: {csv_path}")
    print(f"[OK] Archivo TXT: {txt_path}")

    if limited_asns:
        print(
            "[NOTE] La web publica de DB-IP limita la lista IPv4 por ASN "
            f"(detectado en {limited_asns} ASN)."
        )
        print("[NOTE] Para listado completo por ASN debes usar su API/DB licenciada.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
