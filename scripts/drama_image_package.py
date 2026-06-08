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
PANEL_TIMES = [
    "00:00-00:02.5",
    "00:02.5-00:05.0",
    "00:05.0-00:07.5",
    "00:07.5-00:10.0",
    "00:10.0-00:12.5",
    "00:12.5-00:15.0",
]


@dataclass(frozen=True)
class PackageOptions:
    input: Path | None
    sample: bool
    scene_limit: int | None
    episodes: list[int]
    out: Path
    mock_images: bool
    mock_size: tuple[int, int]
    workers: int
    force: bool


SAMPLE_SCENARIO: JsonMap = {
    "title": "비 오는 복도",
    "genre": "학원 로맨스",
    "logline": "서로를 피하던 두 학생이 비 오는 복도에서 처음으로 같은 편이 된다.",
    "characters": [
        {
            "id": "yunseo",
            "name": "윤서",
            "role": "주인공",
            "description": (
                "Korean high school girl, shoulder-length wavy black hair with wispy bangs, "
                "school uniform - white blouse with navy ribbon, navy pleated skirt, white knee socks, "
                "black mary jane shoes. Round bright eyes, slight flush on cheeks, guarded but expressive."
            ),
            "signatureDetail": "navy ribbon tied slightly off-center",
        },
        {
            "id": "dohyun",
            "name": "도현",
            "role": "주인공",
            "description": (
                "Korean high school boy, slightly tousled brown-black hair, school uniform worn casually - "
                "blazer open, collar loosened. Athletic build, easy smile that does not always reach his eyes."
            ),
            "signatureDetail": "loosened collar and dark school blazer",
        },
    ],
    "scenes": [
        {
            "episode": 1,
            "episodeTitle": "복도에서의 첫 충돌",
            "sceneTitle": "비 오는 복도에서 멈춰 선 두 사람",
            "location": "Korean high school hallway, rainy afternoon, fluorescent lights and wet window reflections",
            "characters": ["yunseo", "dohyun"],
            "emotionKeywords": ["오해", "긴장", "첫 인식"],
            "storyboardPanels": [
                {
                    "time": "00:00-00:02.5",
                    "action": "윤서가 비에 젖은 창가 복도를 빠르게 걷다가 도현과 마주친다.",
                    "camera": "wide hallway establishing shot",
                    "expression": "윤서는 당황, 도현은 무심한 표정",
                    "dialogue": '윤서: "비켜."',
                },
                {
                    "time": "00:02.5-00:05.0",
                    "action": "도현이 한 발도 물러서지 않고 윤서의 시선을 붙잡는다.",
                    "camera": "medium two-shot, slight handheld tension",
                    "expression": "도현은 차분하지만 도발적, 윤서는 눈을 가늘게 뜬다",
                    "dialogue": '도현: "싫어."',
                },
                {
                    "time": "00:05.0-00:07.5",
                    "action": "빗방울이 유리창을 타고 흐르고 둘 사이의 거리가 좁아진다.",
                    "camera": "over-the-shoulder shot from Yunseo to Dohyun",
                    "expression": "둘 다 먼저 피하지 않는다",
                    "dialogue": "(침묵)",
                },
                {
                    "time": "00:07.5-00:10.0",
                    "action": "윤서가 가방 끈을 움켜쥐며 옆으로 지나가려 한다.",
                    "camera": "close-up on Yunseo's hand gripping the strap",
                    "expression": "분노를 참는 입술",
                    "dialogue": '윤서: "왜 자꾸."',
                },
                {
                    "time": "00:10.0-00:12.5",
                    "action": "도현이 한순간 진짜 표정을 보였다가 다시 숨긴다.",
                    "camera": "ECU on Dohyun's eyes",
                    "expression": "미묘한 흔들림",
                    "dialogue": '도현: "몰라서 물어?"',
                },
                {
                    "time": "00:12.5-00:15.0",
                    "action": "둘이 반대 방향으로 지나가지만 동시에 뒤돌아본다.",
                    "camera": "wide reflective window shot",
                    "expression": "오해와 호기심이 동시에 남는다",
                    "dialogue": "(빗소리만 남음)",
                },
            ],
        },
        {
            "episode": 2,
            "episodeTitle": "창가 앞 오해",
            "sceneTitle": "공책을 사이에 둔 침묵",
            "location": "empty classroom by the window, late afternoon amber light",
            "characters": ["yunseo", "dohyun"],
            "emotionKeywords": ["방어", "호기심", "균열"],
            "storyboardPanels": [
                {
                    "time": "00:00-00:02.5",
                    "action": "윤서가 빈 교실에서 도현의 공책을 발견한다.",
                    "camera": "slow push-in on the notebook",
                    "expression": "윤서의 호기심 어린 눈",
                    "dialogue": "(침묵)",
                },
                {
                    "time": "00:02.5-00:05.0",
                    "action": "도현이 문 앞에 서서 윤서를 본다.",
                    "camera": "doorway medium shot",
                    "expression": "도현의 방어적인 표정",
                    "dialogue": '도현: "봤잖아."',
                },
                {
                    "time": "00:05.0-00:07.5",
                    "action": "윤서가 공책에서 손을 뗀다.",
                    "camera": "close-up on fingers leaving the notebook",
                    "expression": "윤서는 들킨 듯하지만 부정한다",
                    "dialogue": '윤서: "...안 봤어."',
                },
                {
                    "time": "00:07.5-00:10.0",
                    "action": "둘 사이에 노을빛이 길게 갈라진다.",
                    "camera": "wide two-shot with window light",
                    "expression": "둘 다 말을 고른다",
                    "dialogue": "(침묵)",
                },
                {
                    "time": "00:10.0-00:12.5",
                    "action": "도현이 공책을 집어 들지만 화내지 않는다.",
                    "camera": "OTS from Yunseo, notebook foreground",
                    "expression": "도현의 표정이 조금 풀린다",
                    "dialogue": '도현: "거짓말."',
                },
                {
                    "time": "00:12.5-00:15.0",
                    "action": "윤서가 처음으로 도현의 상처를 눈치챈다.",
                    "camera": "close-up on Yunseo's face",
                    "expression": "미안함과 궁금함",
                    "dialogue": '윤서: "...미안."',
                },
            ],
        },
    ],
}


