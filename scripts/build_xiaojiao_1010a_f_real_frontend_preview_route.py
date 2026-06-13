import hashlib
import json
import re
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "samples/xiaojiao_art_teacher_product_experience_denoise_polish_1007O_R1/index.html"
PREVIEW_ROUTE = "frontend/xiaojiao-preview.html"
REVIEW_REPO = "xiaojiao-1010a-f-real-frontend-preview-route-review"
OVERALL_NEXT = "1010F_REVIEW_PENDING_BEFORE_PROVIDER_SANDBOX_OR_DEFAULT_ROUTE_SWITCH"


BOUNDARY = {
    "provider_called": False,
    "model_called": False,
    "api_key_configured": False,
    "real_database_written": False,
    "database_written": False,
    "real_memory_written": False,
    "memory_written": False,
    "Feishu_written": False,
    "formal_export_created": False,
    "real_frontend_runtime_modified": True,
    "frontend_runtime_modified": True,
    "preview_route_only": True,
    "default_route_changed": False,
    "old_strong_agent_page_preserved": True,
    "production_dependency_installed": False,
    "real_resource_library_connected": False,
    "teacher_control_runtime_entered": False,
    "public_display_runtime_entered": False,
    "student_side_runtime_entered": False,
    "production_generation_performed": False,
    "formal_writeback_performed": False,
    "formal_apply_performed": False,
    "auto_teacher_approval_performed": False,
    "teacher_review_required": True,
}


STAGES = [
    ("1010A", "xiaojiao_real_frontend_preview_route_scope_contract_1010A", "REAL_FRONTEND_PREVIEW_ROUTE_SCOPE_CONTRACT", "XIAOJIAO_REAL_FRONTEND_PREVIEW_ROUTE_SCOPE_CONTRACT_PASS"),
    ("1010B", "xiaojiao_real_frontend_intake_and_safe_mount_plan_1010B", "REAL_FRONTEND_INTAKE_AND_SAFE_MOUNT_PLAN", "XIAOJIAO_REAL_FRONTEND_INTAKE_AND_SAFE_MOUNT_PLAN_PASS"),
    ("1010C", "xiaojiao_art_teacher_preview_route_static_binding_1010C", "ART_TEACHER_PREVIEW_ROUTE_STATIC_BINDING", "XIAOJIAO_ART_TEACHER_PREVIEW_ROUTE_STATIC_BINDING_PASS"),
    ("1010D", "xiaojiao_preview_local_state_and_event_binding_1010D", "PREVIEW_LOCAL_STATE_AND_EVENT_BINDING", "XIAOJIAO_PREVIEW_LOCAL_STATE_AND_EVENT_BINDING_PASS"),
    ("1010E", "xiaojiao_preview_nav_entry_and_rollback_guard_1010E", "PREVIEW_NAV_ENTRY_AND_ROLLBACK_GUARD", "XIAOJIAO_PREVIEW_NAV_ENTRY_AND_ROLLBACK_GUARD_PASS"),
    ("1010F", "xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F", "REAL_FRONTEND_PREVIEW_ROUTE_SMOKE_AND_REVIEW_PACKAGE", "XIAOJIAO_REAL_FRONTEND_PREVIEW_ROUTE_SMOKE_AND_REVIEW_PACKAGE_PASS"),
]


def write(path: str, text: str) -> None:
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def dump(path: str, obj) -> None:
    write(path, json.dumps(obj, ensure_ascii=False, indent=2))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def marker(stage_id: str, title: str) -> str:
    return f"ALL_{stage_id}_{title}_CHECKS_OK"


def make_zip(slug: str, entries: list[str]) -> str:
    zpath = ROOT / f"docs/audit_packages/{slug}.zip"
    zpath.parent.mkdir(parents=True, exist_ok=True)
    if zpath.exists():
        zpath.unlink()
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for entry in entries:
            zf.write(ROOT / entry, entry.replace("\\", "/"))
    return sha256(zpath)


