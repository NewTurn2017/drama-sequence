from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import cast


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "drama_image_package.py"


def read_json_object(path: Path) -> dict[str, object]:
    raw = cast(object, json.loads(path.read_text(encoding="utf-8")))
    if not isinstance(raw, dict):
        raise AssertionError(f"Expected JSON object at {path}")
    return cast(dict[str, object], raw)


def read_scene_objects(manifest: dict[str, object]) -> list[dict[str, object]]:
    scenes = manifest.get("scenes")
    if not isinstance(scenes, list):
        raise AssertionError("manifest scenes must be a list")
    scene_items = cast(list[object], scenes)
    result: list[dict[str, object]] = []
    for scene in scene_items:
        if not isinstance(scene, dict):
            raise AssertionError("manifest scene must be an object")
        result.append(cast(dict[str, object], scene))
    return result


def string_field(mapping: dict[str, object], key: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str):
        raise AssertionError(f"{key} must be a string")
    return value


def read_jsonl_objects(path: Path) -> list[dict[str, object]]:
    result: list[dict[str, object]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        raw = cast(object, json.loads(line))
        if not isinstance(raw, dict):
            raise AssertionError(f"Expected JSON object line at {path}")
        result.append(cast(dict[str, object], raw))
    return result


class DramaImagePackageTest(unittest.TestCase):
    def test_skill_documents_real_image_generation_boundary(self) -> None:
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
        ai_prompt_text = (ROOT / "AI_INSTALL_PROMPT.md").read_text(encoding="utf-8")

        for text in (skill_text, readme_text, ai_prompt_text):
            self.assertIn("image_gen", text)
            self.assertIn("mock", text.lower())
        self.assertIn("실제 AI 이미지는 활성 Codex 에이전트가", skill_text)
        self.assertIn("텍스트 파일만 만들고 멈추면 실패", skill_text)
        self.assertIn("does not call the built-in image generator", ai_prompt_text)

    def test_sample_package_writes_matching_prompt_and_png_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "package"
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "package",
                    "--sample",
                    "--scene-limit",
                    "2",
                    "--out",
                    str(out),
                    "--mock-images",
                    "--workers",
                    "2",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertIn('"ok": true', result.stdout)
            manifest = read_json_object(out / "manifest.json")
            self.assertEqual(manifest["sceneCount"], 2)
            requests = (out / "imagegen_requests.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(requests), 2)

            for scene in read_scene_objects(manifest):
                prompt_path = out / string_field(scene, "promptPath")
                image_path = out / string_field(scene, "imagePath")
                prompt_stem = prompt_path.name.removesuffix(".prompt.md")
                self.assertEqual(prompt_stem, image_path.stem)
                self.assertTrue(prompt_path.exists())
                self.assertTrue(image_path.exists())
                self.assertEqual(image_path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                self.assertIn("Codex Imagegen Prompt", prompt_path.read_text(encoding="utf-8"))

            todo = (out / "codex_imagegen.todo.md").read_text(encoding="utf-8")
            self.assertIn("built-in `image_gen`", todo)

    def test_manifest_and_imagegen_requests_stay_in_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "package"
            _ = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "package",
                    "--sample",
                    "--scene-limit",
                    "2",
                    "--out",
                    str(out),
                    "--mock-images",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            manifest = read_json_object(out / "manifest.json")
            scenes = {string_field(scene, "id"): scene for scene in read_scene_objects(manifest)}
            requests = {string_field(row, "id"): row for row in read_jsonl_objects(out / "imagegen_requests.jsonl")}
            self.assertEqual(set(scenes), set(requests))
            for scene_id, scene in scenes.items():
                request = requests[scene_id]
                self.assertEqual(string_field(scene, "imagePath"), string_field(request, "targetImagePath"))
                self.assertEqual(string_field(scene, "promptPath"), string_field(request, "promptPath"))
                self.assertEqual(string_field(scene, "imagePrompt"), string_field(request, "prompt"))

    def test_existing_output_requires_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "package"
            out.mkdir()
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "package",
                    "--sample",
                    "--out",
                    str(out),
                ],
                capture_output=True,
                text=True,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Use --force", result.stderr)

    def test_force_refuses_current_working_directory(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "package",
                "--sample",
                "--out",
                str(ROOT),
                "--force",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Refusing to replace unsafe output directory", result.stderr)

    def test_force_replaces_prior_package_under_temp(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "package"
            out.mkdir()
            _ = (out / "manifest.json").write_text("{}", encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "package",
                    "--sample",
                    "--scene-limit",
                    "1",
                    "--out",
                    str(out),
                    "--mock-images",
                    "--force",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertIn('"ok": true', result.stdout)
            self.assertTrue((out / ".drama-image-package").exists())
            manifest = read_json_object(out / "manifest.json")
            self.assertEqual(manifest["sceneCount"], 1)


if __name__ == "__main__":
    _ = unittest.main()
