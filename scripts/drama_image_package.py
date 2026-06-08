#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import shutil
import struct
import sys
import tempfile
import zlib
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import cast


JsonMap = dict[str, object]
MockJob = tuple[Path, str, tuple[int, int]]
PACKAGE_MARKER = ".drama-image-package"


@dataclass(frozen=True)
class PackageOptions:
    input: Path | None
    sample: bool
    scene_limit: int | None
    out: Path
    mock_images: bool
    mock_size: tuple[int, int]
    workers: int
    force: bool


SAMPLE_SCENARIO: JsonMap = {
    "title": "비 오는 복도",
    "genre": "학원 로맨스",
    "logline": "서로를 피하던 두 학생이 비 오는 복도에서 처음으로 같은 편이 된다.",
    "characters": {
        "characterA": (
            "윤서, Korean high school girl, shoulder-length wavy black hair "
            "with wispy bangs, school uniform - white blouse with navy ribbon, "
            "navy pleated skirt, white knee socks, black mary jane shoes. "
            "Round bright eyes, slight flush on cheeks."
        ),
        "characterB": (
            "도현, Korean high school boy, slightly tousled brown-black hair, "
            "school uniform worn casually - blazer open, collar loosened. "
            "Athletic build, easy smile that does not always reach his eyes."
        ),
    },
    "scenes": [
        {
            "episode": 1,
            "sceneTitle": "복도에서의 첫 충돌",
            "location": "Korean high school hallway, rainy afternoon, fluorescent lights",
            "emotionKeywords": ["오해", "긴장", "첫 인식"],
            "climaxDialogue": '윤서: "비켜." / 도현: "싫어."',
            "cuts": [
                "CUT 1 (0-5s): Wide hallway shot as rain patterns ripple across the window glass.",
                "CUT 2 (5-10s): Handheld crossed close-ups as they block each other's path.",
                "CUT 3 (10-15s): ECU on their eyes, silence after the short argument.",
            ],
            "dialogueTimecodes": [
                '00:00 - 윤서: "비켜."',
                '00:04 - 도현: "싫어."',
                "00:07 - (침묵 - 둘 다 먼저 눈을 피하지 않는다)",
                '00:10 - 윤서: "왜 자꾸."',
                "00:15 - (여운 - 빗소리만 남는다)",
            ],
        },
        {
            "episode": 2,
            "sceneTitle": "창가 앞 오해",
            "location": "empty classroom by the window, late afternoon amber light",
            "emotionKeywords": ["방어", "호기심", "균열"],
            "climaxDialogue": '도현: "봤잖아." / 윤서: "...안 봤어."',
            "cuts": [
                "CUT 1 (0-5s): Slow push-in as she notices his hidden notebook.",
                "CUT 2 (5-10s): OTS dialogue with the notebook in soft foreground bokeh.",
                "CUT 3 (10-15s): Crane pull-back as both remain in the same frame.",
            ],
            "dialogueTimecodes": [
                '00:00 - 도현: "봤잖아."',
                '00:04 - 윤서: "...안 봤어."',
                "00:07 - (침묵 - 공책 모서리만 손끝에 걸린다)",
                '00:11 - 도현: "거짓말."',
                "00:15 - (여운 - 햇빛이 둘 사이를 가른다)",
            ],
        },
    ],
}


def slugify(value: str, fallback: str = "scene") -> str:
    lowered = value.strip().lower()
    lowered = re.sub(r"[^0-9a-zA-Z가-힣]+", "-", lowered)
    lowered = re.sub(r"-+", "-", lowered).strip("-")
    return lowered or fallback


def string_field(mapping: Mapping[str, object], key: str, default: str = "") -> str:
    value = mapping.get(key)
    return value if isinstance(value, str) else default


def int_field(mapping: Mapping[str, object], key: str) -> int:
    value = mapping.get(key)
    if not isinstance(value, int):
        raise SystemExit(f"Field {key} must be an integer.")
    return value


def string_list_field(mapping: Mapping[str, object], key: str) -> list[str]:
    value = mapping.get(key)
    if not isinstance(value, list):
        return []
    items = cast(list[object], value)
    return [item for item in items if isinstance(item, str)]


def map_field(mapping: Mapping[str, object], key: str) -> Mapping[str, object]:
    value = mapping.get(key)
    return cast(JsonMap, value) if isinstance(value, dict) else {}


def list_of_maps_field(mapping: Mapping[str, object], key: str) -> list[JsonMap]:
    value = mapping.get(key)
    if not isinstance(value, list):
        return []
    items = cast(list[object], value)
    result: list[JsonMap] = []
    for item in items:
        if isinstance(item, dict):
            result.append(cast(JsonMap, item))
    return result


