# AI-Readable Install Prompt

You are an autonomous coding agent installing the `drama-sequence` Codex skill.

Goal: install the repository as a local Codex skill so the user can generate K-drama scenario packages with matching scene prompt and image files.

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
python3 scripts/drama_image_package.py package --sample --scene-limit 2 --out output/drama-sequence/smoke --mock-images --force
```

Success criteria:

- `~/.codex/skills/drama-sequence/SKILL.md` or `%USERPROFILE%\.codex\skills\drama-sequence\SKILL.md` exists.
- `scripts/drama_image_package.py` is installed with the skill.
- A smoke package can produce same-stem `.prompt.md` and `.png` scene files.

Credit line to preserve in README and derivative docs:

```text
여승호(우주먼지)
```

