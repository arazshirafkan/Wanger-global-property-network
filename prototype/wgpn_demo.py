"""WGPN Phase 0 demonstrator. Synthetic data only; never use in production."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
import hashlib
import hmac
import json
from typing import Any


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


@dataclass(frozen=True)
class VerificationRequest:
    request_id: str
    audience: str
    jurisdiction: str
    property_ref: str
    purpose: str
    requested_fields: tuple[str, ...]
    issued_at: str
    expires_at: str


@dataclass
class VerificationResponse:
    protocol_version: str
    request_id: str
    audience: str
    issuer: str
    jurisdiction: str
    source_name: str
    property_ref: str
    status: str
    result: dict[str, Any]
    queried_at: str
    source_effective_at: str
    limitations: list[str]
    signature_alg: str = "HMAC-SHA256-DEMO-ONLY"
    signature: str = ""

    def unsigned_payload(self):
        value = asdict(self)
        value.pop("signature")
        return value


class RegistryAdapter:
    def lookup(self, native_ref: str, fields: tuple[str, ...]) -> dict[str, Any]:
        raise NotImplementedError


class AlbionAdapter(RegistryAdapter):
    """Synthetic A schema: title_no, proprietor_name, tenure, charges."""
    records = {"ALB-001": {"title_no": "ALB-001", "proprietor_name": "SYNTHETIC PERSON A",
                           "tenure": "FREEHOLD", "charges": ["SYNTHETIC CHARGE"],
                           "record_updated": "2026-12-30T10:00:00Z"}}

    def lookup(self, native_ref, fields):
        row = self.records.get(native_ref)
        if row is None:
            return {"found": False}
        mapping = {"registered_proprietor": "proprietor_name", "tenure_type": "tenure",
                   "registered_charges": "charges", "source_record_updated_at": "record_updated"}
        return {"found": True, **{k: row[v] for k, v in mapping.items() if k in fields}}


class BorealiaAdapter(RegistryAdapter):
    """Synthetic B schema: dossier, personne_inscrite, nature_droit, suretes."""
    records = {"BR-77": {"dossier": "BR-77", "personne_inscrite": "SYNTHETIC PERSON B",
                         "nature_droit": "LEASEHOLD", "suretes": [],
                         "maj": "2026-12-29T08:30:00Z"}}

    def lookup(self, native_ref, fields):
        row = self.records.get(native_ref)
        if row is None:
            return {"found": False}
        mapping = {"registered_proprietor": "personne_inscrite", "tenure_type": "nature_droit",
                   "registered_charges": "suretes", "source_record_updated_at": "maj"}
        return {"found": True, **{k: row[v] for k, v in mapping.items() if k in fields}}


class RegistryNode:
    def __init__(self, jurisdiction, issuer, source_name, adapter, secret):
        self.jurisdiction, self.issuer = jurisdiction, issuer
        self.source_name, self.adapter, self._secret = source_name, adapter, secret

    def verify(self, request, native_ref):
        now = datetime.now(timezone.utc)
        issued = datetime.fromisoformat(request.issued_at.replace("Z", "+00:00"))
        expires = datetime.fromisoformat(request.expires_at.replace("Z", "+00:00"))
        if request.jurisdiction != self.jurisdiction:
            raise ValueError("JURISDICTION_MISMATCH")
        if now > expires or issued > now + timedelta(minutes=1):
            raise ValueError("REQUEST_EXPIRED_OR_NOT_YET_VALID")
        if not request.request_id or not request.audience or not request.purpose:
            raise ValueError("INVALID_REQUEST_ENVELOPE")
        result = self.adapter.lookup(native_ref, request.requested_fields)
        found = result.pop("found")
        status = "VERIFIED_MATCH" if found else "NO_MATCH_WITHIN_SCOPE"
        limitations = ["Synthetic registry; not an official source.",
                       "A registry match does not establish authority to sell.",
                       "Only requested fields and this source's coverage were checked.",
                       "No legal conclusion or title guarantee is provided."]
        stamp = now.isoformat().replace("+00:00", "Z")
        response = VerificationResponse(
            "0.1.0-demo", request.request_id, request.audience, self.issuer,
            self.jurisdiction, self.source_name, request.property_ref, status,
            result, stamp, result.get("source_record_updated_at", stamp), limitations)
        response.signature = hmac.new(self._secret, canonical_json(response.unsigned_payload()),
                                      hashlib.sha256).hexdigest()
        return response


def verify_demo_response(response, secret, expected_request_id, expected_audience):
    if response.request_id != expected_request_id or response.audience != expected_audience:
        return False
    expected = hmac.new(secret, canonical_json(response.unsigned_payload()), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, response.signature)


def make_request(jurisdiction, property_ref):
    now = datetime.now(timezone.utc)
    return VerificationRequest("req-demo-0001", "synthetic-buyer-app", jurisdiction,
        property_ref, "synthetic-sale-due-diligence",
        ("registered_proprietor", "tenure_type", "registered_charges", "source_record_updated_at"),
        now.isoformat().replace("+00:00", "Z"),
        (now + timedelta(minutes=2)).isoformat().replace("+00:00", "Z"))


def main():
    examples = [
        (RegistryNode("ALB", "node-alb-demo", "Albion Synthetic Register",
                      AlbionAdapter(), b"local-demo-secret-albion"),
         make_request("ALB", "WGPN:ALB:DEMO:ALB-001"), "ALB-001", b"local-demo-secret-albion"),
        (RegistryNode("BOR", "node-bor-demo", "Borealia Synthetic Register",
                      BorealiaAdapter(), b"local-demo-secret-borealia"),
         make_request("BOR", "WGPN:BOR:DEMO:BR-77"), "BR-77", b"local-demo-secret-borealia")]
    for node, request, native_ref, secret in examples:
        response = node.verify(request, native_ref)
        print(json.dumps(asdict(response), indent=2, ensure_ascii=False))
        print("signature_valid:", verify_demo_response(response, secret, request.request_id, request.audience))


if __name__ == "__main__":
    main()