def slugify(value: str, fallback: str = "item") -> str:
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


def normalize_characters(scenario: Mapping[str, object]) -> list[JsonMap]:
    raw = scenario.get("characters")
    characters: list[JsonMap] = []
    if isinstance(raw, list):
        for index, item in enumerate(cast(list[object], raw), start=1):
            if isinstance(item, dict):
                char = cast(JsonMap, item)
                name = string_field(char, "name", f"character-{index}")
                char_id = string_field(char, "id", slugify(name, f"character-{index}"))
                description = string_field(char, "description", string_field(char, "visualDescription"))
                characters.append(
                    {
                        "id": slugify(char_id, f"character-{index}"),
                        "name": name,
                        "role": string_field(char, "role", "character"),
                        "description": description,
                        "signatureDetail": string_field(char, "signatureDetail"),
                    }
                )
    elif isinstance(raw, dict):
        raw_map = cast(dict[str, object], raw)
        for key, value in raw_map.items():
            if isinstance(value, str):
                characters.append(
                    {
                        "id": slugify(key, "character"),
                        "name": key,
                        "role": "character",
                        "description": value,
                        "signatureDetail": "",
                    }
                )
            elif isinstance(value, dict):
                char = cast(JsonMap, value)
                name = string_field(char, "name", key)
                characters.append(
                    {
                        "id": slugify(string_field(char, "id", key), "character"),
                        "name": name,
                        "role": string_field(char, "role", "character"),
                        "description": string_field(char, "description", string_field(char, "visualDescription")),
                        "signatureDetail": string_field(char, "signatureDetail"),
                    }
                )
    if not characters:
        raise SystemExit("Scenario must include at least one character.")
    return characters


def validate_scenes(scenario: Mapping[str, object]) -> list[JsonMap]:
    scenes = list_of_maps_field(scenario, "scenes")
    if not scenes:
        raise SystemExit("Scenario must include a non-empty scenes array.")
    for index, scene in enumerate(scenes, start=1):
        if "episode" not in scene:
            raise SystemExit(f"Scene {index} must include episode.")
    return scenes


def select_scenes(scenes: list[JsonMap], episodes: list[int], scene_limit: int | None) -> list[JsonMap]:
    selected = scenes
    if episodes:
        episode_set = set(episodes)
        selected = [scene for scene in selected if int_field(scene, "episode") in episode_set]
    if scene_limit is not None:
        selected = selected[:scene_limit]
    if not selected:
        raise SystemExit("No scenes selected.")
    return selected


def character_by_id(characters: list[JsonMap]) -> dict[str, JsonMap]:
    return {string_field(character, "id"): character for character in characters}


