"""Live public-access regression tests. Remove printed test IDs after running."""
import json
import pathlib
import unittest
import urllib.error
import urllib.request
import uuid


class LeadAccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = dict(
            line.split("=", 1) for line in pathlib.Path(".env").read_text().splitlines()
            if line.startswith("VITE_SUPABASE_")
        )
        cls.url = config["VITE_SUPABASE_URL"].strip('"') + "/rest/v1/leads"
        cls.headers = {
            "apikey": config["VITE_SUPABASE_PUBLISHABLE_KEY"].strip('"'),
            "Content-Type": "application/json",
            "Prefer": "return=minimal",
            "User-Agent": "Mozilla/5.0",
        }

    def request(self, method, data=None, suffix=""):
        request = urllib.request.Request(
            self.url + suffix,
            data=json.dumps(data).encode() if data is not None else None,
            headers=self.headers,
            method=method,
        )
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    def valid_lead(self):
        return {
            "id": str(uuid.uuid4()), "nome": "Teste de segurança",
            "tipo_negocio": "Restaurante", "investimento": "1500",
            "whatsapp": "47999999999", "urgencia": "Nos próximos 30 dias",
        }

    def assert_rejected(self, changes):
        status, body = self.request("POST", self.valid_lead() | changes)
        self.assertIn(status, (401, 403))
        self.assertEqual(json.loads(body)["code"], "42501")

    def test_name_bounds(self):
        for name in (" ", "A", "A" * 101):
            with self.subTest(name_length=len(name)):
                self.assert_rejected({"nome": name})

    def test_business_bounds(self):
        for value in (None, "A", "A" * 101):
            with self.subTest(value=value):
                self.assert_rejected({"tipo_negocio": value})

    def test_investment_bounds(self):
        for value in (None, " ", "1" * 51):
            with self.subTest(value=value):
                self.assert_rejected({"investimento": value})

    def test_whatsapp_bounds(self):
        for value in (None, "123456789", "1" * 21):
            with self.subTest(value=value):
                self.assert_rejected({"whatsapp": value})

    def test_urgency_allowlist(self):
        for value in (None, "urgencia inventada"):
            with self.subTest(value=value):
                self.assert_rejected({"urgencia": value})

    def test_initial_status_only(self):
        self.assert_rejected({"status": "aprovado"})

    def test_public_submission_and_no_contact_access(self):
        lead = self.valid_lead()
        status, _ = self.request("POST", lead)
        self.assertEqual(status, 201)
        print("Test record to remove:", lead["id"], flush=True)
        suffix = "?id=eq." + lead["id"]
        status, body = self.request("GET", suffix=suffix)
        self.assertTrue(status in (401, 403) or (status == 200 and json.loads(body) == []))
        for method, data in (("PATCH", {"status": "aprovado"}), ("DELETE", None)):
            status, _ = self.request(method, data, suffix)
            self.assertIn(status, (401, 403, 204))
        # Confirm the record remains unchanged through a privileged read after running.


if __name__ == "__main__":
    unittest.main()