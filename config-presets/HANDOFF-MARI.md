# Handoff: make MARI (qwen3-coder:30b on Ollama) use real tools

**Repo:** willolark/hermes-agent-link · **Branch:** `claude/mari-theme-color-alignment-prbk7h` · **Draft PR:** #1
**Run this from a session on `roses`** (next to the user's Ollama). Pronouns: Maia she/her, Aly they/them; ask if unsure.

## Problem
MARI replied to "align theme color with Dapple's hue picker" with a fake transcript: tool calls written as
```python blocks (`mari_read_file`, `mari_edit_file`), files that don't exist (`web/src/design/base.css`,
`liquidGlass.js`), and "changes were made". Nothing ran. It also used two call formats (Python-style and XML).
Real tools are `read_file`, `write_file`, `patch`, `search`, `terminal`. The real Dapple file is
`Hermes-Link/ui/js/dapple-dust.js`. The MARI theme task itself is still NOT done.

## Done (pushed, tested on a mock agent only; never against live Ollama)
- `agent/fake_toolcall_guard.py` + `tests/agent/test_fake_toolcall_guard.py` (8 pass): detects text-only tool calls.
- `config-presets/wire_fake_toolcall_guard.patch`: hooks the guard into `agent/turn_final_response.py`.
  **Not applied** (user rule: don't overwrite working files without approval). Applies cleanly to main.
- `config-presets/mari-local.example.yaml`: pins `ollama_num_ctx`, limits toolsets to `[file, terminal]`. Untested.

## Next steps
1. `ollama --version`; `ollama show qwen3-coder:30b --modelfile | grep -i num_ctx`. Old Ollama can't parse qwen3-coder's
   XML tool format (my top suspect, unverified). Update + re-pull if old.
2. Get approval, then `git apply config-presets/wire_fake_toolcall_guard.patch`. Back up MARI's config, merge the preset by hand.
3. Ask MARI: "read_file Hermes-Link/ui/js/dapple-dust.js". Success = a real tool result. Failure shows
   "↻ Model wrote a tool call as text (nothing ran)", which means the model still isn't getting tools.
4. If still failing: try a smaller toolset, or another model. Report each cycle honestly.
5. Only when tools work: do the theme alignment (read Dapple's hue picker, then edit MARI's real theme files).

## Rules from the user
Never send messages/emails for them. Never overwrite working code on a device without explicit approval; deliver
changes as new files. Say plainly what's untested. Keep replies short. Don't claim a guess as fact.
