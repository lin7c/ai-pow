# SPDX-License-Identifier: MIT
"""Tests for multi-project portfolio aggregation, dual-track effectiveness,
strict zero-source-exposure sanitization, and the read-only live monitor server.
"""
import base64
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import ai_pow as pow
import ai_pow_portfolio as portfolio
from ai_pow_report import render_portfolio


def _git(root, *args, env=None):
    merged = {
        **subprocess.os.environ,
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.invalid",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.invalid",
        **(env or {}),
    }
    subprocess.run(["git", "-C", str(root), *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=merged)


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="aipow-port-")
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _make_repo(self, name):
        repo = self.base / name
        repo.mkdir(parents=True, exist_ok=True)
        _git(repo, "init", "-q")
        return repo

    def test_dual_track_and_strict_zero_source_leakage(self):
        repo_a = self._make_repo("core-api")
        secret_code = 'SECRET_PAYMENT_TOKEN = "sk_live_NEVER_LEAK_998877"\n'
        secret_path = repo_a / "internal" / "billing_secret_keys.py"
        secret_path.parent.mkdir(parents=True)
        secret_path.write_text(secret_code + "def charge():\n    return 1\n", encoding="utf-8")
        _git(repo_a, "add", ".")
        _git(repo_a, "commit", "-qm", "CONFIDENTIAL_COMMIT_SUBJECT_STRIPE_KEY",
             env={"GIT_AUTHOR_DATE": "2025-10-01T10:00:00Z", "GIT_COMMITTER_DATE": "2025-10-01T10:00:00Z"})

        # Enable AI-PoW on repo_a and record model usage + pre-commit rework
        rec = pow.Recorder(repo_a)
        rec.init()
        secret_path.write_text(secret_code + "def charge():\n    return 2\n\ndef refund():\n    return 0\n", encoding="utf-8")
        rec.sample()
        # Overwrite refund before committing -> pre-commit rework
        secret_path.write_text(secret_code + "def charge():\n    return 3\n\ndef refund():\n    return 1\n", encoding="utf-8")
        rec.sample()
        rec.record("model.usage", {
            "model": "claude-opus-4-6-20260205",
            "measurement": "provider_reported",
            "input_tokens": 120000,
            "cached_input_tokens": 40000,  # subset of input_tokens, must NOT double count
            "cache_write_tokens": 5000,
            "output_tokens": 15000,
            "reasoning_tokens": 3000,      # subset of output_tokens, must NOT double count
        }, source="claude-code")
        _git(repo_a, "add", ".")
        _git(repo_a, "commit", "-qm", "INTERNAL_HOTFIX_CUSTOMER_ACME",
             env={"GIT_AUTHOR_DATE": "2025-10-03T10:00:00Z", "GIT_COMMITTER_DATE": "2025-10-03T10:00:00Z"})
        rec.seal()
        # Unsealed live epoch usage should also be captured immediately
        rec.record("model.usage", {
            "model": "gpt-5.3-codex",
            "measurement": "provider_reported",
            "input_tokens": 50000,
            "output_tokens": 10000,
        }, source="codex")

        # Second repo WITHOUT ai-pow initialized (pure Git track)
        repo_b = self._make_repo("web-ui")
        (repo_b / "app.ts").write_text("export const x = 1;\nexport const y = 2;\n", encoding="utf-8")
        _git(repo_b, "add", ".")
        _git(repo_b, "commit", "-qm", "PRIVATE_WEB_INIT",
             env={"GIT_AUTHOR_DATE": "2026-01-15T10:00:00Z", "GIT_COMMITTER_DATE": "2026-01-15T10:00:00Z"})

        cfg = self.base / "projects.json"
        portfolio.project_add_repo("Laintas", repo_a, alias="Core API", path=cfg)
        portfolio.project_add_repo("Laintas", repo_b, alias="Web UI", path=cfg)

        snap = portfolio.collect_portfolio_snapshot(config_path=cfg)
        self.assertEqual(snap["schema"], "aipow-portfolio-v2")
        self.assertEqual(len(snap["projects"]), 1)
        proj = snap["projects"][0]
        self.assertEqual(proj["name"], "Laintas")
        self.assertEqual(proj["repo_count"], 2)

        # Total tokens: (120000 + 5000 + 15000) + (50000 + 10000) = 200000 (no cache/reasoning double count)
        self.assertEqual(proj["tokens"]["total"], 200000)
        src_map = {item["label"]: item["tokens"] for item in proj["tokens"]["by_source"]}
        self.assertEqual(src_map["Claude Opus 4.6"], 140000)
        self.assertEqual(src_map["GPT-5.3 Codex"], 60000)
        self.assertEqual(proj["maintenance"]["first_commit_at"], "2025-10-01T10:00:00Z")
        self.assertGreaterEqual(proj["maintenance"]["span_days"], 1)

        by_name = {r["name"]: r for r in proj["repos"]}
        self.assertEqual(by_name["Core API"]["effectiveness"]["basis"], "git+aipow")
        self.assertEqual(by_name["Web UI"]["effectiveness"]["basis"], "git")
        for r in proj["repos"]:
            eff = r["effectiveness"]
            self.assertEqual(eff["expansion_pct"] + eff["evolution_pct"] + eff["rework_pct"], 100)
            self.assertEqual(eff["score_pct"], eff["expansion_pct"] + eff["evolution_pct"])

        # Strict zero-source-exposure checks on JSON and HTML
        html = render_portfolio(snap)
        serialized = json.dumps(snap, ensure_ascii=False)
        forbidden_leaks = [
            "sk_live_NEVER_LEAK_998877",
            "SECRET_PAYMENT_TOKEN",
            "billing_secret_keys.py",
            "internal/",
            "CONFIDENTIAL_COMMIT_SUBJECT_STRIPE_KEY",
            "INTERNAL_HOTFIX_CUSTOMER_ACME",
            "PRIVATE_WEB_INIT",
            str(self.base),
            "def charge",
        ]
        for leak in forbidden_leaks:
            self.assertNotIn(leak, serialized, f"Leaked into JSON: {leak}")
            self.assertNotIn(leak, html, f"Leaked into HTML: {leak}")

    def test_monitor_server_auth_headers_and_routes(self):
        repo = self._make_repo("demo-repo")
        (repo / "main.py").write_text("print('SECRET_SERVER_BODY')\n", encoding="utf-8")
        _git(repo, "add", ".")
        _git(repo, "commit", "-qm", "SECRET_COMMIT_MSG")

        token = "super-secret-monitor-token"
        httpd = portfolio.make_monitor_server(
            lambda: portfolio.collect_single_repo_snapshot(repo, display_name="Demo"),
            host="127.0.0.1",
            port=0,
            refresh_seconds=60,
            auth_token=token,
        )
        port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        base_url = f"http://127.0.0.1:{port}"
        try:
            # /healthz works without auth
            with urlopen(f"{base_url}/healthz", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertTrue(json.loads(resp.read())["ok"])

            # /api/snapshot without token -> 401
            with self.assertRaises(HTTPError) as ctx:
                urlopen(f"{base_url}/api/snapshot", timeout=5)
            self.assertEqual(ctx.exception.code, 401)

            # /api/snapshot with Bearer token -> 200 + strict headers + no leaks
            req = Request(f"{base_url}/api/snapshot", headers={"Authorization": f"Bearer {token}"})
            with urlopen(req, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
                self.assertEqual(resp.headers.get("X-Frame-Options"), "DENY")
                self.assertEqual(resp.headers.get("Referrer-Policy"), "no-referrer")
                body = resp.read().decode("utf-8")
                self.assertNotIn("SECRET_SERVER_BODY", body)
                self.assertNotIn("SECRET_COMMIT_MSG", body)
                self.assertNotIn("main.py", body)

            # / with Basic auth -> 200 HTML
            b64 = base64.b64encode(f"user:{token}".encode()).decode()
            req_html = Request(f"{base_url}/", headers={"Authorization": f"Basic {b64}"})
            with urlopen(req_html, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                html = resp.read().decode("utf-8")
                self.assertIn("aipow-portfolio-v2", html)
                self.assertIn("/api/snapshot", html)
                self.assertNotIn("SECRET_SERVER_BODY", html)

            # Path traversal / unknown route -> 404
            req_404 = Request(f"{base_url}/../../etc/passwd", headers={"Authorization": f"Bearer {token}"})
            with self.assertRaises(HTTPError) as ctx:
                urlopen(req_404, timeout=5)
            self.assertEqual(ctx.exception.code, 404)

            # POST rejected with 405
            req_405 = Request(f"{base_url}/api/snapshot", data=b"{}", method="POST",
                              headers={"Authorization": f"Bearer {token}"})
            with self.assertRaises(HTTPError) as ctx:
                urlopen(req_405, timeout=5)
            self.assertEqual(ctx.exception.code, 405)
        finally:
            httpd.shutdown()
            httpd.aipow_cache.stop()
            httpd.server_close()
            thread.join(timeout=3)

    def test_agent_log_scanner_deduplicates_and_strips_paths(self):
        repo = self._make_repo("svc")
        (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
        _git(repo, "add", ".")
        _git(repo, "commit", "-qm", "init")

        claude_dir = self.base / "claude_logs" / "proj"
        claude_dir.mkdir(parents=True)
        # Streaming chunks for same message.id must count only final usage
        (claude_dir / "s1.jsonl").write_text(
            json.dumps({"cwd": str(repo), "message": {"id": "m1", "model": "claude-opus-4-7",
                                                       "content": "SECRET_PROMPT_TEXT",
                                                       "usage": {"input_tokens": 100, "output_tokens": 10}}}) + "\n"
            + json.dumps({"cwd": str(repo), "message": {"id": "m1", "model": "claude-opus-4-7",
                                                         "usage": {"input_tokens": 100, "cache_read_input_tokens": 900,
                                                                   "cache_creation_input_tokens": 200, "output_tokens": 50}}}) + "\n",
            encoding="utf-8",
        )
        codex_dir = self.base / "codex_logs" / "2026"
        codex_dir.mkdir(parents=True)
        # Codex launched in workspace root but touching repo via function_call -> attributed to SVC!
        (codex_dir / "c1.jsonl").write_text(
            json.dumps({"type": "session_meta", "payload": {"cwd": str(self.base)}}) + "\n"
            + json.dumps({"type": "turn_context", "payload": {"model": "gpt-5.3-codex"}}) + "\n"
            + json.dumps({"type": "response_item", "payload": {"type": "function_call", "arguments": f'{{"cmd":"ls {repo}"}}'}}) + "\n"
            + json.dumps({"type": "event_msg", "payload": {"type": "token_count", "info": {
                "total_token_usage": {"input_tokens": 5000, "cached_input_tokens": 2000, "output_tokens": 500, "total_tokens": 5500}}}}) + "\n",
            encoding="utf-8",
        )
        # Laintas CLI monthly usage JSONL
        laintas_dir = self.base / "laintas_usage"
        laintas_dir.mkdir(parents=True)
        (laintas_dir / "2026-11.jsonl").write_text(
            json.dumps({"model": "glm-5.3", "in": 2000, "cachedIn": 500, "cacheWrite": 100, "out": 400}) + "\n",
            encoding="utf-8",
        )
        # OpenCode SQLite DB
        oc_db = self.base / "opencode.db"
        import sqlite3
        conn = sqlite3.connect(oc_db)
        conn.execute("CREATE TABLE session(id TEXT PRIMARY KEY, directory TEXT)")
        conn.execute("CREATE TABLE message(id TEXT PRIMARY KEY, session_id TEXT, data TEXT)")
        conn.execute("INSERT INTO session VALUES ('s1', ?)", (str(repo),))
        conn.execute("INSERT INTO message VALUES ('m1', 's1', ?)", (json.dumps({
            "role": "assistant", "modelID": "kimi-k3",
            "tokens": {"total": 3000, "input": 2500, "output": 500},
            "path": {"cwd": str(repo)},
        }),))
        conn.commit()
        conn.close()
        # Antigravity transcript JSONL
        ag_dir = self.base / "ag_brain" / "conv1" / ".system_generated" / "logs"
        ag_dir.mkdir(parents=True)
        (ag_dir / "transcript.jsonl").write_text(
            json.dumps({"model": "gemini-4-neon-high", "input_tokens": 600, "cache_read_tokens": 400,
                        "output_tokens": 200, "tool_calls": [{"path": str(repo / "app.py")}]}) + "\n",
            encoding="utf-8",
        )

        cfg = self.base / "cfg.json"
        cfg.write_text(json.dumps({
            "version": 1,
            "default_project": "laintas",
            "projects": {
                "laintas": {
                    "name": "Laintas",
                    "workspace_roots": [str(self.base)],
                    "agent_logs": {
                        "claude_dirs": [str(claude_dir.parent)],
                        "codex_dirs": [str(codex_dir.parent)],
                        "laintas_usage_dirs": [str(laintas_dir)],
                        "opencode_dbs": [str(oc_db)],
                        "antigravity_dirs": [str(self.base / "ag_brain")],
                    },
                    "repos": [{"name": "SVC", "path": str(repo)}],
                }
            },
        }), encoding="utf-8")

        snap = portfolio.collect_portfolio_snapshot(config_path=cfg)
        proj = snap["projects"][0]
        # Repo SVC: Claude(1250) + Codex(5500) + OpenCode(3000) + Antigravity(1200) = 10950
        # Workspace Laintas CLI: 2000 + 100 + 400 = 2500 -> Project total = 13450
        self.assertEqual(proj["tokens"]["total"], 13450)
        self.assertEqual(proj["repos"][0]["tokens"]["total"], 10950)
        sources = {s["label"]: s["tokens"] for s in proj["tokens"]["by_source"]}
        self.assertEqual(sources["GPT-5.3 Codex"], 5500)
        self.assertEqual(sources["Kimi K3"], 3000)
        self.assertEqual(sources["GLM-5.3"], 2500)
        self.assertEqual(sources["Claude Opus 4.7"], 1250)
        self.assertEqual(sources["Gemini 4 Neon"], 1200)
        agents = {a["label"]: a["tokens"] for a in proj["tokens"]["by_agent"]}
        self.assertEqual(agents["Codex"], 5500)
        self.assertEqual(agents["OpenCode"], 3000)
        self.assertEqual(agents["Laintas CLI"], 2500)
        self.assertEqual(agents["Claude Code"], 1250)
        self.assertEqual(agents["Antigravity"], 1200)
        raw_out = json.dumps(snap, ensure_ascii=False)
        self.assertNotIn("SECRET_PROMPT_TEXT", raw_out)
        self.assertNotIn(str(self.base), raw_out)


if __name__ == "__main__":
    unittest.main()