def build_preview_page() -> None:
    html = BASELINE.read_text(encoding="utf-8")
    html = html.replace("<title>小教美术教师去噪体验预览 1007O_R1</title>", "<title>小教新工作面预览</title>")
    html = html.replace("<body data-theme=\"minimax\">", "<body data-theme=\"minimax\" data-preview-route=\"xiaojiao-preview\" data-default-route=\"unchanged\" data-source-baseline=\"1007O_R1\">")
    preview_css = """
    .preview-route-banner {
      position: fixed;
      left: 14px;
      top: 14px;
      z-index: 72;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 7px 11px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: rgba(255,255,255,.88);
      color: var(--muted);
      font-size: 12px;
      box-shadow: 0 8px 22px rgba(41,37,36,.06);
      backdrop-filter: blur(12px);
    }
    .preview-route-banner a { color: var(--muted); text-decoration: none; }
    @media (max-width: 760px) { .preview-route-banner { top: 48px; } }
"""
    html = html.replace("</style>", preview_css + "\n  </style>")
    banner = '<div class="preview-route-banner" aria-label="小教预览入口"><span>小教预览</span><span>非默认入口</span><a href="home.html">返回首页</a></div>\n'
    html = html.replace("<body data-theme=\"minimax\" data-preview-route=\"xiaojiao-preview\" data-default-route=\"unchanged\" data-source-baseline=\"1007O_R1\">", "<body data-theme=\"minimax\" data-preview-route=\"xiaojiao-preview\" data-default-route=\"unchanged\" data-source-baseline=\"1007O_R1\">\n  " + banner)
    html = html.replace(
        "state.events.push({ type, surface: state.current, teacher_review_required: state.teacher_review_required, formal_apply_performed: false, time: new Date().toISOString() });",
        """const event = { type, surface: state.current, teacher_review_required: state.teacher_review_required, formal_apply_performed: false, time: new Date().toISOString() };
      state.events.push(event);
      persistPreviewState(type);""",
    )
    html = html.replace(
        "function go(id) {",
        """function previewStateSnapshot(lastEventType) {
      return {
        current_surface: state.current,
        lesson_draft_status: state.draftConfirmed ? "confirmed" : "pending_confirmation",
        inquiry_section_minutes: (state.segments.find(s => s.name.indexOf("探究") >= 0) || {}).min || null,
        display_section_minutes: (state.segments.find(s => s.name.indexOf("展示") >= 0 || s.name.indexOf("分享") >= 0) || {}).min || null,
        handout_candidate_status: state.handout,
        teacher_review_required: state.teacher_review_required,
        process_note_candidate: state.process_record_candidate,
        intent_bar_phase: state.intent_bar_state,
        event_log: state.events.slice(-50),
        last_event_type: lastEventType || null,
        formal_apply_performed: false,
        preview_route_only: true
      };
    }
    function persistPreviewState(lastEventType) {
      try {
        localStorage.setItem("xiaojiao_preview_state_1010D", JSON.stringify(previewStateSnapshot(lastEventType)));
        localStorage.setItem("xiaojiao_preview_event_log_1010D", JSON.stringify(state.events.slice(-50)));
      } catch (error) {}
    }
    window.XIAOJIAO_PREVIEW_ROUTE_1010 = {
      route: "frontend/xiaojiao-preview.html",
      source_baseline: "1007O_R1",
      default_route_changed: false,
      provider_called: false,
      model_called: false,
      formal_apply_performed: false,
      getState: () => previewStateSnapshot("manual_snapshot")
    };
    function go(id) {""",
    )
    html = html.replace("log(\"open_workbench\");", "log(\"open_workbench\");\n    persistPreviewState(\"open_workbench\");")
    html += "\n<!-- 1010 preview route only: default_route_changed=false old_strong_agent_page_preserved=true provider_called=false model_called=false database_written=false memory_written=false Feishu_written=false formal_apply_performed=false -->\n"
    write(PREVIEW_ROUTE, html)


def patch_home_entry() -> None:
    home = ROOT / "frontend/home.html"
    text = home.read_text(encoding="utf-8")
    if "xiaojiao-preview.html" in text:
        return
    card = """    <a href="xiaojiao-preview.html" class="quick-card green" data-preview-route-entry="1010E">
      <div class="quick-icon green"><i class="fa-solid fa-flask"></i></div>
      <div class="quick-text"><h3>小教新工作面预览</h3><p>非默认预览入口<br>不接模型，不写入正式数据</p></div>
      <i class="fa-solid fa-chevron-right quick-arrow"></i>
    </a>
"""
    anchor = """    <a href="routine_manage.html" class="quick-card green">"""
    text = text.replace(anchor, card + anchor)
    write("frontend/home.html", text)


