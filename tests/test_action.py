import unittest
import entrypoint

class TestOpenAPILint(unittest.TestCase):
    def test_valid_and_missing_fields(self):
        valid = {
            "openapi": "3.1.0",
            "paths": {"/users": {"get": {"operationId": "listUsers", "responses": {"200": {}, "400": {}}}}},
        }
        self.assertEqual(entrypoint.lint_openapi(valid)["warnings"], [])
        invalid = {"openapi": "3.0.0", "paths": {"/items": {"post": {"responses": {"200": {}}}}}}
        self.assertEqual(len(entrypoint.lint_openapi(invalid)["warnings"]), 2)

if __name__ == "__main__":
    unittest.main()
