import unittest
from dataclasses import replace
from datetime import datetime, timezone, timedelta
from prototype.wgpn_demo import AlbionAdapter, BorealiaAdapter, RegistryNode, make_request, verify_demo_response


class WgpnDemoTests(unittest.TestCase):
    def setUp(self):
        self.secret_a, self.secret_b = b"test-secret-albion", b"test-secret-borealia"
        self.node_a = RegistryNode("ALB", "node-a", "Synthetic A", AlbionAdapter(), self.secret_a)
        self.node_b = RegistryNode("BOR", "node-b", "Synthetic B", BorealiaAdapter(), self.secret_b)

    def test_two_native_schemas_normalise_to_common_concepts(self):
        a = self.node_a.verify(make_request("ALB", "WGPN:ALB:DEMO:1"), "ALB-001")
        b = self.node_b.verify(make_request("BOR", "WGPN:BOR:DEMO:2"), "BR-77")
        self.assertEqual(a.status, "VERIFIED_MATCH")
        self.assertEqual(b.status, "VERIFIED_MATCH")
        self.assertEqual(a.result["tenure_type"], "FREEHOLD")
        self.assertEqual(b.result["tenure_type"], "LEASEHOLD")
        self.assertIn("registered_proprietor", a.result)
        self.assertIn("registered_proprietor", b.result)

    def test_signature_is_bound_to_request_and_audience(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        res = self.node_a.verify(req, "ALB-001")
        self.assertTrue(verify_demo_response(res, self.secret_a, req.request_id, req.audience))
        self.assertFalse(verify_demo_response(res, self.secret_a, "other", req.audience))
        self.assertFalse(verify_demo_response(res, self.secret_a, req.request_id, "other-app"))

    def test_tampering_is_detected(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        res = self.node_a.verify(req, "ALB-001")
        res.result["registered_proprietor"] = "ATTACKER"
        self.assertFalse(verify_demo_response(res, self.secret_a, req.request_id, req.audience))

    def test_no_match_is_limited_to_source_scope(self):
        res = self.node_a.verify(make_request("ALB", "WGPN:ALB:DEMO:X"), "UNKNOWN")
        self.assertEqual(res.status, "NO_MATCH_WITHIN_SCOPE")
        self.assertTrue(any("coverage" in x for x in res.limitations))

    def test_jurisdiction_mismatch_rejected(self):
        with self.assertRaisesRegex(ValueError, "JURISDICTION_MISMATCH"):
            self.node_a.verify(make_request("BOR", "WGPN:BOR:DEMO:2"), "ALB-001")

    def test_expired_request_rejected(self):
        req = make_request("ALB", "WGPN:ALB:DEMO:1")
        old = datetime.now(timezone.utc) - timedelta(minutes=5)
        expired = replace(req, issued_at=(old-timedelta(minutes=2)).isoformat(),
                          expires_at=(old-timedelta(minutes=1)).isoformat())
        with self.assertRaisesRegex(ValueError, "REQUEST_EXPIRED"):
            self.node_a.verify(expired, "ALB-001")


if __name__ == "__main__":
    unittest.main()
