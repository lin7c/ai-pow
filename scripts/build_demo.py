#!/usr/bin/env python3
"""Generate the offline multi-project AI-PoW v2 portfolio demo."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ai_pow_portfolio import sanitize_snapshot
from ai_pow_report import render_portfolio

ROOT = Path(__file__).resolve().parents[1]


def build_demo_snapshot():
    return sanitize_snapshot({
        "generated_at": "2026-12-05T17:30:00Z",
        "demo": True,
        "active_project": "laintas",
        "projects": [
            {
                "id": "laintas",
                "name": "Laintas",
                "repo_count": 4,
                "tokens": {
                    "total": 1423891204,
                    "by_source": [
                        {"label": "Claude Opus 4.6", "tokens": 768901250, "share": 0.54},
                        {"label": "GPT-5.3 Codex", "tokens": 370211713, "share": 0.26},
                        {"label": "Gemini 2.5 Pro", "tokens": 199344769, "share": 0.14},
                        {"label": "DeepSeek R1", "tokens": 85433472, "share": 0.06},
                    ],
                    "by_agent": [
                        {"label": "Claude Code", "tokens": 740423426, "share": 0.52},
                        {"label": "Codex", "tokens": 412928449, "share": 0.29},
                        {"label": "Laintas CLI", "tokens": 270539329, "share": 0.19},
                    ],
                    "by_repo": [
                        {"id": "helpwo", "name": "Helpwo", "tokens": 612273218, "share": 0.43},
                        {"id": "laintas-cli", "name": "laintas-cli", "tokens": 484123009, "share": 0.34},
                        {"id": "semifinished-mcp", "name": "semifinished-mcp", "tokens": 213583681, "share": 0.15},
                        {"id": "ai-pow", "name": "ai-pow", "tokens": 113911296, "share": 0.08},
                    ],
                },
                "maintenance": {
                    "first_commit_at": "2025-10-14T08:15:00Z",
                    "last_commit_at": "2026-12-05T16:40:00Z",
                    "span_days": 418,
                    "active_days": 186,
                },
                "code": {
                    "loc": 148240,
                    "files": 812,
                    "insertions": 445800,
                    "deletions": 297560,
                    "commits": 2684,
                },
                "effectiveness": {
                    "score_pct": 79,
                    "expansion_pct": 51,
                    "evolution_pct": 28,
                    "rework_pct": 21,
                },
                "repos": [
                    {
                        "id": "helpwo",
                        "name": "Helpwo",
                        "maintenance": {
                            "first_commit_at": "2026-01-08T11:20:00Z",
                            "last_commit_at": "2026-12-05T16:40:00Z",
                            "span_days": 332,
                            "active_days": 148,
                        },
                        "code": {"loc": 62410, "files": 348, "insertions": 184200, "deletions": 121790, "commits": 1240},
                        "effectiveness": {
                            "score_pct": 82,
                            "expansion_pct": 54,
                            "evolution_pct": 28,
                            "rework_pct": 18,
                            "basis": "git+aipow",
                            "ai_pow_commits": 318,
                            "rework_detail": {
                                "git_churn_pct": 16.4,
                                "precommit_rework_pct": 21.8,
                                "overwritten_pct": 14.2,
                                "reintroduced_pct": 3.1,
                            },
                        },
                        "tokens": {
                            "total": 612273218,
                            "by_source": [
                                {"label": "Claude Opus 4.6", "tokens": 355118466, "share": 0.58},
                                {"label": "GPT-5.3 Codex", "tokens": 159191037, "share": 0.26},
                                {"label": "Gemini 2.5 Pro", "tokens": 97963715, "share": 0.16},
                            ],
                            "by_agent": [
                                {"label": "Claude Code", "tokens": 336750270, "share": 0.55},
                                {"label": "Codex", "tokens": 183681965, "share": 0.30},
                                {"label": "Laintas CLI", "tokens": 91840983, "share": 0.15},
                            ],
                        },
                    },
                    {
                        "id": "laintas-cli",
                        "name": "laintas-cli",
                        "maintenance": {
                            "first_commit_at": "2025-10-14T08:15:00Z",
                            "last_commit_at": "2026-12-04T21:10:00Z",
                            "span_days": 418,
                            "active_days": 186,
                        },
                        "code": {"loc": 48120, "files": 265, "insertions": 142300, "deletions": 94180, "commits": 892},
                        "effectiveness": {
                            "score_pct": 76,
                            "expansion_pct": 48,
                            "evolution_pct": 28,
                            "rework_pct": 24,
                            "basis": "git+aipow",
                            "ai_pow_commits": 245,
                            "rework_detail": {
                                "git_churn_pct": 22.1,
                                "precommit_rework_pct": 27.6,
                                "overwritten_pct": 18.5,
                                "reintroduced_pct": 4.4,
                            },
                        },
                        "tokens": {
                            "total": 484123009,
                            "by_source": [
                                {"label": "Claude Opus 4.6", "tokens": 251743965, "share": 0.52},
                                {"label": "GPT-5.3 Codex", "tokens": 140395673, "share": 0.29},
                                {"label": "Gemini 2.5 Pro", "tokens": 58094761, "share": 0.12},
                                {"label": "DeepSeek R1", "tokens": 33888610, "share": 0.07},
                            ],
                        },
                    },
                    {
                        "id": "semifinished-mcp",
                        "name": "semifinished-mcp",
                        "maintenance": {
                            "first_commit_at": "2026-07-02T09:00:00Z",
                            "last_commit_at": "2026-11-28T19:30:00Z",
                            "span_days": 157,
                            "active_days": 62,
                        },
                        "code": {"loc": 26090, "files": 142, "insertions": 94800, "deletions": 68710, "commits": 384},
                        "effectiveness": {
                            "score_pct": 68,
                            "expansion_pct": 41,
                            "evolution_pct": 27,
                            "rework_pct": 32,
                            "basis": "git",
                            "ai_pow_commits": 0,
                            "rework_detail": {
                                "git_churn_pct": 32.0,
                                "precommit_rework_pct": None,
                                "overwritten_pct": None,
                                "reintroduced_pct": None,
                            },
                        },
                        "tokens": {
                            "total": 213583681,
                            "by_source": [
                                {"label": "Claude Opus 4.6", "tokens": 98248493, "share": 0.46},
                                {"label": "GPT-5.3 Codex", "tokens": 64075104, "share": 0.30},
                                {"label": "DeepSeek R1", "tokens": 51260084, "share": 0.24},
                            ],
                        },
                    },
                    {
                        "id": "ai-pow",
                        "name": "ai-pow",
                        "maintenance": {
                            "first_commit_at": "2026-09-12T06:41:00Z",
                            "last_commit_at": "2026-12-05T17:10:00Z",
                            "span_days": 85,
                            "active_days": 34,
                        },
                        "code": {"loc": 11620, "files": 57, "insertions": 24500, "deletions": 12880, "commits": 168},
                        "effectiveness": {
                            "score_pct": 88,
                            "expansion_pct": 61,
                            "evolution_pct": 27,
                            "rework_pct": 12,
                            "basis": "git+aipow",
                            "ai_pow_commits": 64,
                            "rework_detail": {
                                "git_churn_pct": 10.5,
                                "precommit_rework_pct": 14.1,
                                "overwritten_pct": 9.8,
                                "reintroduced_pct": 1.2,
                            },
                        },
                        "tokens": {
                            "total": 113911296,
                            "by_source": [
                                {"label": "Claude Opus 4.6", "tokens": 63790326, "share": 0.56},
                                {"label": "Gemini 2.5 Pro", "tokens": 43286293, "share": 0.38},
                                {"label": "GPT-5.3 Codex", "tokens": 6834677, "share": 0.06},
                            ],
                        },
                    },
                ],
            },
            {
                "id": "research-lab",
                "name": "Research Lab",
                "repo_count": 2,
                "tokens": {
                    "total": 96420000,
                    "by_source": [
                        {"label": "Gemini 2.5 Pro", "tokens": 57852000, "share": 0.60},
                        {"label": "Claude Sonnet 4.5", "tokens": 38568000, "share": 0.40},
                    ],
                    "by_agent": [
                        {"label": "Laintas CLI", "tokens": 57852000, "share": 0.60},
                        {"label": "Claude Code", "tokens": 38568000, "share": 0.40},
                    ],
                    "by_repo": [
                        {"id": "granite-quant", "name": "granite-quant", "tokens": 64280000, "share": 0.6667},
                        {"id": "bench-cmp", "name": "bench-cmp", "tokens": 32140000, "share": 0.3333},
                    ],
                },
                "maintenance": {
                    "first_commit_at": "2026-08-19T12:00:00Z",
                    "last_commit_at": "2026-11-18T14:20:00Z",
                    "span_days": 109,
                    "active_days": 39,
                },
                "code": {"loc": 18450, "files": 96, "insertions": 41200, "deletions": 22750, "commits": 214},
                "effectiveness": {"score_pct": 81, "expansion_pct": 55, "evolution_pct": 26, "rework_pct": 19},
                "repos": [
                    {
                        "id": "granite-quant",
                        "name": "granite-quant",
                        "maintenance": {"first_commit_at": "2026-08-19T12:00:00Z", "last_commit_at": "2026-11-18T14:20:00Z", "span_days": 109, "active_days": 31},
                        "code": {"loc": 12900, "files": 64, "insertions": 29400, "deletions": 16500, "commits": 148},
                        "effectiveness": {
                            "score_pct": 83, "expansion_pct": 57, "evolution_pct": 26, "rework_pct": 17,
                            "basis": "git", "ai_pow_commits": 0,
                            "rework_detail": {"git_churn_pct": 17.0, "precommit_rework_pct": None, "overwritten_pct": None, "reintroduced_pct": None},
                        },
                        "tokens": {
                            "total": 64280000,
                            "by_source": [
                                {"label": "Gemini 2.5 Pro", "tokens": 41782000, "share": 0.65},
                                {"label": "Claude Sonnet 4.5", "tokens": 22498000, "share": 0.35},
                            ],
                        },
                    },
                    {
                        "id": "bench-cmp",
                        "name": "bench-cmp",
                        "maintenance": {"first_commit_at": "2026-10-02T09:30:00Z", "last_commit_at": "2026-11-13T15:20:00Z", "span_days": 65, "active_days": 16},
                        "code": {"loc": 5550, "files": 32, "insertions": 11800, "deletions": 6250, "commits": 66},
                        "effectiveness": {
                            "score_pct": 77, "expansion_pct": 51, "evolution_pct": 26, "rework_pct": 23,
                            "basis": "git", "ai_pow_commits": 0,
                            "rework_detail": {"git_churn_pct": 23.0, "precommit_rework_pct": None, "overwritten_pct": None, "reintroduced_pct": None},
                        },
                        "tokens": {
                            "total": 32140000,
                            "by_source": [
                                {"label": "Gemini 2.5 Pro", "tokens": 16070000, "share": 0.50},
                                {"label": "Claude Sonnet 4.5", "tokens": 16070000, "share": 0.50},
                            ],
                        },
                    },
                ],
            },
        ],
    })


def main():
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/demo"
    output.mkdir(parents=True, exist_ok=True)
    snap = build_demo_snapshot()
    html = render_portfolio(snap)
    (output / "index.html").write_text(html, encoding="utf-8")
    print(f"Generated v2 multi-project demo: {output / 'index.html'} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