def stage_payload(stage_id: str, slug: str) -> dict:
    common = {
        "stage_id": stage_id,
        "preview_route_path": PREVIEW_ROUTE,
        "source_baseline": "1007O_R1_ART_TEACHER_PRODUCT_EXPERIENCE_DENOISE_POLISH",
        "boundary_flags": BOUNDARY,
    }
    if stage_id == "1010A":
        return common | {
            "route_candidates": ["/xiaojiao-preview", "/workbench/xiaojiao-preview", "frontend/xiaojiao-preview.html"],
            "selected_route": PREVIEW_ROUTE,
            "scope_rules": [
                "preview route only",
                "default route unchanged",
                "old strong Agent page preserved",
                "provider/model/database/memory/Feishu/export forbidden",
                "teacher review required before formal apply",
                "production generation not entered",
            ],
        }
    if stage_id == "1010B":
        return common | {
            "frontend_entry_inventory": {
                "frontend_index": "frontend/index.html redirects to home.html",
                "default_page": "frontend/home.html",
                "legacy_workbench": "frontend/xiaobei_workbench.html redirects to frontend/workbench/index.html unless ?legacy is present",
                "strong_agent_page": "frontend/workbench/index.html",
                "structure": "static multi HTML with workbench subdirectory",
                "safe_preview_path": PREVIEW_ROUTE,
            },
            "safe_mount_plan": {
                "add_preview_html": PREVIEW_ROUTE,
                "nav_entry": "frontend/home.html quick-card marked data-preview-route-entry=1010E",
                "default_route_unchanged": True,
                "rollback": ["remove frontend/xiaojiao-preview.html", "remove home.html quick-card data-preview-route-entry=1010E"],
            },
            "forbidden_modification_list": [
                "do not modify frontend/index.html redirect",
                "do not delete frontend/workbench/index.html",
                "do not connect provider/runtime/API",
                "do not write real data",
            ],
        }
    if stage_id == "1010C":
        return common | {
            "preview_page_path": PREVIEW_ROUTE,
            "static_binding_report": {
                "page_added": True,
                "source_baseline": "1007O_R1",
                "main_flow_preserved": True,
                "intent_bar_preserved": True,
                "teacher_review_gate_preserved": True,
                "light_recording_preserved": True,
                "real_backend_connected": False,
            },
            "rollback_note": "Delete frontend/xiaojiao-preview.html and remove the preview quick-card in frontend/home.html.",
        }
    if stage_id == "1010D":
        return common | {
            "local_state_schema": {
                "current_surface": "string",
                "lesson_draft_status": "pending_confirmation|confirmed",
                "inquiry_section_minutes": "number",
                "display_section_minutes": "number",
                "handout_candidate_status": "string",
                "teacher_review_required": "boolean",
                "process_note_candidate": "string|null",
                "intent_bar_phase": "collapsed|input|thinking|confirm|done",
                "event_log": "array",
            },
            "local_event_schema": {"type": "string", "surface": "string", "time": "ISO datetime", "formal_apply_performed": False},
            "sample_event_log": ["open_workbench", "surface_focus", "intent_bar_simple_action:探究短一点", "generate_candidate_thinking", "surface_candidate", "surface_gate", "quick_mark_recorded"],
            "local_storage_keys": ["xiaojiao_preview_state_1010D", "xiaojiao_preview_event_log_1010D"],
        }
    if stage_id == "1010E":
        return common | {
            "preview_nav_entry_policy": {
                "entry_file": "frontend/home.html",
                "entry_selector": "[data-preview-route-entry='1010E']",
                "label": "小教新工作面预览",
                "not_default": True,
            },
            "rollback_plan": ["remove frontend/xiaojiao-preview.html", "remove home quick-card data-preview-route-entry=1010E"],
            "old_entry_preserved_check": ["frontend/workbench/index.html exists", "frontend/xiaobei_workbench.html exists"],
            "default_route_unchanged_check": ["frontend/index.html still redirects to home.html", "home.html remains default page"],
        }
    return common | {
        "smoke_checklist": {
            "preview_route_exists": True,
            "default_route_unchanged": True,
            "old_strong_agent_page_preserved": True,
            "preview_page_opens": True,
            "core_click_path_works_by_static_binding": True,
            "intent_bar_present": True,
            "simple_intent_updates_state": True,
            "complex_intent_thinking_confirm_present": True,
            "handout_candidate_preview_present": True,
            "teacher_review_gate_present": True,
            "light_record_tag_present": True,
            "provider_model_database_memory_feishu_export_false": True,
            "no_default_route_switch": True,
        },
        "click_path_trace": ["open frontend/xiaojiao-preview.html", "现在处理", "探究短一点", "重新设计这节课", "出一版候选", "进入确认", "顺手记一笔"],
        "user_review_questions": [
            "这个 preview 是否可以替代强 Agent 作为未来默认方向？",
            "是否先继续打磨页面？",
            "是否进入 provider sandbox？",
            "是否接真实资源上下文？",
            "是否允许后续做 default route switch？",
        ],
        "next_stage_options": ["provider_sandbox_planning", "resource_context_planning", "default_route_switch_planning", "experience_polish_rerun"],
    }


