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

---
## Update 2026-12-08 (Claude Code on roses). This replaces the diagnosis above.
**The diagnosis above was wrong.** MARI is its own app (`willolark/mari`, `E:\ai-models\lab\mari`, port 8800), not a hermes-agent profile.
`mari_read_file` / `mari_edit_file` ARE its real tools, and `web/src/design/tokens.css` + `web/public/js/dapple-dust.js` exist.
Ollama 0.40.15 is current and returns proper native tool calls. Nothing in this repo (guard, patch, preset) is needed for MARI.

**Real causes (reproduced on live Ollama):**
1. `harness_core._TOOL_HINT_RE` offered tools only on words like read/note/search; "edit"/"change" got no tools, so the model wrote fake calls as text.
2. Ollama loaded qwen3-coder:30b at 4096 ctx; a file read pushed out the system prompt and request ("you pasted code").

**Fix:** worktree `E:\ai-models\lab\mari-toolfix`, branch `mari/tool-fix` (uncommitted, NOT live): num_ctx 16384, more hint words,
8 tool rounds, final "answer now" note, inline-JSON call parser + test. Replay gives 3-8 real tool calls per reply; 153/154 tests
(podcast owner test fails before the change too). Waiting on Maia's OK to apply live and restart MARI.

**Theme task: still open.** Maia's Dapple hue is 180 (Teal; picker knob `hsl(208 90% 58%)`); MARI `--accent: #f2c25b` is ~41 deg.
The model wrongly said they already match. Verify its edit by hand.

**Repos are now separate:** MARI + Mari router = `willolark/mari`; Dapple = new private `willolark/dapple` (history split from
Hermes-Link, `E:\ai-models\lab\dapple`). Hermes-Link and MARI still hold their own working copies of Dapple; removing those needs Maia's OK.
