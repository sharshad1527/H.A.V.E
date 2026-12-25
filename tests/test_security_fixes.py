"""Security and correctness regression tests for H.A.V.E."""
import os
import sys
import types
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)


def _import_mcp_server(monkeypatch, projects_dir):
    """Import mcp_server using a lightweight FastMCP stub if fastmcp is not installed."""
    monkeypatch.setenv("HAVE_PROJECTS_DIR", str(projects_dir))
    if "fastmcp" not in sys.modules:
        try:
            import fastmcp  # noqa: F401
        except ImportError:
            stub = types.ModuleType("fastmcp")

            class _FakeFastMCP:
                def __init__(self, name):
                    self.name = name

                def tool(self, fn):
                    return fn

                def run(self):
                    pass

            stub.FastMCP = _FakeFastMCP
            monkeypatch.setitem(sys.modules, "fastmcp", stub)

    sys.modules.pop("mcp_server", None)
    import mcp_server
    return mcp_server


def test_mcp_resolve_rejects_path_traversal(monkeypatch, tmp_path):
    mcp_server = _import_mcp_server(monkeypatch, tmp_path)

    with pytest.raises(ValueError, match="escapes projects directory"):
        mcp_server._resolve("../../etc/passwd")

    with pytest.raises(ValueError, match="escapes projects directory"):
        mcp_server._resolve("/etc/passwd")

    # A normal relative path inside _PROJECTS_DIR still works
    valid = mcp_server._resolve("demo/project.csv")
    assert os.path.commonpath([os.path.realpath(tmp_path), valid]) == os.path.realpath(tmp_path)


def test_ass_override_tags_and_newlines_stripped(monkeypatch, tmp_path):
    # Ensure repo-local utils/paths.py is importable even if a global utils.py exists
    if "utils.paths" not in sys.modules:
        import importlib.util
        paths_file = os.path.join(REPO_ROOT, "utils", "paths.py")
        spec = importlib.util.spec_from_file_location("utils.paths", paths_file)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        utils_pkg = types.ModuleType("utils")
        utils_pkg.__path__ = [os.path.join(REPO_ROOT, "utils")]
        utils_pkg.paths = mod
        monkeypatch.setitem(sys.modules, "utils", utils_pkg)
        monkeypatch.setitem(sys.modules, "utils.paths", mod)

    from core.captions_engine import create_ass_file

    out = tmp_path / "captions.ass"
    timeline = [
        {
            "script_line": "{\\pos(0,0)}hello\nworld",
            "start_time": 0.0,
            "end_time": 2.0,
            "show_caption": True,
            "words": [
                {"word": "{\\pos(0,0)}hello\nworld", "start": 0.0, "end": 2.0},
            ],
        }
    ]
    res = create_ass_file(timeline, 1920, 1080, str(out))
    assert res == str(out)
    content = out.read_text(encoding="utf-8")
    dialogue_lines = [line for line in content.splitlines() if line.startswith("Dialogue:")]
    assert len(dialogue_lines) >= 1
    for line in dialogue_lines:
        assert "{\\pos(0,0)}" not in line
        # User text starts right after the prefix styling tag's closing brace
        user_part = line.split("}", 1)[1]
        # Remove the two highlight tags inserted by create_ass_file
        user_part = user_part.replace("{\\c&H0070F7&}", "").replace("{\\c&HFFFFFF&}", "")
        assert "{" not in user_part
        assert "}" not in user_part
        assert "\n" not in user_part
        assert "\r" not in user_part


def test_transcribe_and_sync_respects_model_size(monkeypatch, tmp_path):
    mcp_server = _import_mcp_server(monkeypatch, tmp_path)

    captured = {}

    class _FakeAudioSyncEngine:
        def __init__(self, model_size="base"):
            captured["model_size"] = model_size

        def transcribe_audio(self, audio_path):
            return []

        def match_script_to_audio(self, script_data, segments):
            return [
                {
                    "start_time": 0.0,
                    "end_time": 1.0,
                    "confidence": 100.0,
                    "words": [],
                }
            ]

    fake_whisper_mod = types.ModuleType("core.whisper_engine")
    fake_whisper_mod.AudioSyncEngine = _FakeAudioSyncEngine
    monkeypatch.setitem(sys.modules, "core.whisper_engine", fake_whisper_mod)

    class _FakeClip:
        def __init__(self):
            self.media_path = "a.png"
            self.script_text = "hello"
            self.start_time = 0.0
            self.end_time = 0.0
            self.whisper_confidence = 0.0
            self.words = []

    class _FakeProject:
        def __init__(self, filepath):
            self.filepath = filepath
            self.audio_path = str(tmp_path / "voice.mp3")
            self.whisper_model = "Base"
            self.clips = [_FakeClip()]
            self.is_dirty = False

    fake_proj = _FakeProject(str(tmp_path / "p.csv"))
    monkeypatch.setattr(mcp_server, "_load", lambda path: fake_proj)
    monkeypatch.setattr(mcp_server.ProjectService, "save_project", lambda p: p.filepath)

    tool = mcp_server.transcribe_and_sync
    fn = getattr(tool, "fn", tool)
    result = fn("p.csv", model_size="small")
    assert captured["model_size"] == "small"
    assert result["model_size"] == "small"
