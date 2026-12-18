"""Run from the repository root with python -m unittest discover -s tests -p test_docker.py -v"""
import io
import subprocess
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from modules import dockerhub_manager as hub


class DockerTests(unittest.TestCase):
    def flow(self, action, answers, output="", failure=None):
        stream = io.StringIO()
        with patch("builtins.input", side_effect=answers), redirect_stdout(stream), \
                patch.object(hub.subprocess, "run", side_effect=failure) as run:
            run.return_value.stdout = output
            action()
        return stream.getvalue(), run

    def test_local_partial_case(self):
        text, run = self.flow(hub.search_local_image_flow, ["BUN"], "ubuntu:latest\ndemo:v1")
        self.assertIn("ubuntu:latest", text)
        self.assertNotIn("demo", text)
        self.assertEqual(run.call_args.args[0][:2], ["docker", "images"])

    def test_local_tag(self):
        text, _ = self.flow(hub.search_local_image_flow, ["V1"], "demo:v1")
        self.assertIn("demo:v1", text)

    def test_no_local_matches(self):
        text, _ = self.flow(hub.search_local_image_flow, ["missing"], "ubuntu:latest")
        self.assertIn("No matching", text)

    def test_blank_keyword(self):
        for action in [hub.search_local_image_flow, hub.search_dockerhub_flow]:
            self.flow(action, [" "])[1].assert_not_called()

    def test_search(self):
        text, run = self.flow(hub.search_dockerhub_flow, ["nginx"], "nginx\t12\tWeb server")
        self.assertIn("Web server", text)
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[:2], ["docker", "search"])
        self.assertEqual(cmd[-1], "nginx")

    def test_empty_search(self):
        self.assertIn("No Docker Hub", self.flow(hub.search_dockerhub_flow, ["nginx"])[0])

    def test_search_option_rejected(self):
        self.flow(hub.search_dockerhub_flow, ["--help"])[1].assert_not_called()

    def test_default_tag(self):
        text, run = self.flow(hub.pull_image_flow, ["alpine", "", "Y"])
        self.assertEqual(run.call_args.args[0], ["docker", "pull", "alpine:latest"])
        self.assertTrue(run.call_args.kwargs["check"])
        self.assertIn("available locally", text)

    def test_custom_tag(self):
        _, run = self.flow(hub.pull_image_flow, ["team/app", "v2", "yes"])
        self.assertEqual(run.call_args.args[0][-1], "team/app:v2")

    def test_cancel(self):
        self.flow(hub.pull_image_flow, ["alpine", "", "n"])[1].assert_not_called()

    def test_invalid_names_and_tags(self):
        for name, tag in [("UPPER",""), ("--flag",""), ("a","bad tag"),
                          ("x.io/y",""), ("a","v"*129), ("","")]:
            self.flow(hub.pull_image_flow, [name, tag])[1].assert_not_called()

    def test_timeout(self):
        text, _ = self.flow(hub.search_dockerhub_flow, ["nginx"],
                            failure=subprocess.TimeoutExpired("docker", 30))
        self.assertIn("timed out", text)

    def test_no_cli(self):
        text, _ = self.flow(hub.search_local_image_flow, ["demo"], failure=FileNotFoundError())
        self.assertIn("not found", text)

    def test_offline(self):
        text, _ = self.flow(hub.pull_image_flow, ["alpine", "", "y"],
                            failure=subprocess.CalledProcessError(1, "docker", stderr="offline"))
        self.assertIn("offline", text)
        self.assertNotIn("available locally", text)


if __name__ == "__main__":
    unittest.main()