def scene_character_ids(scene: Mapping[str, object], characters: list[JsonMap]) -> list[str]:
    ids = string_list_field(scene, "characters")
    if ids:
        return ids
    return [string_field(character, "id") for character in characters]


def build_character_sheet_prompt(character: Mapping[str, object]) -> str:
    name = string_field(character, "name", "Character")
    description = string_field(character, "description", "Korean drama character")
    role = string_field(character, "role", "character")
    signature = string_field(character, "signatureDetail")
    return "\n".join(
        [
            "Use case: illustration-story",
            "Asset type: character sheet for drama storyboard consistency",
            f"Primary request: Create a clean character sheet for {name}.",
            f"Subject: {name}, role: {role}. {description}",
            f"Signature detail: {signature}",
            "Layout: one 16:9 character reference sheet with full-body front view, side view, three-quarter view, three facial expressions, and three hand/body pose references.",
            "Style/medium: photorealistic Korean drama pre-production character sheet, clean studio lighting.",
            "Composition/framing: clear separated views on a neutral background, consistent face, consistent hair, consistent outfit.",
            'Text (verbatim): none',
            "Constraints: no watermark, no logo, no UI text, no extra characters.",
            "Avoid: inconsistent face, different outfits, distorted hands, duplicated bodies, unreadable labels.",
        ]
    )


def panel_line(panel: Mapping[str, object], index: int) -> str:
    time = string_field(panel, "time", PANEL_TIMES[index])
    action = string_field(panel, "action", "story beat")
    camera = string_field(panel, "camera", "cinematic storyboard frame")
    expression = string_field(panel, "expression", "clear emotional expression")
    dialogue = string_field(panel, "dialogue", "(침묵)")
    return f"{index + 1}. [{time}] Action: {action} / Camera: {camera} / Expression: {expression} / Dialogue caption: {dialogue}"


def fallback_panels(scene: Mapping[str, object]) -> list[JsonMap]:
    cuts = string_list_field(scene, "cuts")
    dialogues = string_list_field(scene, "dialogueTimecodes")
    title = string_field(scene, "sceneTitle", string_field(scene, "episodeTitle", "storyboard scene"))
    actions = cuts if cuts else [title]
    captions = dialogues if dialogues else ["(침묵)"]
    panels: list[JsonMap] = []
    for index, time in enumerate(PANEL_TIMES):
        panels.append(
            {
                "time": time,
                "action": actions[index % len(actions)],
                "camera": "cinematic Korean drama storyboard frame",
                "expression": "emotionally clear character acting",
                "dialogue": captions[index % len(captions)],
            }
        )
    return panels


def storyboard_panels(scene: Mapping[str, object]) -> list[JsonMap]:
    panels = list_of_maps_field(scene, "storyboardPanels")
    if len(panels) >= 6:
        return panels[:6]
    if panels:
        combined = panels + fallback_panels(scene)
        return combined[:6]
    return fallback_panels(scene)


def build_storyboard_prompt(
    scenario: Mapping[str, object],
    scene: Mapping[str, object],
    characters: list[JsonMap],
    sheet_refs: list[str],
    panels: list[JsonMap],
) -> str:
    episode = int_field(scene, "episode")
    episode_title = string_field(scene, "episodeTitle", f"EP.{episode:02d}")
    scene_title = string_field(scene, "sceneTitle", episode_title)
    character_names = ", ".join(string_field(character, "name") for character in characters)
    character_descriptions = " / ".join(
        f"{string_field(character, 'name')}: {string_field(character, 'description')}" for character in characters
    )
    panel_lines = [panel_line(panel, index) for index, panel in enumerate(panels)]
    return "\n".join(
        [
            "Use case: illustration-story",
            "Asset type: 16:9 six-panel drama storyboard image",
            f"Primary request: Create one 16:9 storyboard image containing exactly six detailed panels for a 15-second scene from EP.{episode:02d} - {episode_title}.",
            f"Drama: {string_field(scenario, 'title', 'Untitled Drama')}",
            f"Scene title: {scene_title}",
            f"Reference character sheets: {', '.join(sheet_refs)}",
            f"Characters appearing: {character_names}",
            f"Character identity lock: {character_descriptions}",
            f"Scene/backdrop: {string_field(scene, 'location', 'modern Korea drama location')}",
            "Storyboard layout: 3 columns x 2 rows, six clearly separated panels, left-to-right top row then left-to-right bottom row.",
            "Panel details:",
            *panel_lines,
            "Style/medium: cinematic Korean drama storyboard, photorealistic keyframes, production-ready.",
            "Composition/framing: one 16:9 image, six panels visible, consistent character faces and outfits across all panels.",
            "Text (verbatim): include short Korean dialogue captions inside each relevant panel.",
            "Constraints: use the character sheets as identity references; keep faces, hair, outfit, and body proportions consistent; no watermark; no logo.",
            "Avoid: changed faces, changed outfits, extra characters, missing panels, merged panels, unreadable dialogue, distorted hands.",
        ]
    )


