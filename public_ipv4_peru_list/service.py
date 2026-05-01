import time
from typing import List, Set

import requests

from .client import DbIpHttpClient
from .models import AsnEntry, PrefixRow
from .parsers import DbIpParser


class PeruIpv4Collector:
    def __init__(self, client: DbIpHttpClient) -> None:
        self.client = client

    def collect_from_country(
        self, country_url: str, sleep_seconds: float = 0.8
    ) -> tuple[List[PrefixRow], int, int]:
        country_soup = self.client.get_soup(country_url)
        asns = DbIpParser.extract_country_asns(country_soup, country_url)
        if not asns:
            raise RuntimeError("No se encontraron enlaces ASN en la pagina de pais.")

        consolidated: List[PrefixRow] = []
        global_seen: Set[tuple[str, str]] = set()
        limited_asns = 0

        print(f"[INFO] ASN encontrados: {len(asns)}")

        for idx, asn_entry in enumerate(asns, start=1):
            print(f"[INFO] ({idx}/{len(asns)}) AS{asn_entry.asn} - {asn_entry.name}")
            try:
                rows, reported_total = self._collect_asn_rows(asn_entry)
            except requests.RequestException as exc:
                print(f"[WARN] Error al leer {asn_entry.url}: {exc}")
                continue

            for row in rows:
                key = (row.asn, row.network)
                if key in global_seen:
                    continue
                consolidated.append(row)
                global_seen.add(key)

            if reported_total is not None and reported_total > len(rows):
                limited_asns += 1
                print(
                    "[WARN] DB-IP publica solo una parte en web para este ASN: "
                    f"mostrados={len(rows)} / total_reportado={reported_total}"
                )

            if sleep_seconds > 0:
                time.sleep(sleep_seconds)

        consolidated.sort(key=lambda r: (int(r.asn), r.network))
        return consolidated, len(asns), limited_asns

    def _collect_asn_rows(self, asn_entry: AsnEntry) -> tuple[List[PrefixRow], int | None]:
        asn_soup = self.client.get_soup(asn_entry.url)
        return DbIpParser.extract_ipv4_prefixes_for_asn(asn_soup, asn_entry)
