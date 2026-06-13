import argparse, json, re, sys, zipfile
from pathlib import Path
SLUG="xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F"
EXPECTED_STATUS="XIAOJIAO_REAL_FRONTEND_PREVIEW_ROUTE_SMOKE_AND_REVIEW_PACKAGE_PASS"
EXPECTED_MARKER="ALL_1010F_REAL_FRONTEND_PREVIEW_ROUTE_SMOKE_AND_REVIEW_PACKAGE_CHECKS_OK"
REQUIRED_FILES=["docs/foundation/xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F.md", "docs/foundation/xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F.json", "samples/xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F/preview_route_smoke_trace_1010F.json", "docs/audit/xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F_result.json", "docs/audit/xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F_report.md", "scripts/validate_xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F.py", "docs/audit_packages/xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F_manifest.json", "docs/audit_packages/xiaojiao_real_frontend_preview_route_smoke_and_review_package_1010F.zip"]
EXTRA_FILES=["frontend/xiaojiao-preview.html", "frontend/home.html"]
FALSE_FLAGS=["provider_called","model_called","api_key_configured","real_database_written","database_written","real_memory_written","memory_written","Feishu_written","formal_export_created","production_dependency_installed","real_resource_library_connected","teacher_control_runtime_entered","public_display_runtime_entered","student_side_runtime_entered","production_generation_performed","formal_writeback_performed","formal_apply_performed","auto_teacher_approval_performed","default_route_changed"]
FORBIDDEN=[".env","token","secret","key","node_modules","__pycache__",".db",".sqlite","dist","build","coverage",".DS_Store"]
def fail(m): print("VALIDATION_FAILED: "+m); sys.exit(1)
def rel_ok(p): return not (p.startswith("/") or p.startswith("\\") or (len(p)>1 and p[1]==":")) and "\\" not in p
def forbidden(p): return any(x.lower() in p.lower() for x in FORBIDDEN)
def js_syntax_ok(html, root):
 import subprocess
 scripts=re.findall(r"<script>([\s\S]*?)</script>", html)
 if not scripts: fail("missing inline script")
 tmp=root/"docs/audit/.tmp_1010_preview.js"
 tmp.write_text("\n;\n".join(scripts), encoding="utf-8")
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
 result=json.loads((root/f"docs/audit/{SLUG}_result.json").read_text(encoding="utf-8"))
 if result.get("final_status")!=EXPECTED_STATUS or result.get("pass") is not True: fail("bad result")
 if result.get("marker")!=EXPECTED_MARKER: fail("bad marker")
 flags=result.get("boundary_flags",{})
 for f in FALSE_FLAGS:
  if flags.get(f) is not False: fail("unsafe boundary flag "+f)
 if flags.get("preview_route_only") is not True: fail("preview_route_only must be true")
 if flags.get("teacher_review_required") is not True: fail("teacher_review_required must be true")
 html=(root/"frontend/xiaojiao-preview.html").read_text(encoding="utf-8", errors="ignore")
 js_syntax_ok(html, root)
 for term in ["data-preview-route=\"xiaojiao-preview\"", "XIAOJIAO_PREVIEW_ROUTE_1010", "localStorage.setItem", "teacher_review_required", "formal_apply_performed: false", "对小教说一句", "进入确认", "顺手记一笔"]:
  if term not in html: fail("preview missing term "+term)
 home=(root/"frontend/home.html").read_text(encoding="utf-8", errors="ignore")
 if "xiaojiao-preview.html" not in home or "data-preview-route-entry=\"1010E\"" not in home: fail("missing nav preview entry")
 manifest=json.loads((root/f"docs/audit_packages/{SLUG}_manifest.json").read_text(encoding="utf-8"))
 with zipfile.ZipFile(root/f"docs/audit_packages/{SLUG}.zip") as z: entries=sorted(z.namelist())
 for e in entries:
  if not rel_ok(e): fail("bad zip entry "+e)
  if forbidden(e): fail("forbidden zip entry "+e)
 expected=sorted(manifest.get("zip_entries",[]))
 if sorted(set(expected)-set(entries)) or sorted(set(entries)-set(expected)): fail("manifest/zip mismatch")
 if manifest.get("zip_entry_count")!=len(entries): fail("zip count mismatch")
 if manifest.get("manifest_minus_zip")!=[] or manifest.get("zip_minus_manifest")!=[]: fail("manifest diffs not empty")
 text="\n".join((root/r).read_text(encoding="utf-8", errors="ignore") for r in REQUIRED_FILES if r.endswith((".json",".md",".html")))
 for term in [EXPECTED_STATUS, EXPECTED_MARKER, "frontend/xiaojiao-preview.html", "default_route_changed", "old_strong_agent_page_preserved", "provider_called"]:
  if term not in text: fail("missing term "+term)
 print(EXPECTED_MARKER)
if __name__=="__main__": main()