def build_character_markdown(character: Mapping[str, object], image_prompt: str, image_path: Path) -> str:
    lines = [
        f"# Character Sheet - {string_field(character, 'name', 'Character')}",
        "",
        f"Role: {string_field(character, 'role', 'character')}",
        f"Target image: {image_path.name}",
        "",
        "## Character Description",
        "",
        string_field(character, "description", "Korean drama character"),
        "",
        "## Codex Imagegen Prompt",
        "",
        "```text",
        image_prompt,
        "```",
        "",
    ]
    return "\n".join(lines)


def build_storyboard_markdown(
    scene: Mapping[str, object],
    image_prompt: str,
    image_path: Path,
    sheet_refs: list[str],
    panels: list[JsonMap],
) -> str:
    episode = int_field(scene, "episode")
    scene_title = string_field(scene, "sceneTitle", string_field(scene, "episodeTitle", "Storyboard"))
    lines = [
        f"# EP.{episode:02d} Storyboard - {scene_title}",
        "",
        f"Target image: {image_path.name}",
        "",
        "## Character Sheet References",
        "",
        *[f"- {ref}" for ref in sheet_refs],
        "",
        "## Six Panels",
        "",
        *[f"- {panel_line(panel, index)}" for index, panel in enumerate(panels)],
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
        "Run requests in order: character sheets first, storyboards second.",
        "For storyboard requests, inspect the listed character sheet images with `view_image` before calling built-in `image_gen`.",
        "After each generation, copy or move the selected PNG into `targetImagePath`.",
        "Do not leave project-bound images only under `$CODEX_HOME/generated_images`.",
        "",
    ]
    for row in requests:
        lines.extend(
            [
                f"## {string_field(row, 'id')} ({string_field(row, 'type')})",
                "",
                f"- Prompt file: `{string_field(row, 'promptPath')}`",
                f"- Target image: `{string_field(row, 'targetImagePath')}`",
            ]
        )
        refs = string_list_field(row, "characterSheetRefs")
        if refs:
            lines.extend(["- Character sheet refs:"] + [f"  - `{ref}`" for ref in refs])
        lines.extend(
            [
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
    characters = normalize_characters(scenario)
    character_lookup = character_by_id(characters)
    scenes = select_scenes(validate_scenes(scenario), args.episodes, args.scene_limit)

    out_dir: Path = args.out
    if out_dir.exists():
        if not args.force:
            raise SystemExit(f"Output directory already exists: {out_dir}. Use --force to replace it.")
        safe_replace_output_dir(out_dir)
    out_dir.mkdir(parents=True)

    character_records: list[JsonMap] = []
    storyboard_records: list[JsonMap] = []
    imagegen_requests: list[JsonMap] = []
    mock_jobs: list[MockJob] = []
    sheet_path_by_id: dict[str, str] = {}

    sheet_dir = out_dir / "character_sheets"
    storyboard_dir = out_dir / "storyboards"
    sheet_dir.mkdir(parents=True, exist_ok=True)
    storyboard_dir.mkdir(parents=True, exist_ok=True)

    for character in characters:
        char_id = string_field(character, "id")
        stem = f"{char_id}-character-sheet"
        prompt_path = sheet_dir / f"{stem}.prompt.md"
        image_path = sheet_dir / f"{stem}.png"
        image_prompt = build_character_sheet_prompt(character)
        _ = prompt_path.write_text(build_character_markdown(character, image_prompt, image_path), encoding="utf-8")
        rel_prompt = str(prompt_path.relative_to(out_dir))
        rel_image = str(image_path.relative_to(out_dir))
        sheet_path_by_id[char_id] = rel_image
        character_record: JsonMap = {
            "id": char_id,
            "name": string_field(character, "name"),
            "role": string_field(character, "role"),
            "promptPath": rel_prompt,
            "imagePath": rel_image,
            "imagePrompt": image_prompt,
        }
        character_records.append(character_record)
        imagegen_requests.append(
            {
                "id": stem,
                "type": "character_sheet",
                "characterId": char_id,
                "promptPath": rel_prompt,
                "targetImagePath": rel_image,
                "useCase": "illustration-story",
                "prompt": image_prompt,
            }
        )
        if args.mock_images:
            mock_jobs.append((image_path, stem, args.mock_size))

    for scene in scenes:
        episode = int_field(scene, "episode")
        scene_title = string_field(scene, "sceneTitle", string_field(scene, "episodeTitle", "Storyboard"))
        stem = f"ep{episode:02d}-storyboard"
        if len([item for item in scenes if int_field(item, "episode") == episode]) > 1:
            stem = f"{stem}-{slugify(scene_title, 'scene')}"
        prompt_path = storyboard_dir / f"{stem}.prompt.md"
        image_path = storyboard_dir / f"{stem}.png"
        char_ids = scene_character_ids(scene, characters)
        storyboard_characters = [character_lookup[char_id] for char_id in char_ids if char_id in character_lookup]
        if not storyboard_characters:
            storyboard_characters = characters
            char_ids = [string_field(character, "id") for character in characters]
        sheet_refs = [sheet_path_by_id[char_id] for char_id in char_ids if char_id in sheet_path_by_id]
        panels = storyboard_panels(scene)
        image_prompt = build_storyboard_prompt(scenario, scene, storyboard_characters, sheet_refs, panels)
        _ = prompt_path.write_text(
            build_storyboard_markdown(scene, image_prompt, image_path, sheet_refs, panels),
            encoding="utf-8",
        )
        rel_prompt = str(prompt_path.relative_to(out_dir))
        rel_image = str(image_path.relative_to(out_dir))
        storyboard_record: JsonMap = {
            "id": stem,
            "episode": episode,
            "sceneTitle": scene_title,
            "promptPath": rel_prompt,
            "imagePath": rel_image,
            "imagePrompt": image_prompt,
            "characterSheetRefs": sheet_refs,
            "panels": panels,
        }
        storyboard_records.append(storyboard_record)
        imagegen_requests.append(
            {
                "id": stem,
                "type": "storyboard",
                "episode": episode,
                "sceneTitle": scene_title,
                "promptPath": rel_prompt,
                "targetImagePath": rel_image,
                "characterSheetRefs": sheet_refs,
                "useCase": "illustration-story",
                "prompt": image_prompt,
            }
        )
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
        "characterCount": len(character_records),
        "storyboardCount": len(storyboard_records),
        "characters": character_records,
        "storyboards": storyboard_records,
    }
    write_json(out_dir / "manifest.json", manifest)
    write_jsonl(out_dir / "imagegen_requests.jsonl", imagegen_requests)
    write_todo(out_dir / "codex_imagegen.todo.md", imagegen_requests)
    _ = (out_dir / PACKAGE_MARKER).write_text("drama-image-package\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "ok": True,
                "out": str(out_dir),
                "characterCount": len(character_records),
                "storyboardCount": len(storyboard_records),
            },
            ensure_ascii=False,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a Codex imagegen-ready drama storyboard package.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    package_parser = subparsers.add_parser("package", help="Build a drama storyboard package.")
    _ = package_parser.add_argument("--input", type=Path, help="Scenario JSON file.")
    _ = package_parser.add_argument("--sample", action="store_true", help="Use the built-in sample scenario.")
    _ = package_parser.add_argument("--scene-limit", type=int, help="Package only the first N selected storyboard entries.")
    _ = package_parser.add_argument("--episode", type=int, action="append", default=[], help="Episode number to package. Can be repeated.")
    _ = package_parser.add_argument("--out", type=Path, required=True, help="Output directory.")
    _ = package_parser.add_argument("--mock-images", action="store_true", help="Write deterministic PNGs for verification.")
    _ = package_parser.add_argument("--mock-size", type=parse_size, default=(1280, 720), help="Mock PNG size. Default: 1280x720.")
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


def namespace_int_list(namespace: argparse.Namespace, name: str) -> list[int]:
    value = cast(object, getattr(namespace, name))
    if not isinstance(value, list):
        raise SystemExit(f"Argument {name} must be a list.")
    items = cast(list[object], value)
    result: list[int] = []
    for item in items:
        if not isinstance(item, int):
            raise SystemExit(f"Argument {name} must contain integers.")
        result.append(item)
    return result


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
        episodes=namespace_int_list(namespace, "episode"),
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
    for episode in args.episodes:
        if episode < 1:
            parser.error("--episode must be at least 1.")
    return package(args)


if __name__ == "__main__":
    sys.exit(main())
