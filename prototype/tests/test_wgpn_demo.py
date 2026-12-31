import hashlib
import hmac
import unittest
from dataclasses import replace
from datetime import datetime, timezone, timedelta
from prototype.wgpn_demo import (
    AlbionAdapter, BorealiaAdapter, RegistryNode, canonical_json, make_request,
    verify_demo_response,
)


class WgpnDemoTests(unittest.TestCase):
    def setUp(self):
        self.secret_a, self.secret_b = b"test-secret-albion", b"test-secret-borealia"
        self.node_a = RegistryNode("ALB", "node-a", "Synthetic A", AlbionAdapter(), self.secret_a,
                                   {"WGPN:ALB:DEMO:1": "ALB-001", "WGPN:ALB:DEMO:MISSING": "ALB-MISSING"})
        self.node_b = RegistryNode("BOR", "node-b", "Synthetic B", BorealiaAdapter(), self.secret_b,
                                   {"WGPN:BOR:DEMO:2": "BR-77"})

    def _resign(self, response, secret):
        response.signature = hmac.new(secret, canonical_json(response.unsigned_payload()),
                                      hashlib.sha256).hexdigest()
        return response

    def test_two_native_schemas_normalise_to_common_concepts(self):
        req_a = make_request("ALB", "WGPN:ALB:DEMO:1")
        req_b = make_request("BOR", "WGPN:BOR:DEMO:2")
        a, b = self.node_a.verify(req_a), self.node_b.verify(req_b)
        self.assertEqual(a.status, "VERIFIED_MATCH")
        self.assertEqual(b.status, "VERIFIED_MATCH")
        self.assertEqual(a.result["tenure_type"], "FREEHOLD")
        self.assertEqual(b.result["tenure_type"], "LEASEHOLD")
        self.assertIn("registered_proprietor", a.result)
        self.assertIn("registered_proprietor", b.result)
        self.assertEqual(a.freshness_assessment, "NOT_ASSESSED_DEMO")

    def test_response_is_bound_to_complete_request_and_audience(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        res = self.node_a.verify(req)
        self.assertTrue(verify_demo_response(res, self.secret_a, req))
        self.assertFalse(verify_demo_response(res, self.secret_a, replace(req, purpose="different-purpose")))
        self.assertFalse(verify_demo_response(res, self.secret_a, replace(req, audience="other-app")))

    def test_response_property_ref_mismatch_rejected_even_with_valid_signature(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        res = self.node_a.verify(req)
        altered = self._resign(replace(res, property_ref="WGPN:ALB:DEMO:OTHER"), self.secret_a)
        self.assertFalse(verify_demo_response(altered, self.secret_a, req))

    def test_response_jurisdiction_mismatch_rejected_even_with_valid_signature(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        res = self.node_a.verify(req)
        altered = self._resign(replace(res, jurisdiction="BOR"), self.secret_a)
        self.assertFalse(verify_demo_response(altered, self.secret_a, req))

    def test_tampering_is_detected(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        res = self.node_a.verify(req)
        res.result["registered_proprietor"] = "ATTACKER"
        self.assertFalse(verify_demo_response(res, self.secret_a, req))

    def test_unmapped_property_identifier_is_not_reported_as_no_match(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:UNKNOWN")
        with self.assertRaisesRegex(ValueError, "IDENTIFIER_NOT_RESOLVED"):
            self.node_a.verify(req)

    def test_no_match_is_limited_to_source_scope(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:MISSING")
        res = self.node_a.verify(req)
        self.assertEqual(res.status, "NO_MATCH_WITHIN_SCOPE")
        self.assertTrue(any("coverage" in x for x in res.limitations))

    def test_jurisdiction_mismatch_rejected(self):
        req = make_request("BOR", "WGPN:BOR:DEMO:2")
        with self.assertRaisesRegex(ValueError, "JURISDICTION_MISMATCH"):
            self.node_a.verify(req)

    def test_expired_request_rejected(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        old = datetime.now(timezone.utc) - timedelta(minutes=5)
        expired = replace(req, issued_at=(old-timedelta(minutes=2)).isoformat(),
                          expires_at=(old-timedelta(minutes=1)).isoformat())
        with self.assertRaisesRegex(ValueError, "REQUEST_EXPIRED"):
            self.node_a.verify(expired)

    def test_future_issued_request_rejected(self):
        future = datetime.now(timezone.utc) + timedelta(minutes=2)
        req = make_request("ALB", "WGPN:ALB:DEMO:1", issued_at=future.isoformat())
        with self.assertRaisesRegex(ValueError, "REQUEST_ISSUED_IN_FUTURE"):
            self.node_a.verify(req)

    def test_overlong_request_lifetime_rejected(self):
        now = datetime.now(timezone.utc)
        req = make_request("ALB", "WGPN:ALB:DEMO:1",
                           issued_at=now.isoformat(),
                           expires_at=(now + timedelta(hours=1)).isoformat())
        with self.assertRaisesRegex(ValueError, "REQUEST_LIFETIME_TOO_LONG"):
            self.node_a.verify(req)

    def test_unknown_requested_field_rejected(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1", requested_fields=("owner_password",))
        with self.assertRaisesRegex(ValueError, "UNSUPPORTED_REQUESTED_FIELD"):
            self.node_a.verify(req)

    def test_timezone_is_required(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1", issued_at="2026-12-31T12:00:00")
        with self.assertRaisesRegex(ValueError, "TIMESTAMP_MUST_INCLUDE_TIMEZONE"):
            self.node_a.verify(req)

    def test_replayed_nonce_is_rejected(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        self.node_a.verify(req)
        with self.assertRaisesRegex(ValueError, "REPLAY_DETECTED"):
            self.node_a.verify(req)

    def test_missing_requested_source_field_is_partial_not_match(self):
        class PartialAdapter:
            def lookup(self, native_ref, fields):
                return {"found": True, "registered_proprietor": "SYNTHETIC PERSON"}

        node = RegistryNode("ALB", "node-a", "Synthetic A", PartialAdapter(), self.secret_a,
                            {"WGPN:ALB:DEMO:1": "ALB-001"})
        req = make_request("ALB", "WGPN:ALB:DEMO:1",
                           requested_fields=("registered_proprietor", "tenure_type"))
        res = node.verify(req)
        self.assertEqual(res.status, "PARTIAL_RESULT")
        self.assertTrue(any("tenure_type" in item for item in res.limitations))
        self.assertIsNone(res.source_effective_at)

    def test_null_requested_source_value_is_partial(self):
        class NullValueAdapter:
            def lookup(self, native_ref, fields):
                return {"found": True, "registered_proprietor": "SYNTHETIC PERSON",
                        "tenure_type": None}

        node = RegistryNode("ALB", "node-a", "Synthetic A", NullValueAdapter(), self.secret_a,
                            {"WGPN:ALB:DEMO:1": "ALB-001"})
        req = make_request("ALB", "WGPN:ALB:DEMO:1",
                           requested_fields=("registered_proprietor", "tenure_type"))
        res = node.verify(req)
        self.assertEqual(res.status, "PARTIAL_RESULT")
        self.assertTrue(any("tenure_type" in item for item in res.limitations))

    def test_adapter_payload_is_not_mutated(self):
        payload = {"found": True, "registered_proprietor": "SYNTHETIC PERSON"}
        class ReusedPayloadAdapter:
            def lookup(self, native_ref, fields):
                return payload

        node = RegistryNode("ALB", "node-a", "Synthetic A", ReusedPayloadAdapter(), self.secret_a,
                            {"WGPN:ALB:DEMO:1": "ALB-001"})
        req = make_request("ALB", "WGPN:ALB:DEMO:1",
                           requested_fields=("registered_proprietor",))
        node.verify(req)
        self.assertEqual(payload, {"found": True, "registered_proprietor": "SYNTHETIC PERSON"})

    def test_adapter_cannot_return_unrequested_fields(self):
        class LeakyAdapter:
            def lookup(self, native_ref, fields):
                return {"found": True, "registered_proprietor": "SYNTHETIC PERSON",
                        "private_identifier": "MUST_NOT_LEAK"}

        node = RegistryNode("ALB", "node-a", "Synthetic A", LeakyAdapter(), self.secret_a,
                            {"WGPN:ALB:DEMO:1": "ALB-001"})
        req = make_request("ALB", "WGPN:ALB:DEMO:1",
                           requested_fields=("registered_proprietor",))
        with self.assertRaisesRegex(ValueError, "SOURCE_RETURNED_UNREQUESTED_FIELD"):
            node.verify(req)

    def test_adapter_wrong_field_types_rejected(self):
        bad_payloads = [
            {"found": True, "registered_proprietor": ["not", "a", "string"]},
            {"found": True, "tenure_type": 7},
            {"found": True, "registered_charges": "not-a-list"},
            {"found": True, "registered_charges": ["valid", 3]},
            {"found": True, "source_record_updated_at": 123},
            {"found": "true", "registered_proprietor": "SYNTHETIC PERSON"},
        ]
        for payload in bad_payloads:
            with self.subTest(payload=payload):
                class BadAdapter:
                    def lookup(self, native_ref, fields):
                        return payload

                node = RegistryNode("ALB", "node-a", "Synthetic A", BadAdapter(), self.secret_a,
                                    {"WGPN:ALB:DEMO:1": "ALB-001"})
                req = make_request("ALB", "WGPN:ALB:DEMO:1",
                                   requested_fields=tuple(k for k in payload if k != "found"))
                with self.assertRaisesRegex(ValueError, "SOURCE_DATA_INVALID"):
                    node.verify(req)

    def test_malformed_source_timestamp_is_normalised_to_source_data_invalid(self):
        class MalformedTimestampAdapter:
            def lookup(self, native_ref, fields):
                return {"found": True, "source_record_updated_at": "not-a-timestamp"}

        node = RegistryNode("ALB", "node-a", "Synthetic A", MalformedTimestampAdapter(), self.secret_a,
                            {"WGPN:ALB:DEMO:1": "ALB-001"})
        req = make_request("ALB", "WGPN:ALB:DEMO:1",
                           requested_fields=("source_record_updated_at",))
        with self.assertRaisesRegex(ValueError, "SOURCE_DATA_INVALID"):
            node.verify(req)

    def test_adapter_timeout_is_normalised(self):
        class TimeoutAdapter:
            def lookup(self, native_ref, fields):
                raise TimeoutError("internal detail must not escape")

        node = RegistryNode("ALB", "node-a", "Synthetic A", TimeoutAdapter(), self.secret_a,
                            {"WGPN:ALB:DEMO:1": "ALB-001"})
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        with self.assertRaisesRegex(ValueError, "SOURCE_TIMEOUT"):
            node.verify(req)

    def test_adapter_failure_is_normalised_without_leaking_details(self):
        class BrokenAdapter:
            def lookup(self, native_ref, fields):
                raise RuntimeError("secret database password")

        node = RegistryNode("ALB", "node-a", "Synthetic A", BrokenAdapter(), self.secret_a,
                            {"WGPN:ALB:DEMO:1": "ALB-001"})
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        with self.assertRaisesRegex(ValueError, "SOURCE_UNAVAILABLE") as ctx:
            node.verify(req)
        self.assertNotIn("secret database password", str(ctx.exception))

    def test_future_source_timestamp_is_rejected(self):
        class FutureAdapter:
            def lookup(self, native_ref, fields):
                return {"found": True, "source_record_updated_at": "2099-01-01T00:00:00Z"}

        node = RegistryNode("ALB", "node-a", "Synthetic A", FutureAdapter(), self.secret_a,
                            {"WGPN:ALB:DEMO:1": "ALB-001"})
        req = make_request("ALB", "WGPN:ALB:DEMO:1",
                           requested_fields=("source_record_updated_at",))
        with self.assertRaisesRegex(ValueError, "SOURCE_TIMESTAMP_IN_FUTURE"):
            node.verify(req)


if __name__ == "__main__":
    unittest.main()