def read_scenario(path: Path | None, use_sample: bool) -> JsonMap:
    if use_sample:
        return SAMPLE_SCENARIO
    if path is None:
        raise SystemExit("Either --input or --sample is required.")
    with path.open("r", encoding="utf-8") as handle:
        raw = cast(object, json.load(handle))
    if not isinstance(raw, dict):
        raise SystemExit("Scenario JSON must be an object.")
    return cast(JsonMap, raw)


def validate_scenario(scenario: Mapping[str, object]) -> list[JsonMap]:
    scenes = list_of_maps_field(scenario, "scenes")
    if not scenes:
        raise SystemExit("Scenario must include a non-empty scenes array.")
    for index, scene in enumerate(scenes, start=1):
        if "episode" not in scene or "sceneTitle" not in scene:
            raise SystemExit(f"Scene {index} must include episode and sceneTitle.")
    return scenes


def build_image_prompt(scenario: Mapping[str, object], scene: Mapping[str, object]) -> str:
    characters = map_field(scenario, "characters")
    character_a = string_field(characters, "characterA", "Korean drama lead character A")
    character_b = string_field(characters, "characterB", "Korean drama lead character B")
    emotions = ", ".join(string_list_field(scene, "emotionKeywords")) or "subtle tension"
    cuts = " ".join(string_list_field(scene, "cuts"))
    episode = int_field(scene, "episode")
    scene_title = string_field(scene, "sceneTitle", "Main Scene")
    return "\n".join(
        [
            "Use case: illustration-story",
            "Asset type: drama scene keyframe for video generation",
            f"Primary request: Create one cinematic Korean drama still for EP.{episode:02d} - {scene_title}.",
            f"Scene/backdrop: {string_field(scene, 'location', 'modern Korea drama location')}",
            f"Subject: {character_a} / {character_b}",
            f"Action/emotion: {cuts}",
            "Style/medium: photorealistic Korean drama still",
            "Composition/framing: cinematic 2.35:1 feel inside a 16:9 deliverable, clear subject separation, no text areas required",
            f"Lighting/mood: ARRI Alexa tone, Korean drama color grade, emotion keywords: {emotions}",
            'Text (verbatim): none',
            "Constraints: no watermark, no logo, no subtitles, no UI text, keep character descriptions consistent",
            "Avoid: extra characters, distorted hands, duplicated faces, unreadable text",
        ]
    )


def build_prompt_markdown(
    scenario: Mapping[str, object],
    scene: Mapping[str, object],
    image_prompt: str,
    image_path: Path,
) -> str:
    title = string_field(scenario, "title", "Untitled Drama")
    genre = string_field(scenario, "genre", "drama")
    episode = int_field(scene, "episode")
    scene_title = string_field(scene, "sceneTitle", "Main Scene")
    cuts = "\n".join(f"- {cut}" for cut in string_list_field(scene, "cuts"))
    dialogue = "\n".join(f"- {line}" for line in string_list_field(scene, "dialogueTimecodes"))
    emotions = ", ".join(string_list_field(scene, "emotionKeywords"))
    lines = [
        f"# EP.{episode:02d} - {scene_title}",
        "",
        f"Drama: {title}",
        f"Genre: {genre}",
        f"Target image: {image_path.name}",
        "",
        "## Core Scene",
        "",
        f"Location: {string_field(scene, 'location')}",
        f"Emotion keywords: {emotions}",
        f"Climax dialogue: {string_field(scene, 'climaxDialogue')}",
        "",
        "## 15s 3-Cut Video Prompt",
        "",
        cuts,
        "",
        "## Dialogue Timecodes",
        "",
        dialogue,
        "",
        "## Codex Imagegen Prompt",
        "",
        "```text",
        image_prompt,
        "```",
        "",
    ]
    return "\n".join(lines)


def write_json(path: Path, payload: object) -> None:
    _ = path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[JsonMap]) -> None:
    text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    _ = path.write_text(text, encoding="utf-8")


