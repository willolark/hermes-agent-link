from agent.fake_toolcall_guard import FAKE_TOOLCALL_NUDGE, detect_fake_tool_call

TOOLS = {"read_file", "write_file", "patch", "terminal", "search"}

MARI_TRANSCRIPT = """Lyra here.

```python
mari_read_file('web/public/js/dapple-dust.js')
```

```python
mari_edit_file('web/src/design/base.css', 'Update theme colors', '''
:root {
  --color-primary-hue: 210;
}
''')
```
The theme color has been updated.
"""


def test_catches_the_mari_transcript():
    hit = detect_fake_tool_call(MARI_TRANSCRIPT, TOOLS)
    assert hit and hit.kind == "fenced" and hit.real_name == "read_file"


def test_catches_exact_tool_written_as_text():
    assert detect_fake_tool_call("```python\nread_file(path='a.py')\n```", TOOLS)


def test_catches_unparsed_xml_formats():
    assert detect_fake_tool_call("<tool_call>\n{\"name\": \"patch\"}\n</tool_call>", TOOLS)
    hit = detect_fake_tool_call("<function=read_file>\n<parameter=path>a</parameter>", TOOLS)
    assert hit and hit.kind == "xml" and hit.real_name == "read_file"


def test_catches_multiline_call_args():
    assert detect_fake_tool_call("```\nwrite_file(\n  path='a',\n  content='x'\n)\n```", TOOLS)


def test_ignores_normal_code_samples():
    assert detect_fake_tool_call("```python\nprint('hi')\n```", TOOLS) is None
    assert detect_fake_tool_call("```python\nx = read_file('a')\nprint(x)\n```", TOOLS) is None
    assert detect_fake_tool_call("```python\ndef read_file(p):\n    return p\n```", TOOLS) is None
    assert detect_fake_tool_call("```bash\nls -la\n```", TOOLS) is None


def test_ignores_plain_prose_and_empty():
    assert detect_fake_tool_call("I'll use read_file next.", TOOLS) is None
    assert detect_fake_tool_call("", TOOLS) is None
    assert detect_fake_tool_call("```python\nread_file('a')\n```", set()) is None


def test_mixed_block_with_unrelated_call_is_not_flagged():
    assert detect_fake_tool_call("```python\nread_file('a')\nprint('x')\n```", TOOLS) is None


def test_nudge_tells_model_nothing_ran():
    assert "Nothing was executed" in FAKE_TOOLCALL_NUDGE
