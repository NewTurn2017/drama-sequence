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


def object_list_field(mapping: dict[str, object], key: str) -> list[dict[str, object]]:
    value = mapping.get(key)
    if not isinstance(value, list):
        raise AssertionError(f"manifest {key} must be a list")
    result: list[dict[str, object]] = []
    for item in cast(list[object], value):
        if not isinstance(item, dict):
            raise AssertionError(f"manifest {key} item must be an object")
        result.append(cast(dict[str, object], item))
    return result


def string_list_field(mapping: dict[str, object], key: str) -> list[str]:
    value = mapping.get(key)
    if not isinstance(value, list):
        raise AssertionError(f"{key} must be a list")
    result: list[str] = []
    for item in cast(list[object], value):
        if not isinstance(item, str):
            raise AssertionError(f"{key} must contain strings")
        result.append(item)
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
    def test_skill_documents_character_sheet_first_contract(self) -> None:
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
        ai_prompt_text = (ROOT / "AI_INSTALL_PROMPT.md").read_text(encoding="utf-8")

        for text in (skill_text, readme_text, ai_prompt_text):
            self.assertNotIn("Claude", text)
            self.assertNotIn("claude", text)
            self.assertIn("image_gen", text)
        self.assertIn("그 설계를 바탕으로 출연 캐릭터 수에 맞는 캐릭터 시트를 생성한다", skill_text)
        self.assertIn("16:9", skill_text)
        self.assertIn("6개의 상세한 스토리보드", skill_text)
        self.assertIn("characterSheetRefs", skill_text)
        self.assertIn("스토리 설계 게이트", skill_text)
        self.assertIn("사용자의 아이디어에 집중", skill_text)
        self.assertIn("시나리오 확정안", skill_text)
        self.assertIn("해당 시나리오 순서대로", skill_text)
        self.assertIn("스토리 설계안 없이 `scenario.json`부터 작성", skill_text)
        self.assertIn("원하는 시나리오 확정 없이 스토리보드 생성", skill_text)
        self.assertIn("이 스크립트는 스토리 작가가 아니다", skill_text)
        self.assertIn("먼저 로그라인", readme_text)
        self.assertIn("원하는 시나리오 확정안", readme_text)
        self.assertIn("do not start by writing `scenario.json`", ai_prompt_text)
        self.assertIn("Storyboards should be generated sequentially", ai_prompt_text)
        self.assertIn("텍스트 파일만 만들고 멈추면 완료가 아니다", skill_text)

    def test_sample_package_writes_character_sheets_and_storyboard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "package"
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "package",
                    "--sample",
                    "--episode",
                    "1",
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
            self.assertEqual(manifest["characterCount"], 2)
            self.assertEqual(manifest["storyboardCount"], 1)
            requests = read_jsonl_objects(out / "imagegen_requests.jsonl")
            self.assertEqual([string_field(row, "type") for row in requests], ["character_sheet", "character_sheet", "storyboard"])

            for item in object_list_field(manifest, "characters") + object_list_field(manifest, "storyboards"):
                prompt_path = out / string_field(item, "promptPath")
                image_path = out / string_field(item, "imagePath")
                prompt_stem = prompt_path.name.removesuffix(".prompt.md")
                self.assertEqual(prompt_stem, image_path.stem)
                self.assertTrue(prompt_path.exists())
                self.assertTrue(image_path.exists())
                self.assertEqual(image_path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                self.assertIn("Codex Imagegen Prompt", prompt_path.read_text(encoding="utf-8"))

            storyboard = object_list_field(manifest, "storyboards")[0]
            refs = string_list_field(storyboard, "characterSheetRefs")
            self.assertEqual(len(refs), 2)
            for ref in refs:
                self.assertTrue((out / ref).exists())

            todo = (out / "codex_imagegen.todo.md").read_text(encoding="utf-8")
            self.assertIn("character sheets first", todo)
            self.assertIn("view_image", todo)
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
                    "--episode",
                    "1",
                    "--out",
                    str(out),
                    "--mock-images",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            manifest = read_json_object(out / "manifest.json")
            records = object_list_field(manifest, "characters") + object_list_field(manifest, "storyboards")
            manifest_by_target = {string_field(item, "imagePath"): item for item in records}
            requests = {string_field(row, "targetImagePath"): row for row in read_jsonl_objects(out / "imagegen_requests.jsonl")}
            self.assertEqual(set(manifest_by_target), set(requests))
            for target_path, item in manifest_by_target.items():
                request = requests[target_path]
                self.assertEqual(string_field(item, "promptPath"), string_field(request, "promptPath"))
                self.assertEqual(string_field(item, "imagePrompt"), string_field(request, "prompt"))
                if string_field(request, "type") == "storyboard":
                    self.assertEqual(string_list_field(item, "characterSheetRefs"), string_list_field(request, "characterSheetRefs"))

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
                    "--episode",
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
            self.assertEqual(manifest["characterCount"], 2)
            self.assertEqual(manifest["storyboardCount"], 1)


if __name__ == "__main__":
    _ = unittest.main()