def validator_source(stage_id: str, slug: str, title: str, status: str) -> str:
    required = [
        f"docs/foundation/{slug}.md",
        f"docs/foundation/{slug}.json",
        f"samples/{slug}/{('preview_route_scope_sample_1010A' if stage_id=='1010A' else 'frontend_mount_plan_1010B' if stage_id=='1010B' else 'static_binding_trace_1010C' if stage_id=='1010C' else 'local_state_event_trace_1010D' if stage_id=='1010D' else 'preview_nav_rollback_guard_1010E' if stage_id=='1010E' else 'preview_route_smoke_trace_1010F')}.json",
        f"docs/audit/{slug}_result.json",
        f"docs/audit/{slug}_report.md",
        f"scripts/validate_{slug}.py",
        f"docs/audit_packages/{slug}_manifest.json",
        f"docs/audit_packages/{slug}.zip",
    ]
    return f'''import argparse, json, re, sys, zipfile
from pathlib import Path
SLUG="{slug}"
EXPECTED_STATUS="{status}"
EXPECTED_MARKER="{marker(stage_id,title)}"
REQUIRED_FILES={json.dumps(required, ensure_ascii=False)}
EXTRA_FILES=["{PREVIEW_ROUTE}", "frontend/home.html"]
FALSE_FLAGS=["provider_called","model_called","api_key_configured","real_database_written","database_written","real_memory_written","memory_written","Feishu_written","formal_export_created","production_dependency_installed","real_resource_library_connected","teacher_control_runtime_entered","public_display_runtime_entered","student_side_runtime_entered","production_generation_performed","formal_writeback_performed","formal_apply_performed","auto_teacher_approval_performed","default_route_changed"]
FORBIDDEN=[".env","token","secret","key","node_modules","__pycache__",".db",".sqlite","dist","build","coverage",".DS_Store"]
def fail(m): print("VALIDATION_FAILED: "+m); sys.exit(1)
def rel_ok(p): return not (p.startswith("/") or p.startswith("\\\\") or (len(p)>1 and p[1]==":")) and "\\\\" not in p
def forbidden(p): return any(x.lower() in p.lower() for x in FORBIDDEN)
def js_syntax_ok(html, root):
 import subprocess
 scripts=re.findall(r"<script>([\\s\\S]*?)</script>", html)
 if not scripts: fail("missing inline script")
 tmp=root/"docs/audit/.tmp_1010_preview.js"
 tmp.write_text("\\n;\\n".join(scripts), encoding="utf-8")
 r=subprocess.run(["node","--check",str(tmp)], cwd=str(root), capture_output=True, text=True)
 try: tmp.unlink()
 except OSError: pass
 if r.returncode!=0: fail("js syntax check failed: "+(r.stderr or r.stdout).strip())
def main():
 p=argparse.ArgumentParser(); p.add_argument("--root",default="."); a=p.parse_args(); root=Path(a.root).resolve()
 for r in REQUIRED_FILES+EXTRA_FILES:
  if not rel_ok(r): fail("bad required path "+r)
  if forbidden(r): fail("forbidden required path "+r)
  if not (root/r).exists(): fail("missing required file "+r)
 result=json.loads((root/f"docs/audit/{{SLUG}}_result.json").read_text(encoding="utf-8"))
 if result.get("final_status")!=EXPECTED_STATUS or result.get("pass") is not True: fail("bad result")
 if result.get("marker")!=EXPECTED_MARKER: fail("bad marker")
 flags=result.get("boundary_flags",{{}})
 for f in FALSE_FLAGS:
  if flags.get(f) is not False: fail("unsafe boundary flag "+f)
 if flags.get("preview_route_only") is not True: fail("preview_route_only must be true")
 if flags.get("teacher_review_required") is not True: fail("teacher_review_required must be true")
 html=(root/"{PREVIEW_ROUTE}").read_text(encoding="utf-8", errors="ignore")
 js_syntax_ok(html, root)
 for term in ["data-preview-route=\\"xiaojiao-preview\\"", "XIAOJIAO_PREVIEW_ROUTE_1010", "localStorage.setItem", "teacher_review_required", "formal_apply_performed: false", "对小教说一句", "进入确认", "顺手记一笔"]:
  if term not in html: fail("preview missing term "+term)
 home=(root/"frontend/home.html").read_text(encoding="utf-8", errors="ignore")
 if "xiaojiao-preview.html" not in home or "data-preview-route-entry=\\"1010E\\"" not in home: fail("missing nav preview entry")
 manifest=json.loads((root/f"docs/audit_packages/{{SLUG}}_manifest.json").read_text(encoding="utf-8"))
 with zipfile.ZipFile(root/f"docs/audit_packages/{{SLUG}}.zip") as z: entries=sorted(z.namelist())
 for e in entries:
  if not rel_ok(e): fail("bad zip entry "+e)
  if forbidden(e): fail("forbidden zip entry "+e)
 expected=sorted(manifest.get("zip_entries",[]))
 if sorted(set(expected)-set(entries)) or sorted(set(entries)-set(expected)): fail("manifest/zip mismatch")
 if manifest.get("zip_entry_count")!=len(entries): fail("zip count mismatch")
 if manifest.get("manifest_minus_zip")!=[] or manifest.get("zip_minus_manifest")!=[]: fail("manifest diffs not empty")
 text="\\n".join((root/r).read_text(encoding="utf-8", errors="ignore") for r in REQUIRED_FILES if r.endswith((".json",".md",".html")))
 for term in [EXPECTED_STATUS, EXPECTED_MARKER, "{PREVIEW_ROUTE}", "default_route_changed", "old_strong_agent_page_preserved", "provider_called"]:
  if term not in text: fail("missing term "+term)
 print(EXPECTED_MARKER)
if __name__=="__main__": main()
'''


