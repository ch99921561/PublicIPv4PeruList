import re
from typing import List, Set
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .models import AsnEntry, PrefixRow

CIDR_V4_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}/\d{1,2}$")


class DbIpParser:
    @staticmethod
    def extract_country_asns(soup: BeautifulSoup, country_url: str) -> List[AsnEntry]:
        entries: List[AsnEntry] = []
        seen: Set[str] = set()

        for link in soup.select("a[href]"):
            href = (link.get("href") or "").strip()
            if not re.fullmatch(r"/as\d+", href):
                continue

            asn = href.removeprefix("/as")
            if asn in seen:
                continue

            name = " ".join(link.get_text(" ", strip=True).split())
            entries.append(AsnEntry(asn=asn, name=name, url=urljoin(country_url, href)))
            seen.add(asn)

        return entries

    @staticmethod
    def extract_ipv4_prefixes_for_asn(
        soup: BeautifulSoup, asn_entry: AsnEntry
    ) -> tuple[List[PrefixRow], int | None]:
        heading = soup.find(
            lambda tag: tag.name in {"h4", "h5", "h6"}
            and "IPv4 Prefixes for AS" in tag.get_text(" ", strip=True)
        )
        if not heading:
            return [], None

        table = heading.find_next("table")
        if not table:
            return [], None

        heading_text = heading.get_text(" ", strip=True)
        total_match = re.search(r"of\s+([\d,]+)\s+networks", heading_text)
        total_networks = int(total_match.group(1).replace(",", "")) if total_match else None

        rows: List[PrefixRow] = []
        seen_networks: Set[str] = set()

        for tr in table.select("tbody tr"):
            first_td = tr.find("td")
            if not first_td:
                continue

            network = first_td.get_text(" ", strip=True)
            if not CIDR_V4_RE.fullmatch(network):
                continue
            if network in seen_networks:
                continue

            rows.append(
                PrefixRow(
                    asn=asn_entry.asn,
                    asn_name=asn_entry.name,
                    asn_url=asn_entry.url,
                    network=network,
                )
            )
            seen_networks.add(network)

        return rows, total_networks
