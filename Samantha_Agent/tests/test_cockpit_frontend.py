from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from app import cockpit
from app import cockpit_document_readers
from app.cockpit_frontend import (
    COCKPIT_HTML,
    INTERIOR_HTML,
    EMAIL_AGENT_HTML,
    EMAIL_ARCHIVE_HTML,
    FRONTEND_JAVASCRIPT_MODULES,
    FRONTEND_ROOT,
    CockpitFrontendError,
    load_frontend_page,
)
from scripts.cockpit_quality_gate import node_binary


RENDERED_PAGES = {
    "interior": INTERIOR_HTML,
    "email_agent": EMAIL_AGENT_HTML,
    "email_archive": EMAIL_ARCHIVE_HTML,
    "cockpit": COCKPIT_HTML,
}


class CockpitFrontendContractTests(unittest.TestCase):
    def test_film_window_fullscreen_fallback_and_lifecycle(self) -> None:
        result = subprocess.run(
            [node_binary(), str(Path(__file__).with_name("camino_film_window.test.cjs"))],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_film_navigation_fills_available_window_and_tracks_header(self) -> None:
        result = subprocess.run(
            [node_binary(), str(Path(__file__).with_name("camino_film_navigation_layout.test.cjs"))],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_film_workspace_has_balanced_markup_and_unique_controls(self) -> None:
        from html.parser import HTMLParser
        source = (FRONTEND_ROOT / "cockpit" / "page.html").read_text()
        fragment = source[source.index('  <div id="caminoFilmModal"'):source.index('  <div id="emailHubModal"')]

        class Structure(HTMLParser):
            def __init__(self):
                super().__init__()
                self.stack, self.controls, self.ids, self.errors = [], [], [], []

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag not in {"input", "img", "source", "br", "hr", "meta", "link"}:
                    self.stack.append(tag)
                if "data-film" in attrs:
                    self.controls.append(attrs["data-film"])
                if "id" in attrs:
                    self.ids.append(attrs["id"])

            def handle_endtag(self, tag):
                if not self.stack or self.stack[-1] != tag:
                    self.errors.append((tag, list(self.stack)))
                elif self.stack:
                    self.stack.pop()

        parsed = Structure()
        parsed.feed(fragment)
        self.assertFalse(parsed.errors)
        self.assertFalse(parsed.stack)
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
        self.assertEqual(len(parsed.controls), len(set(parsed.controls)))

    def test_calendar_delivery_status_rejects_stale_failed_and_closed_responses(self) -> None:
        source = (FRONTEND_ROOT / "cockpit" / "app.js").read_text()
        start = source.index("    async function refreshFamilyCalendarDeliveryStatus()")
        end = source.index("    function editFamilyCalendarPerson(", start)
        verifier_start = source.index("    function isVerifiedScheduledTaskReport(")
        verifier_end = source.index("    function renderScheduledTasks(", verifier_start)
        script = r'''
const assert = require("node:assert/strict");
const vm = require("node:vm");
const source = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
const status = {textContent: ""};
const modal = {classList: {add() {}, remove() {}}};
let fetcher;
let listReads = 0;
const scope = {familyCalendarDeliveryRequest: 0, familyCalendarDeliveryStatus: status,
  renderScheduledTasks: () => {},
  familyCalendarBirthDateInput: {}, familyCalendarModal: modal,
  loadFamilyCalendar: async () => {listReads += 1;},
  fetchJsonWithTimeout: (url, timeout) => {
    assert.equal(url, "/api/family-calendar/delivery-status");
    assert.equal(timeout, 15000);
    return fetcher();
  }};
vm.createContext(scope);
vm.runInContext(source + ";globalThis.api = {refreshFamilyCalendarDeliveryStatus, openFamilyCalendarModal, closeFamilyCalendarModal};", scope);
const active = {ok:true, state:"active", message:"Automatika zapnutá", checked_at:"2026-10-17T12:00:00Z"};
const disabled = {...active, state:"disabled", message:"Automatika vypnutá"};
(async () => {
  fetcher = async () => active;
  await scope.api.openFamilyCalendarModal();
  assert.equal(listReads, 1);
  assert.match(status.textContent, /zapnutá.*Ověřeno/);
  fetcher = async () => {throw new Error("offline");};
  await scope.api.refreshFamilyCalendarDeliveryStatus();
  assert.match(status.textContent, /nepodařilo ověřit/);
  assert.doesNotMatch(status.textContent, /zapnutá|vypnutá/);
  fetcher = async () => disabled;
  await scope.api.refreshFamilyCalendarDeliveryStatus();
  assert.match(status.textContent, /vypnutá/);
  fetcher = async () => ({...active, ok:false, state:"unavailable", sms:{status:"disabled"}});
  await scope.api.refreshFamilyCalendarDeliveryStatus();
  assert.match(status.textContent, /e-mailového.*nepodařilo ověřit.*SMS: připravené, zatím vypnuté/);
  fetcher = async () => ({...active, sms:{status:"active",attention_count:1}});
  await scope.api.refreshFamilyCalendarDeliveryStatus();
  assert.match(status.textContent, /SMS: zapnuté.*nepodařilo ověřit/);
  assert.doesNotMatch(status.textContent, /vyžadují kontrolu/);
  fetcher = async () => ({...active, sms:{status:"active",attention_count:1},
    sms_monitor:{ok:true,read_only:true,transport_called:false,writes_performed:false,
      checked_at:active.checked_at,active_problem_count:1,message:"Aktuální problém SMS."}});
  await scope.api.refreshFamilyCalendarDeliveryStatus();
  assert.match(status.textContent, /SMS: zapnuté.*vyžadují kontrolu/);
  fetcher = async () => ({...active, checked_at:"unknown"});
  await scope.api.refreshFamilyCalendarDeliveryStatus();
  assert.match(status.textContent, /nepodařilo ověřit/);
  const pending = [];
  fetcher = () => new Promise(resolve => pending.push(resolve));
  const old = scope.api.refreshFamilyCalendarDeliveryStatus();
  const current = scope.api.refreshFamilyCalendarDeliveryStatus();
  pending[1](active); await current;
  pending[0](disabled); await old;
  assert.match(status.textContent, /zapnutá/);
  const closing = scope.api.refreshFamilyCalendarDeliveryStatus();
  scope.api.closeFamilyCalendarModal();
  const closedText = status.textContent;
  pending[2](active); await closing;
  assert.equal(status.textContent, closedText);
})().catch(error => {console.error(error);process.exitCode=1;});
'''
        with tempfile.TemporaryDirectory() as directory:
            script_path = Path(directory) / "calendar_status_test.cjs"
            script_path.write_text(script)
            result = subprocess.run([node_binary(), str(script_path)],
                                    input=json.dumps(source[verifier_start:verifier_end] + source[start:end]),
                                    text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_dashboard_status_separates_work_from_operational_problems(self) -> None:
        result = subprocess.run(
            [node_binary(), str(Path(__file__).with_name("dashboard_status_frontend.test.cjs"))],
            cwd=FRONTEND_ROOT.parent.parent, capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_dialog_navigation_behavior(self) -> None:
        result = subprocess.run(
            [node_binary(), str(Path(__file__).with_name("cockpit_navigation_frontend.test.cjs"))],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_web_apps_use_native_navigation_with_popup_fallback(self) -> None:
        result = subprocess.run(
            [node_binary(), '--test', str(Path(__file__).with_name('cockpit_web_apps_navigation.test.cjs'))],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cockpit_static_element_bindings_have_elements(self) -> None:
        import re
        page = (FRONTEND_ROOT / "cockpit" / "page.html").read_text(encoding="utf-8")
        source = (FRONTEND_ROOT / "cockpit" / "app.js").read_text(encoding="utf-8")
        elements = set(re.findall(r'id="([^"]+)"', page))
        bindings = set(re.findall(r'const \w+ = document.getElementById\("([^"]+)"\)', source))
        self.assertFalse(bindings - elements, sorted(bindings - elements))

    def test_document_reader_pages_use_the_extracted_renderers(self) -> None:
        self.assertIs(cockpit.document_reader_page_html, cockpit_document_readers.document_reader_page_html)
        self.assertIs(cockpit.purchase_reader_page_html, cockpit_document_readers.purchase_reader_page_html)
        source = Path(cockpit.__file__).read_text(encoding="utf-8")
        self.assertNotIn("def document_reader_page_html(", source)
        self.assertNotIn("def purchase_reader_page_html(", source)

    def test_document_reader_frontend_behavior(self) -> None:
        pages = {
            "document": cockpit_document_readers.document_reader_page_html(
                "docref-fixture", "Fixture document", can_trash=True,
            ),
            "purchase": cockpit_document_readers.purchase_reader_page_html("purref-fixture", "Fixture purchase"),
        }
        result = subprocess.run(
            [node_binary(), str(Path(__file__).with_name("document_reader_frontend.test.cjs"))],
            input=json.dumps(pages), capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_asset_layout_and_composition(self) -> None:
        for page_id, rendered in RENDERED_PAGES.items():
            with self.subTest(page_id=page_id):
                page_dir = FRONTEND_ROOT / page_id
                template = (page_dir / "page.html").read_text(encoding="utf-8")
                styles = (page_dir / "styles.css").read_text(encoding="utf-8")
                javascript = (page_dir / "app.js").read_text(encoding="utf-8")
                modules = [
                    (page_dir / module_name).read_text(encoding="utf-8")
                    for module_name in FRONTEND_JAVASCRIPT_MODULES.get(page_id, ())
                ]

                self.assertEqual(template.count("{{SAMANTHA_CSS}}"), 1)
                self.assertEqual(template.count("{{SAMANTHA_JAVASCRIPT}}"), 1)
                self.assertNotIn("{{SAMANTHA_CSS}}", styles)
                self.assertNotIn("{{SAMANTHA_JAVASCRIPT}}", styles)
                self.assertNotIn("{{SAMANTHA_CSS}}", javascript)
                self.assertNotIn("{{SAMANTHA_JAVASCRIPT}}", javascript)
                for module in modules:
                    self.assertNotIn("{{SAMANTHA_CSS}}", module)
                    self.assertNotIn("{{SAMANTHA_JAVASCRIPT}}", module)
                self.assertIn(styles, rendered)
                self.assertIn(javascript, rendered)
                self.assertNotIn("{{SAMANTHA_CSS}}", rendered)
                self.assertNotIn("{{SAMANTHA_JAVASCRIPT}}", rendered)
                for module in modules:
                    self.assertIn(module, rendered)
                self.assertEqual(load_frontend_page(page_id), rendered)

    def test_cockpit_uses_frontend_loader_instead_of_embedded_pages(self) -> None:
        source = Path(cockpit.__file__).read_text(encoding="utf-8")

        self.assertIn("from app.cockpit_frontend import (", source)
        self.assertNotIn('EMAIL_ARCHIVE_HTML = """', source)
        self.assertNotIn("EMAIL_PROCESSING_HTML", source)
        with self.assertRaises(CockpitFrontendError):
            load_frontend_page("email_processing")
        self.assertNotIn('COCKPIT_HTML = """', source)

    def test_cockpit_frontend_separates_live_todos_from_memory_suggestions(self) -> None:
        for expected in (
            "Co teď?",
            "decisionCockpitStatus",
            "decisionCockpitList",
            "Návrhy z projektové paměti",
            "decisionCockpitSuggestionStatus",
            "decisionCockpitSuggestionList",
            "/api/decision-status",
            "items.slice(0, 3)",
            "decision.memory_suggestions",
            "Zdroj:",
            "Úplný katalog provozních položek",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, COCKPIT_HTML)

    def test_document_review_opens_exact_item_in_same_origin_scandocu(self) -> None:
        source = COCKPIT_HTML
        page = (FRONTEND_ROOT / "cockpit" / "page.html").read_text(encoding="utf-8")

        self.assertIn('action === "open_document_review"', source)
        self.assertIn('showMessage("Vyber dokument; celý se otevře se všemi možnostmi ve ScanDocu.")', source)
        self.assertIn('action === "open_document_review"', source)
        self.assertNotIn("dashboardReviewBtn", source)
        self.assertIn('scanDocuReviewBtn.addEventListener("click", () => openScanDocu({mode: "review", button: scanDocuReviewBtn}))', source)
        self.assertIn("await loadDocumentReviewReport()", source)
        self.assertIn("openScanDocuReview", source)
        self.assertIn('openBtn.textContent = "Vyřešit ve ScanDocu"', source)
        self.assertIn('body: JSON.stringify({mode, document_ref: documentRef})', source)
        self.assertNotIn("acceptDocumentReviewMetadataSuggestion", source)
        self.assertNotIn("updateDocumentReviewMetadata", source)
        self.assertNotIn('openBtn.textContent = "Doplnit metadata"', source)
        self.assertNotIn('openBtn.textContent = "Otevřít / číst"', source)
        self.assertEqual(page.count("<h3>Dokumenty k vyřešení</h3>"), 1)
        self.assertNotIn("Uložené dokumenty k revizi", page)
        self.assertNotIn("<h3>Dokumenty k revizi</h3>", page)
        self.assertNotIn("<h3>Klasifikace</h3>", page)
        self.assertNotIn('`${data.url}/?mode=review`', source)

    def test_document_review_module_contracts(self) -> None:
        source = (FRONTEND_ROOT / "cockpit" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("function renderDocumentReviewReport(", source)
        self.assertLess(
            COCKPIT_HTML.index("function createDocumentReviewFrontend"),
            COCKPIT_HTML.index("window.SamanthaDocumentReview.create"),
        )
        result = subprocess.run(
            [node_binary(), "--test", str(Path(__file__).with_name("document_review_frontend.test.cjs"))],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_document_search_module_contracts(self) -> None:
        source = (FRONTEND_ROOT / "cockpit" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("function searchDocuments(", source)
        self.assertNotIn("function renderDocumentSearchResults(", source)
        self.assertLess(
            COCKPIT_HTML.index("function createDocumentSearchFrontend"),
            COCKPIT_HTML.index("window.SamanthaDocumentSearch.create"),
        )
        result = subprocess.run(
            [node_binary(), "--test", str(Path(__file__).with_name("document_search_frontend.test.cjs"))],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_health_recovery_autosave_is_an_extracted_frontend_module(self) -> None:
        page_dir = FRONTEND_ROOT / "cockpit"
        app_source = (page_dir / "app.js").read_text(encoding="utf-8")
        module_source = (page_dir / "health_recovery_autosave.js").read_text(encoding="utf-8")

        self.assertEqual(
            FRONTEND_JAVASCRIPT_MODULES["cockpit"],
            ("../shared/calendar_delete.js", "../shared/calendar_actions.js", "../shared/document_lifecycle.js", "calendar_agenda.js", "navigation.js", "health_recovery_autosave.js", "agent_supervisor.js", "housekeeping.js", "codex_sessions.js", "library_photos.js", "library_reader.js", "library_travel.js", "book_facets.js", "book_quick_add.js", "document_review.js",
                "document_scan.js", "document_search.js", "film_feedback.js", "film_editor.js", "film_library.js", "science_news.js"),
        )
        self.assertIn("createHealthRecoveryAutosaveFrontend", module_source)
        self.assertIn("async function runFrontendHealthCheck()", module_source)
        self.assertIn("async function openRecoveryModal()", module_source)
        self.assertIn("async function previewAutosaveCleanup(button)", module_source)
        self.assertIn("async function applyAutosaveCleanup()", module_source)
        self.assertIn('confirmation_text: "SMAZAT STARE AUTOSAVE"', module_source)
        self.assertNotIn("async function runFrontendHealthCheck()", app_source)
        self.assertNotIn("async function openRecoveryModal()", app_source)
        self.assertNotIn("function formatAutosaveCleanupPlan(data)", app_source)
        self.assertIn("window.SamanthaHealthRecoveryAutosave.create", app_source)
        self.assertLess(
            COCKPIT_HTML.index("createHealthRecoveryAutosaveFrontend"),
            COCKPIT_HTML.index("window.SamanthaHealthRecoveryAutosave.create"),
        )

    def test_autosave_state_is_red_when_stopped_even_without_cleanup_candidates(self) -> None:
        module_path = FRONTEND_ROOT / "cockpit" / "health_recovery_autosave.js"
        script = f"""
global.window = {{}};
require({json.dumps(str(module_path))});
const state = {{textContent: "", className: ""}};
const detail = {{textContent: ""}};
const retention = {{textContent: ""}};
const panel = {{open: false}};
const signals = [];
const requests = [];
let fail = false;
const api = window.SamanthaHealthRecoveryAutosave.create({{
  elements: {{autosaveState: state, autosaveDetail: detail, autosaveRetention: retention, servicePanel: panel}},
  setDashboardStatusSignal: (...args) => signals.push(args),
  postJson: async (url, payload) => {{
    requests.push({{url, payload}});
    if (fail) throw new Error("offline");
    return {{ok: true, plan: {{delete_count: 0}}, runtime: {{watcher_count: 1, latest_age_minutes: 0,
      latest_modified_at: "2026-10-16T18:00:00Z", automatic_cleanup: false, service_configured: true, disk_state: "ok"}}}};
  }},
}});
api.renderAutosaveState({{plan: {{delete_count: 0}}, runtime: {{watcher_count: 0, latest_age_minutes: 0}}}});
if (!state.textContent.includes("NEBĚŽÍ") || !state.className.includes("bad")) throw new Error("stopped autosave hidden by zero cleanup");
api.renderAutosaveState({{runtime: {{watcher_count: 1, latest_age_minutes: 61}}}});
if (!state.className.includes("bad")) throw new Error("stale autosave accepted");
api.renderAutosaveState({{runtime: {{watcher_count: 1, latest_age_minutes: 0, last_error: "OSError"}}}});
if (!state.textContent.includes("selhal")) throw new Error("failed save accepted");
(async () => {{
  await api.refreshAutosaveStatus();
  if (!state.textContent.includes("běží") || !state.className.includes("ok")) throw new Error("fresh save missing");
  if (!retention.textContent.includes("automaticky nemažou")) throw new Error("wrong retention explanation");
  if (panel.open || requests[0].payload.apply !== false) throw new Error("background check changed user state");
  fail = true;
  await api.refreshAutosaveStatus();
  if (!state.textContent.includes("nelze ověřit") || signals.at(-1)[1] !== "bad") throw new Error("offline accepted");
}})().catch(error => {{console.error(error);process.exitCode=1;}});
"""
        result = subprocess.run([node_binary(), "-"], input=script, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_health_recovery_autosave_module_runs_preview_through_injected_api(self) -> None:
        module_path = FRONTEND_ROOT / "cockpit" / "health_recovery_autosave.js"
        script = f"""
global.window = {{setTimeout, clearTimeout, confirm: () => false}};
global.document = {{createElement: () => ({{}})}};
global.performance = {{now: () => 0}};
require({json.dumps(str(module_path))});

const previewButton = {{disabled: false}};
const applyButton = {{disabled: true}};
const status = {{textContent: ""}};
const output = {{textContent: ""}};
const servicePanel = {{open: false}};
const calls = [];
const messages = [];
const errors = [];
const api = window.SamanthaHealthRecoveryAutosave.create({{
  elements: {{
    autosaveCleanupApplyBtn: applyButton,
    autosaveCleanupOutput: output,
    autosaveCleanupPreviewBtn: previewButton,
    autosaveCleanupStatus: status,
    servicePanel,
  }},
  postJson: async (url, payload) => {{
    calls.push({{url, payload}});
    return {{
      message: "Dry-run hotov.",
      plan: {{delete_count: 2, logical_gib: 1.25, allocated_gib: 0.75, keep_latest_snapshots: 12}},
      runtime: {{watcher_count: 1, disk_free_gib: 40, disk_state: "ok"}},
      disk_measurement: {{free_change_gib: null}},
    }};
  }},
  recordFrontendError: (error) => errors.push(String(error)),
  showMessage: (message) => messages.push(message),
}});

(async () => {{
  await api.previewAutosaveCleanup(previewButton);
  if (calls.length !== 1 || calls[0].url !== "/api/session-autosave/cleanup") throw new Error("wrong endpoint");
  if (calls[0].payload.apply !== false || calls[0].payload.keep_latest_snapshots !== 12) throw new Error("wrong preview payload");
  if (previewButton.disabled || applyButton.disabled) throw new Error("wrong button state");
  if (!servicePanel.open || status.textContent !== "Dry-run hotov.") throw new Error("wrong panel state");
  if (!output.textContent.includes("Logická velikost kandidátů: 1.250 GiB")) throw new Error("missing logical metric");
  if (!output.textContent.includes("Fyzicky alokované bloky kandidátů: 0.750 GiB")) throw new Error("missing allocated metric");
  if (!output.textContent.includes("Skutečná změna volného místa: změří se až po potvrzeném úklidu")) throw new Error("missing measured delta");
  if (errors.length || messages[0] !== "Dry-run hotov.") throw new Error("unexpected result");
  process.stdout.write("OK");
}})().catch((error) => {{ console.error(error); process.exitCode = 1; }});
"""
        completed = subprocess.run(
            [node_binary(), "-"],
            input=script,
            text=True,
            capture_output=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(completed.stdout, "OK")

    def test_email_archive_frontend_is_a_human_readable_mailbox(self) -> None:
        for expected in (
            "Archivované",
            "S přílohami",
            "messageBackBtn",
            "body_text",
            "Otevřít přílohu",
            "Otevřít celé PDF",
            "AI přečíst e-mail",
            "/api/email-archive/ai-metadata",
            "Nic nebylo uloženo ani změněno",
            'aria-label="Rolovatelný výsledek AI"',
            "overflow-y: auto",
            "-webkit-overflow-scrolling: touch",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, EMAIL_ARCHIVE_HTML)

        for technical_label in ("Archive ID:", "UID:", "Metadata příloh", "Složka:"):
            with self.subTest(technical_label=technical_label):
                self.assertNotIn(technical_label, EMAIL_ARCHIVE_HTML)


class CockpitFrontendFailureTests(unittest.TestCase):
    def test_unknown_page_is_rejected(self) -> None:
        with self.assertRaises(CockpitFrontendError):
            load_frontend_page("unknown")

    def test_missing_asset_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            page_dir = root / "cockpit"
            page_dir.mkdir()
            (page_dir / "page.html").write_text(
                "{{SAMANTHA_CSS}}{{SAMANTHA_JAVASCRIPT}}",
                encoding="utf-8",
            )
            (page_dir / "styles.css").write_text("", encoding="utf-8")

            with self.assertRaises(CockpitFrontendError):
                load_frontend_page("cockpit", frontend_root=root)

    def test_malformed_template_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            page_dir = root / "cockpit"
            page_dir.mkdir()
            (page_dir / "page.html").write_text(
                "{{SAMANTHA_CSS}}{{SAMANTHA_CSS}}{{SAMANTHA_JAVASCRIPT}}",
                encoding="utf-8",
            )
            (page_dir / "styles.css").write_text("", encoding="utf-8")
            (page_dir / "health_recovery_autosave.js").write_text("", encoding="utf-8")
            (page_dir / "app.js").write_text("", encoding="utf-8")

            with self.assertRaises(CockpitFrontendError):
                load_frontend_page("cockpit", frontend_root=root)


if __name__ == "__main__":
    unittest.main()