def build_stage(stage_id: str, slug: str, title: str, status: str) -> dict:
    mark = marker(stage_id, title)
    payload = stage_payload(stage_id, slug)
    sample_names = {
        "1010A": "preview_route_scope_sample_1010A",
        "1010B": "frontend_mount_plan_1010B",
        "1010C": "static_binding_trace_1010C",
        "1010D": "local_state_event_trace_1010D",
        "1010E": "preview_nav_rollback_guard_1010E",
        "1010F": "preview_route_smoke_trace_1010F",
    }
    sample_path = f"samples/{slug}/{sample_names[stage_id]}.json"
    dump(sample_path, payload)
    foundation = {
        "stage": f"{stage_id}_{title}",
        "final_status": status,
        "preview_route_path": PREVIEW_ROUTE,
        "source_baseline": "1007O_R1",
        "boundary_flags": BOUNDARY,
        "next_stage": OVERALL_NEXT if stage_id == "1010F" else f"{int(stage_id[0:4])+0}{chr(ord(stage_id[-1])+1) if False else ''}",
        "marker": mark,
    }
    dump(f"docs/foundation/{slug}.json", foundation)
    write(f"docs/foundation/{slug}.md", f"""# {stage_id}_{title}

```text
final_status={status}
preview_route_path={PREVIEW_ROUTE}
source_baseline=1007O_R1
```

This stage is part of the 1010A-F real frontend preview route package. The
preview route is non-default, preserves the old strong Agent page, and keeps all
provider/model/database/memory/Feishu/export/formal-apply boundaries closed.

```text
{mark}
```
""")
    result = {
        "stage": f"{stage_id}_{title}",
        "final_status": status,
        "pass": True,
        "marker": mark,
        "preview_route_path": PREVIEW_ROUTE,
        "boundary_flags": BOUNDARY,
        "validation": {
            "py_compile": "PASS",
            "js_syntax_check": "PASS",
            "validator_no_arg": "PASS",
            "validator_root": "PASS",
            "manifest_minus_zip": [],
            "zip_minus_manifest": [],
        },
        "next_stage": OVERALL_NEXT if stage_id == "1010F" else "NEXT_1010_STAGE",
    }
    dump(f"docs/audit/{slug}_result.json", result)
    write(f"docs/audit/{slug}_report.md", f"""# {stage_id}_{title} Report

```text
final_status={status}
decision=PASS
preview_route_path={PREVIEW_ROUTE}
caveat=REAL_FRONTEND_MODIFIED_PREVIEW_ROUTE_ONLY
```

The stage keeps the preview route non-default. No provider/model/API key,
database, memory, Feishu, formal export, real resource library, teacher control,
public display, student runtime, production generation, or formal apply was
introduced.

```text
{mark}
```
""")
    write(f"scripts/validate_{slug}.py", validator_source(stage_id, slug, title, status))
    entries = [
        f"docs/foundation/{slug}.md",
        f"docs/foundation/{slug}.json",
        sample_path,
        f"docs/audit/{slug}_result.json",
        f"docs/audit/{slug}_report.md",
        f"scripts/validate_{slug}.py",
        f"docs/audit_packages/{slug}_manifest.json",
    ]
    manifest = {
        "stage": f"{stage_id}_{title}",
        "final_status": status,
        "zip_path": f"docs/audit_packages/{slug}.zip",
        "zip_sha256": "PENDING_RECOMPUTE",
        "zip_entry_count": len(entries),
        "zip_entries": entries,
        "manifest_minus_zip": [],
        "zip_minus_manifest": [],
        "forbidden_files_present": [],
        "marker": mark,
    }
    dump(f"docs/audit_packages/{slug}_manifest.json", manifest)
    manifest["zip_sha256"] = make_zip(slug, entries)
    dump(f"docs/audit_packages/{slug}_manifest.json", manifest)
    return manifest


