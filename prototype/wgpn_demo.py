"""WGPN Phase 0 demonstrator. Synthetic data only; never use in production."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
import hashlib
import hmac
import json
import uuid
from typing import Any


ALLOWED_FIELDS = frozenset({
    "registered_proprietor", "tenure_type", "registered_charges",
    "source_record_updated_at",
})
FIELD_TYPES = {
    "registered_proprietor": str,
    "tenure_type": str,
    "registered_charges": list,
    "source_record_updated_at": str,
}
MAX_REQUEST_LIFETIME = timedelta(minutes=5)
MAX_REQUEST_AGE = timedelta(minutes=5)


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def parse_timestamp(value: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError("INVALID_TIMESTAMP")
    try:
        normalised = value[:-1] + "+00:00" if value.endswith("Z") else value
        parsed = datetime.fromisoformat(normalised)
    except ValueError as exc:
        raise ValueError("INVALID_TIMESTAMP") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("TIMESTAMP_MUST_INCLUDE_TIMEZONE")
    return parsed.astimezone(timezone.utc)


@dataclass(frozen=True)
class VerificationRequest:
    request_id: str
    nonce: str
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
    request_digest: str
    audience: str
    issuer: str
    jurisdiction: str
    source_name: str
    property_ref: str
    status: str
    freshness_assessment: str
    result: dict[str, Any]
    queried_at: str
    source_effective_at: str | None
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
    def __init__(self, jurisdiction, issuer, source_name, adapter, secret, property_map):
        self.jurisdiction, self.issuer = jurisdiction, issuer
        self.source_name, self.adapter, self._secret = source_name, adapter, secret
        # Explicit demo-only WGPN alias -> jurisdiction-native identifier mapping.
        self.property_map = dict(property_map)
        # In-memory replay guard for demonstration only; production needs a shared,
        # durable, bounded replay store with atomic consume semantics.
        self._seen_nonces = set()

    def _validate_request(self, request, now):
        if request.jurisdiction != self.jurisdiction:
            raise ValueError("JURISDICTION_MISMATCH")
        required = (request.request_id, request.nonce, request.audience,
                    request.property_ref, request.purpose)
        if not all(isinstance(v, str) and v.strip() for v in required):
            raise ValueError("INVALID_REQUEST_ENVELOPE")
        if (len(request.request_id) > 128 or len(request.nonce) > 128
                or len(request.audience) > 256 or len(request.purpose) > 256
                or len(request.jurisdiction) > 32 or len(request.property_ref) > 512):
            raise ValueError("INVALID_REQUEST_ENVELOPE")
        if not isinstance(request.requested_fields, tuple) or not request.requested_fields:
            raise ValueError("INVALID_REQUESTED_FIELDS")
        if any(not isinstance(field, str) or not field.strip() for field in request.requested_fields):
            raise ValueError("INVALID_REQUESTED_FIELDS")
        if len(set(request.requested_fields)) != len(request.requested_fields):
            raise ValueError("DUPLICATE_REQUESTED_FIELDS")
        if any(field not in ALLOWED_FIELDS for field in request.requested_fields):
            raise ValueError("UNSUPPORTED_REQUESTED_FIELD")

        issued = parse_timestamp(request.issued_at)
        expires = parse_timestamp(request.expires_at)
        if issued > now + timedelta(seconds=30):
            raise ValueError("REQUEST_ISSUED_IN_FUTURE")
        if expires <= now or expires <= issued:
            raise ValueError("REQUEST_EXPIRED")
        if expires - issued > MAX_REQUEST_LIFETIME:
            raise ValueError("REQUEST_LIFETIME_TOO_LONG")
        if now - issued > MAX_REQUEST_AGE:
            raise ValueError("REQUEST_TOO_OLD")
        if request.nonce in self._seen_nonces:
            raise ValueError("REPLAY_DETECTED")
        native_ref = self.property_map.get(request.property_ref)
        if native_ref is None:
            raise ValueError("IDENTIFIER_NOT_RESOLVED")
        return native_ref

    @staticmethod
    def _validate_source_payload(payload, requested_fields):
        if type(payload) is not dict:
            raise ValueError("SOURCE_DATA_INVALID")
        # Copy the mapping and mutable list fields without mutating the adapter payload.
        result = dict(payload)
        found = result.pop("found", None)
        if type(found) is not bool:
            raise ValueError("SOURCE_DATA_INVALID")
        if any(not isinstance(key, str) for key in result):
            raise ValueError("SOURCE_DATA_INVALID")
        unexpected = set(result) - set(requested_fields)
        if unexpected:
            raise ValueError("SOURCE_RETURNED_UNREQUESTED_FIELD")
        if not found and result:
            raise ValueError("SOURCE_DATA_INVALID")
        if found:
            for field, value in result.items():
                expected_type = FIELD_TYPES.get(field)
                if value is None:
                    continue
                if expected_type is None or type(value) is not expected_type:
                    raise ValueError("SOURCE_DATA_INVALID")
                if field == "registered_charges":
                    if any(type(item) is not str or not item.strip() for item in value):
                        raise ValueError("SOURCE_DATA_INVALID")
                    result[field] = list(value)
                elif not value.strip():
                    raise ValueError("SOURCE_DATA_INVALID")
                if field == "source_record_updated_at":
                    try:
                        parse_timestamp(value)
                    except ValueError as exc:
                        raise ValueError("SOURCE_DATA_INVALID") from exc
        return found, result

    def verify(self, request):
        now = datetime.now(timezone.utc)
        native_ref = self._validate_request(request, now)
        self._seen_nonces.add(request.nonce)
        try:
            adapter_payload = self.adapter.lookup(native_ref, request.requested_fields)
        except TimeoutError as exc:
            raise ValueError("SOURCE_TIMEOUT") from exc
        except Exception as exc:
            # Do not expose adapter internals or source-specific exception details.
            raise ValueError("SOURCE_UNAVAILABLE") from exc
        found, result = self._validate_source_payload(adapter_payload, request.requested_fields)
        missing = sorted(
            field for field in request.requested_fields
            if field not in result or result[field] is None
        ) if found else []
        status = ("NO_MATCH_WITHIN_SCOPE" if not found else
                  "PARTIAL_RESULT" if missing else "VERIFIED_MATCH")
        limitations = ["Synthetic registry; not an official source.",
                       "A registry match does not establish authority to sell.",
                       "Only requested fields and this source's coverage were checked.",
                       "Freshness policy is not assessed by this demonstration.",
                       "No legal conclusion or title guarantee is provided."]
        if missing:
            limitations.append("Requested fields unavailable: " + ", ".join(missing))
        stamp = now.isoformat().replace("+00:00", "Z")
        # Unknown source-effective time stays unknown; never substitute query time.
        source_stamp = result.get("source_record_updated_at")
        if source_stamp is not None and parse_timestamp(source_stamp) > now + timedelta(seconds=30):
            raise ValueError("SOURCE_TIMESTAMP_IN_FUTURE")
        response = VerificationResponse(
            "0.1.0-demo", request.request_id,
            hashlib.sha256(canonical_json(asdict(request))).hexdigest(),
            request.audience, self.issuer, self.jurisdiction, self.source_name,
            request.property_ref, status, "NOT_ASSESSED_DEMO", result, stamp,
            source_stamp, limitations)
        response.signature = hmac.new(self._secret, canonical_json(response.unsigned_payload()),
                                      hashlib.sha256).hexdigest()
        return response


def verify_demo_response(response, secret, expected_request):
    """Verify demo integrity and bind the response to the complete expected request."""
    if response.signature_alg != "HMAC-SHA256-DEMO-ONLY":
        return False
    if (response.request_id != expected_request.request_id
            or response.audience != expected_request.audience
            or response.jurisdiction != expected_request.jurisdiction
            or response.property_ref != expected_request.property_ref):
        return False
    expected_digest = hashlib.sha256(canonical_json(asdict(expected_request))).hexdigest()
    if not hmac.compare_digest(response.request_digest, expected_digest):
        return False
    expected = hmac.new(secret, canonical_json(response.unsigned_payload()), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, response.signature)


def make_request(jurisdiction, property_ref, **overrides):
    now = datetime.now(timezone.utc)
    values = dict(
        request_id="req-" + uuid.uuid4().hex,
        nonce=uuid.uuid4().hex,
        audience="synthetic-buyer-app",
        jurisdiction=jurisdiction,
        property_ref=property_ref,
        purpose="synthetic-sale-due-diligence",
        requested_fields=("registered_proprietor", "tenure_type", "registered_charges",
                          "source_record_updated_at"),
        issued_at=now.isoformat().replace("+00:00", "Z"),
        expires_at=(now + timedelta(minutes=2)).isoformat().replace("+00:00", "Z"),
    )
    values.update(overrides)
    return VerificationRequest(**values)


def main():
    examples = [
        (RegistryNode("ALB", "node-alb-demo", "Albion Synthetic Register",
                      AlbionAdapter(), b"local-demo-secret-albion",
                      {"WGPN:ALB:DEMO:ALB-001": "ALB-001"}),
         make_request("ALB", "WGPN:ALB:DEMO:ALB-001"), b"local-demo-secret-albion"),
        (RegistryNode("BOR", "node-bor-demo", "Borealia Synthetic Register",
                      BorealiaAdapter(), b"local-demo-secret-borealia",
                      {"WGPN:BOR:DEMO:BR-77": "BR-77"}),
         make_request("BOR", "WGPN:BOR:DEMO:BR-77"), b"local-demo-secret-borealia")]
    for node, request, secret in examples:
        response = node.verify(request)
        print(json.dumps(asdict(response), indent=2, ensure_ascii=False))
        print("signature_valid:", verify_demo_response(response, secret, request))


if __name__ == "__main__":
    main()
