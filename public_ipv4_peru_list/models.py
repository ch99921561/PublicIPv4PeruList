from dataclasses import dataclass


@dataclass(frozen=True)
class AsnEntry:
    asn: str
    name: str
    url: str


@dataclass(frozen=True)
class PrefixRow:
    asn: str
    asn_name: str
    asn_url: str
    network: str