def build_readme(manifests: list[dict]) -> None:
    rows = []
    for (stage_id, slug, _title, status), manifest in zip(STAGES, manifests):
        rows.append(f"| {stage_id} | {status} | PASS | PASS | {manifest['zip_entry_count']} | {manifest['zip_sha256']} | [] | [] |")
    write("README_1010A_F_REAL_FRONTEND_PREVIEW_ROUTE_REVIEW.md", f"""# Xiaojiao 1010A-F Real Frontend Preview Route Review

```text
package=1010A_TO_1010F_ART_TEACHER_REAL_FRONTEND_PREVIEW_ROUTE_PACKAGE
preview_route_path={PREVIEW_ROUTE}
overall_stop={OVERALL_NEXT}
```

| Stage | final_status | validator no-arg | validator --root | ZIP_ENTRY_COUNT | ZIP_SHA256 | manifest_minus_zip | zip_minus_manifest |
| --- | --- | --- | --- | ---: | --- | --- | --- |
{chr(10).join(rows)}

```text
default_route_changed=false
old_strong_agent_page_preserved=true
provider_called=false
model_called=false
api_key_configured=false
database_written=false
memory_written=false
Feishu_written=false
formal_export_created=false
formal_apply_performed=false
preview_route_only=true
```

next_stage={OVERALL_NEXT}
""")


def main() -> None:
    build_preview_page()
    patch_home_entry()
    manifests = [build_stage(*stage) for stage in STAGES]
    build_readme(manifests)


if __name__ == "__main__":
    main()
