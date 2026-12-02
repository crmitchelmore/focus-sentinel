import importlib.util
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch


source = pathlib.Path(__file__).with_name("runner-policy.py")
spec = importlib.util.spec_from_file_location("runner_policy", source)
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)


class FocusRunnerAdmissionTests(unittest.TestCase):
    def test_pull_request_requires_approved_repository_number_and_revision(self):
        repo = "crmitchelmore/focus-sentinel"
        approved_sha = "a" * 40
        env = {"GITHUB_ACTOR": "bravostation", "GITHUB_REPOSITORY": repo,
               "GITHUB_EVENT_NAME": "pull_request"}
        cases = [
            (repo, 7, approved_sha, True),
            (repo, 7, "b" * 40, False),
            (repo, 8, approved_sha, False),
            ("example/focus-sentinel", 7, approved_sha, False),
        ]
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / "approved-pull-requests.json").write_text(
                json.dumps({repo: {"7": approved_sha}})
            )
            with patch.object(policy, "ROOT", root):
                for head_repo, number, sha, trusted in cases:
                    with self.subTest(head_repo=head_repo, number=number, sha=sha):
                        event = {
                            "number": number, "repository": {"full_name": repo},
                            "pull_request": {"head": {"repo": {"full_name": head_repo}, "sha": sha}},
                        }
                        self.assertEqual(policy.trusted(env, event), trusted)


if __name__ == "__main__":
    unittest.main()
