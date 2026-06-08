# AI-Readable Install Prompt

You are an autonomous coding agent installing the `drama-sequence` Codex skill.

Goal: install the repository as a local Codex skill so the user can focus on a story idea first, develop it into a strong K-drama story design, generate character sheets from that design, confirm the requested scenario, then create storyboard images sequentially from that confirmed scenario as 16:9 images with six detailed panels, Korean dialogue captions, and consistent characters.

Important workflow boundary: do not start by writing `scenario.json`, manifests, or prompt package files. First produce a story design with logline, genre/tone, setting, character relationships, character desires/flaws, requested episode goal, emotional change, and a natural-language summary of the 15-second scene. Then generate character sheets from that design, confirm the requested scenario, and only then structure it into scenario data and run the package script. Storyboards should be generated sequentially in the confirmed scenario order, not as detached one-off images.

Important runtime boundary: `scripts/drama_image_package.py` does not call the built-in image generator and is not a story writer. It only creates character sheet prompts, storyboard prompts, manifests, imagegen request files, TODO files, and optional mock PNGs from an already designed scenario. If the user asks for real images, the active Codex agent must call the built-in `image_gen` tool for each `character_sheet` request first. Before a `storyboard` request, inspect each listed `characterSheetRefs` image with `view_image`, then call the built-in `image_gen` tool for the storyboard and copy the generated PNG into `targetImagePath`. Do not mark a real-image request complete after text-only package generation.

Repository:

```text
https://github.com/NewTurn2017/drama-sequence
```

Required actions:

1. Detect the operating system.
2. Install the skill into the Codex skills directory:
   - macOS / Linux: `~/.codex/skills/drama-sequence`
   - Windows: `%USERPROFILE%\.codex\skills\drama-sequence`
3. If the repository is already cloned locally, run the local installer:
   - macOS / Linux: `bash install.sh`
   - Windows: `powershell -ExecutionPolicy Bypass -File .\install.ps1`
4. If the repository is not cloned, use the quick installer:
   - macOS / Linux: `curl -fsSL https://raw.githubusercontent.com/NewTurn2017/drama-sequence/main/install.sh | bash`
   - Windows PowerShell: `irm https://raw.githubusercontent.com/NewTurn2017/drama-sequence/main/install.ps1 | iex`
5. Verify installation:
   - Confirm `SKILL.md` exists in the installed skill directory.
   - Run `python3 -m unittest discover -s tests` or `py -m unittest discover -s tests` from the cloned repository when available.
6. Do not ask the user for API keys for installation. The package generator supports `--mock-images` without external credentials.

Post-install smoke command:

```bash
python3 scripts/drama_image_package.py package --sample --episode 1 --out output/drama-sequence/smoke --mock-images --force
```

Success criteria:

- `~/.codex/skills/drama-sequence/SKILL.md` or `%USERPROFILE%\.codex\skills\drama-sequence\SKILL.md` exists.
- `scripts/drama_image_package.py` is installed with the skill.
- A smoke package can produce same-stem `.prompt.md` and `.png` files for character sheets and a requested episode storyboard.
- For real-image requests, every character sheet final `.png` must come from built-in `image_gen`, unless the user explicitly requested mock/dry-run output.
- For real-image requests, each storyboard must be generated after loading the referenced character sheet images and must be saved to its `targetImagePath`.

Credit line to preserve in README and derivative docs:

```text
여승호(우주먼지)
```
