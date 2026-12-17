import unittest
from copy import deepcopy
from fastapi.testclient import TestClient
from app import app, SAMPLE_DOC, SAMPLE_PLAN, validate_plan, render_code, mock_tests

class TestIntegration(unittest.TestCase):
    def test_sample_api(self):
        response = TestClient(app).post("/api/generate", json={"mode":"sample"})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertTrue(all(t["status"] == "pass" for t in result["checks"]))
        self.assertFalse(result["production_approved"])
        compile(result["code"], "integration.py", "exec")

    def test_ai_route_with_mocked_provider(self):
        from unittest.mock import patch
        plan = deepcopy(SAMPLE_PLAN)
        plan["name"] = "Another SaaS"
        plan["base_url"] = "https://api.another.example"
        plan["users"]["path"] = "/members"
        plan["usage"]["path"] = "/metrics"
        docs = SAMPLE_DOC.replace("https://api.workdesk.example", plan["base_url"]).replace("/v1/users", "/members").replace("/v1/usage", "/metrics")
        with patch("app.llm_plan", return_value=(plan, "mocked-provider")) as model:
            response = TestClient(app).post("/api/generate", json={"mode":"ai", "documentation":docs})
        model.assert_called_once_with(docs.strip())
        self.assertEqual(response.status_code, 200)
        self.assertIn("/members", response.json()["code"])
        self.assertEqual(response.json()["model"], "mocked-provider")

    def test_invented_path_rejected(self):
        plan = deepcopy(SAMPLE_PLAN)
        plan["users"]["path"] = "/invented"
        with self.assertRaises(ValueError):
            validate_plan(plan, SAMPLE_DOC)

    def test_private_docs_rejected(self):
        from app import fetch_docs
        with self.assertRaises(ValueError):
            fetch_docs("https://127.0.0.1")

    def test_missing_usage(self):
        plan = deepcopy(SAMPLE_PLAN)
        plan["usage"] = None
        plan = validate_plan(plan, SAMPLE_DOC)
        self.assertEqual(mock_tests(plan, render_code(plan))[2]["status"], "skip")

    def test_prompt_code_is_data(self):
        plan = deepcopy(SAMPLE_PLAN)
        plan["notes"] = "'\nimport subprocess\n"
        code = render_code(validate_plan(plan, SAMPLE_DOC))
        compile(code, "integration.py", "exec")
        import ast
        tree = ast.parse(code)
        self.assertFalse(any(isinstance(n, ast.Import) and any(a.name=="subprocess" for a in n.names) for n in ast.walk(tree)))

if __name__ == "__main__":
    unittest.main()