def png_chunk(kind: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def parse_size(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d+)x(\d+)", value)
    if not match:
        raise argparse.ArgumentTypeError("Size must look like WIDTHxHEIGHT.")
    width, height = int(match.group(1)), int(match.group(2))
    if width < 16 or height < 16:
        raise argparse.ArgumentTypeError("Size must be at least 16x16.")
    return width, height


def write_mock_png(path: Path, seed: str, size: tuple[int, int]) -> None:
    width, height = size
    seed_value = sum(seed.encode("utf-8"))
    base_r = 35 + seed_value % 90
    base_g = 60 + (seed_value // 3) % 90
    base_b = 85 + (seed_value // 7) % 90
    rows: list[bytes] = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            vignette = int(30 * (x / max(width - 1, 1)) + 20 * (y / max(height - 1, 1)))
            row.extend(
                (
                    min(255, base_r + vignette),
                    min(255, base_g + vignette // 2),
                    min(255, base_b + vignette // 3),
                )
            )
        _ = rows.append(bytes(row))
    raw = b"".join(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + png_chunk(b"IDAT", zlib.compress(raw, level=9))
        + png_chunk(b"IEND", b"")
    )
    _ = path.write_bytes(png)


def write_todo(path: Path, requests: list[JsonMap]) -> None:
    lines = [
        "# Codex Imagegen TODO",
        "",
        "Use the built-in `image_gen` tool for each request below.",
        "After each generation, copy or move the selected PNG into `targetImagePath`.",
        "Do not leave project-bound images only under `$CODEX_HOME/generated_images`.",
        "",
    ]
    for row in requests:
        lines.extend(
            [
                f"## {string_field(row, 'id')}",
                "",
                f"- Prompt file: `{string_field(row, 'promptPath')}`",
                f"- Target image: `{string_field(row, 'targetImagePath')}`",
                "",
                "```text",
                string_field(row, "prompt"),
                "```",
                "",
            ]
        )
    _ = path.write_text("\n".join(lines), encoding="utf-8")


def path_is_within(path: Path, parent: Path) -> bool:
    try:
        _ = path.relative_to(parent)
    except ValueError:
        return False
    return True


def safe_replace_output_dir(out_dir: Path) -> None:
    resolved = out_dir.resolve()
    cwd = Path.cwd().resolve()
    home = Path.home().resolve()
    forbidden = {Path(resolved.anchor), cwd, cwd.parent, home}
    if resolved in forbidden:
        raise SystemExit(f"Refusing to replace unsafe output directory: {out_dir}")

    allowed_roots = [
        cwd / "output" / "drama-sequence",
        cwd / "tmp",
        Path(tempfile.gettempdir()).resolve(),
    ]
    if not any(path_is_within(resolved, root.resolve()) for root in allowed_roots):
        raise SystemExit(
            "Refusing to replace output outside output/drama-sequence, tmp, or the system temp directory."
        )

    marker = out_dir / PACKAGE_MARKER
    manifest = out_dir / "manifest.json"
    if not marker.exists() and not manifest.exists():
        raise SystemExit(f"Refusing to replace directory without package marker or manifest: {out_dir}")

    shutil.rmtree(out_dir)


def write_mock_png_job(job: MockJob) -> None:
    path, seed, size = job
    write_mock_png(path, seed, size)


def package(args: PackageOptions) -> int:
    scenario = read_scenario(args.input, args.sample)
    scenes = validate_scenario(scenario)
    if args.scene_limit is not None:
        scenes = scenes[: args.scene_limit]
    if not scenes:
        raise SystemExit("No scenes selected.")

    out_dir: Path = args.out
    if out_dir.exists():
        if not args.force:
            raise SystemExit(f"Output directory already exists: {out_dir}. Use --force to replace it.")
        safe_replace_output_dir(out_dir)
    out_dir.mkdir(parents=True)

    manifest_scenes: list[JsonMap] = []
    imagegen_requests: list[JsonMap] = []
    mock_jobs: list[MockJob] = []

    for scene in scenes:
        episode = int_field(scene, "episode")
        scene_title = string_field(scene, "sceneTitle", "Main Scene")
        scene_slug = slugify(scene_title, "main-scene")
        folder = out_dir / f"ep{episode:02d}"
        stem = f"ep{episode:02d}-{scene_slug}"
        prompt_path = folder / f"{stem}.prompt.md"
        image_path = folder / f"{stem}.png"
        folder.mkdir(parents=True, exist_ok=True)

        image_prompt = build_image_prompt(scenario, scene)
        _ = prompt_path.write_text(
            build_prompt_markdown(scenario, scene, image_prompt, image_path),
            encoding="utf-8",
        )

        request: JsonMap = {
            "id": stem,
            "episode": episode,
            "sceneTitle": scene_title,
            "promptPath": str(prompt_path.relative_to(out_dir)),
            "targetImagePath": str(image_path.relative_to(out_dir)),
            "useCase": "illustration-story",
            "prompt": image_prompt,
        }
        imagegen_requests.append(request)
        manifest_scene: JsonMap = {
            "id": stem,
            "episode": episode,
            "sceneTitle": scene_title,
            "promptPath": str(prompt_path.relative_to(out_dir)),
            "imagePath": str(image_path.relative_to(out_dir)),
            "imagePrompt": image_prompt,
        }
        manifest_scenes.append(manifest_scene)
        if args.mock_images:
            mock_jobs.append((image_path, stem, args.mock_size))

    if mock_jobs:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = [executor.submit(write_mock_png_job, job) for job in mock_jobs]
            for future in futures:
                future.result()

    manifest = {
        "title": string_field(scenario, "title", "Untitled Drama"),
        "genre": string_field(scenario, "genre", "drama"),
        "logline": string_field(scenario, "logline"),
        "sceneCount": len(manifest_scenes),
        "scenes": manifest_scenes,
    }
    write_json(out_dir / "manifest.json", manifest)
    write_jsonl(out_dir / "imagegen_requests.jsonl", imagegen_requests)
    write_todo(out_dir / "codex_imagegen.todo.md", imagegen_requests)
    _ = (out_dir / PACKAGE_MARKER).write_text("drama-image-package\n", encoding="utf-8")

    print(json.dumps({"ok": True, "out": str(out_dir), "sceneCount": len(scenes)}, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a Codex imagegen-ready drama scene package.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    package_parser = subparsers.add_parser("package", help="Build a drama image package.")
    _ = package_parser.add_argument("--input", type=Path, help="Scenario JSON file.")
    _ = package_parser.add_argument("--sample", action="store_true", help="Use the built-in sample scenario.")
    _ = package_parser.add_argument("--scene-limit", type=int, help="Package only the first N scenes.")
    _ = package_parser.add_argument("--out", type=Path, required=True, help="Output directory.")
    _ = package_parser.add_argument("--mock-images", action="store_true", help="Write deterministic PNGs for verification.")
    _ = package_parser.add_argument("--mock-size", type=parse_size, default=(512, 288), help="Mock PNG size. Default: 512x288.")
    _ = package_parser.add_argument("--workers", type=int, default=4, help="Parallel file/image workers.")
    _ = package_parser.add_argument("--force", action="store_true", help="Replace the output directory if it exists.")
    return parser


def namespace_bool(namespace: argparse.Namespace, name: str) -> bool:
    value = cast(object, getattr(namespace, name))
    if not isinstance(value, bool):
        raise SystemExit(f"Argument {name} must be a boolean.")
    return value


def namespace_int_optional(namespace: argparse.Namespace, name: str) -> int | None:
    value = cast(object, getattr(namespace, name))
    if value is None or isinstance(value, int):
        return value
    raise SystemExit(f"Argument {name} must be an integer.")


def namespace_path_optional(namespace: argparse.Namespace, name: str) -> Path | None:
    value = cast(object, getattr(namespace, name))
    if value is None or isinstance(value, Path):
        return value
    raise SystemExit(f"Argument {name} must be a path.")


def namespace_path(namespace: argparse.Namespace, name: str) -> Path:
    value = cast(object, getattr(namespace, name))
    if isinstance(value, Path):
        return value
    raise SystemExit(f"Argument {name} must be a path.")


def namespace_size(namespace: argparse.Namespace, name: str) -> tuple[int, int]:
    value = cast(object, getattr(namespace, name))
    if isinstance(value, tuple):
        items = cast(tuple[object, ...], value)
        if len(items) == 2 and isinstance(items[0], int) and isinstance(items[1], int):
            return (items[0], items[1])
    raise SystemExit(f"Argument {name} must be a size tuple.")


def namespace_options(namespace: argparse.Namespace) -> PackageOptions:
    workers = cast(object, getattr(namespace, "workers"))
    if not isinstance(workers, int):
        raise SystemExit("Argument workers must be an integer.")
    return PackageOptions(
        input=namespace_path_optional(namespace, "input"),
        sample=namespace_bool(namespace, "sample"),
        scene_limit=namespace_int_optional(namespace, "scene_limit"),
        out=namespace_path(namespace, "out"),
        mock_images=namespace_bool(namespace, "mock_images"),
        mock_size=namespace_size(namespace, "mock_size"),
        workers=workers,
        force=namespace_bool(namespace, "force"),
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    namespace = parser.parse_args(argv)
    command = cast(object, getattr(namespace, "command"))
    if command != "package":
        parser.error("A command is required.")
    args = namespace_options(namespace)
    if args.workers < 1:
        parser.error("--workers must be at least 1.")
    if args.scene_limit is not None and args.scene_limit < 1:
        parser.error("--scene-limit must be at least 1.")
    return package(args)


if __name__ == "__main__":
    sys.exit(main())
