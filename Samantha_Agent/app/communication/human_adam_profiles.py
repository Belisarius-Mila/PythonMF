"""Fail-closed work-profile routing for the Human–Adam interface."""

from __future__ import annotations

import atexit
import hashlib
from dataclasses import asdict
import json
import re
import subprocess
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterator

from app.capabilities import RiskLevel, all_capabilities
from app.codex_appserver import AppServerError
from app.communication.human_adam_file_access import interactive_file_access
from app.communication.human_adam_project_workspaces import ProjectWorkspaceRegistry
from app.communication.development_semaphore import (
    TERMINAL_OWNER_ID,
    DevelopmentSemaphore,
)
from app.communication.deferred_integration import (
    DELIVERY_UNKNOWN,
    DEFERRED_INTEGRATION_CONFIRMATION,
    IN_PROGRESS,
    OWNED_WIP_MISSING_METADATA,
    OWNED_WIP_RECOVERY_CONFIRMATION,
    READY_FOR_CONFIRMED_INTEGRATION,
    DeferredIntegrationError,
    DeferredIntegrationStore,
)
from app.communication.checkpoint_quality_gate import HumanAdamGateError, run_checkpoint_quality_gate
from app.communication.human_adam_service import (
    DEVELOPMENT_CONTROL_DEVELOPER_INSTRUCTIONS,
    HUMAN_ADAM_DEVELOPER_INSTRUCTIONS,
    HumanAdamService,
)
from app.communication.human_adam_images import import_completed_generated_images
from app.communication.human_adam_completion_status import (
    CHECKPOINT_COMPLETED,
    CHECKPOINT_FAILED,
    DELIVERY_UNCERTAIN as COMPLETION_DELIVERY_UNCERTAIN,
    INTEGRATION_DEFERRED as COMPLETION_INTEGRATION_DEFERRED,
    NO_CHANGES_COMPLETED,
    RECEIPT_ACCEPTED,
    RECEIPT_INVALID,
    RECEIPT_MISSING,
    TURN_FAILED,
    HumanAdamCompletionStatusError,
    HumanAdamCompletionStatusStore,
    completion_status_model_block,
    public_completion_status,
)
from app.communication.human_adam_completion_job import (
    ACTIVE_STATES as ACTIVE_COMPLETION_JOB_STATES,
    COMPLETED as COMPLETION_JOB_COMPLETED,
    FAILED as COMPLETION_JOB_FAILED,
    RETRY_WAITING,
    RUNNING as COMPLETION_JOB_RUNNING,
    HumanAdamCompletionJob,
    HumanAdamCompletionJobError,
    HumanAdamCompletionJobStore,
    completion_idempotency_key,
    workspace_fingerprint,
)
from app.communication.human_adam_workspace import (
    HUMAN_ADAM_SANDBOX_POLICY,
    HUMAN_ADAM_WORKSPACE_DEVELOPER_INSTRUCTIONS,
    HumanAdamWorkspaceManager,
)
from app.communication.human_adam_workstream_backends import (
    CompatibilityWorkstreamAdapter,
    WorkstreamBackendRegistry,
)
from app.communication.human_adam_workstream_binding import (
    CanonicalWorkstreamBinding,
    canonical_workstream_binding,
)
from app.communication.human_adam_workstream_catalog import (
    WORKSTREAM_CATALOG,
    CanonicalWorkstream,
    CanonicalWorkstreamCapabilities,
)
from app.communication.janicka_r2_backend import (
    JANICKA_R2_WORKSTREAM_ID,
    JanickaR2Backend,
)
from app.communication.human_adam_workstream_memory import WorkstreamMemoryRegistry
from app.communication.legacy_tvbcp_migration import (
    private_context_developer_instructions,
)
from app.communication.human_adam_workstream_selection import GroupedWorkstreamSelection
from app.communication.human_adam_workstream_threads import WorkstreamThreadRegistry
from app.communication.human_adam_turn_completion import (
    COMPLETION_MARKER_END,
    COMPLETION_MARKER_START,
    ParsedTurnCompletion,
    TurnCompletionMetadata,
    automatic_completion_instruction,
    parse_turn_completion,
)
from app.communication.human_adam_operations import (
    MMTX_PAGES_DEPLOY,
    HumanAdamOperationError,
    HumanAdamOperationRequest,
    ParsedHumanAdamOperation,
    automatic_operation_instruction,
    execute_human_adam_operation,
    explicit_publish_and_deploy_command,
    parse_human_adam_operation,
)
from app.communication.github_batch import (
    GITHUB_BATCH_CONFIRMATION,
    audit_github_batch as audit_daily_github_batch,
    push_github_batch as push_daily_github_batch,
)
from app.communication.mmtx_pages_deploy import publish_mmtx_pages_current_main
from app.communication.local_runtime import LocalAppServerProcessController
from app.communication.main_remote_sync import (
    apply_main_remote_sync as apply_clean_main_remote_sync,
    audit_main_remote_sync as audit_clean_main_remote_sync,
)
from app.communication.session_hub import (
    CanonicalSessionHub,
    SessionBusyError,
    SessionDeliveryUnknownError,
    SessionHubError,
)
from app.communication.simple_main_checkpoint import (
    SimpleMainCheckpointRequest,
    complete_simple_main_checkpoint,
)
from app.communication.simple_main_deploy import (
    DEFAULT_SIMPLE_MAIN_DEPLOYMENT_RECEIPT,
    SimpleMainDeploymentRequest,
    audit_simple_main_deployment as audit_clean_main_deployment,
    load_completed_simple_main_deployment,
    load_recent_simple_main_deployment,
    load_simple_main_deployment_receipt,
    prepare_simple_main_deployment as prepare_clean_main_deployment,
    verify_simple_main_deployment as verify_clean_main_deployment,
)
from app.communication.trusted_external_generation import (
    GRANT_CONFIRMATION_TEXT,
    REVOKE_CONFIRMATION_TEXT,
    TrustedExternalGenerationConsentStore,
)
from app.communication.workstream_live_status import (
    build_workstream_live_status,
    workstream_live_status_model_block,
)
from app.communication.human_adam_work_state import build_human_adam_work_state
from app.file_persistence import atomic_write_json
from app.project_continuity import ProjectContinuityError, ProjectContinuityService


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PRIVATE_COMMUNICATION_ROOT = PROJECT_ROOT / "data" / "private" / "communication"
PRIVATE_PROFILE_ROOT = PROJECT_ROOT / "data" / "private" / "human_adam_profiles"
PRIVATE_WORKSTREAM_THREAD_ROOT = PRIVATE_COMMUNICATION_ROOT / "workstreams"
DEFAULT_PROFILE_STATE_PATH = PRIVATE_COMMUNICATION_ROOT / "human_adam_active_profile.json"
DEFAULT_DEVELOPMENT_SEMAPHORE_PATH = PRIVATE_COMMUNICATION_ROOT / "development_semaphore.json"
DEFAULT_HUMAN_SESSION_PATH = PRIVATE_COMMUNICATION_ROOT / "canonical_session.json"
DEFAULT_COMPLETION_STATUS_PATH = (
    PRIVATE_COMMUNICATION_ROOT / "human_adam_completion_status.json"
)
DEFAULT_COMPLETION_JOB_PATH = (
    PRIVATE_COMMUNICATION_ROOT / "human_adam_completion_job.json"
)
KNIHOVNA_PROFILE_ROOT = PRIVATE_PROFILE_ROOT / "knihovna"
KNIHOVNA_TVBCP_RELATIVE_PATH = Path("memory/tvbcp/knihovna_cockpit.txt")
HUMAN_ADAM_WORKSTREAM_ID = "layer-human-adam-development"
KNIHOVNA_WORKSTREAM_ID = "project-knowledge-library"
PROFILE_ID_RE = re.compile(r"[a-z][a-z0-9_-]{1,31}")
LEGACY_PROFILE_STATE_SCHEMA = 1
WORKSTREAM_STATE_SCHEMA = 2


def _catalog_workstream(workstream_id: str) -> CanonicalWorkstream:
    clean_id = str(workstream_id or "").strip().casefold()
    record = next(
        (item for item in WORKSTREAM_CATALOG if item.workstream_id == clean_id),
        None,
    )
    if record is None:
        raise ValueError("Pracovní proud nemá kanonickou capability konfiguraci.")
    record.capabilities.validate()
    return record


def private_archive_root(
    capabilities: CanonicalWorkstreamCapabilities,
    *,
    project_root: Path = PROJECT_ROOT,
) -> Path | None:
    capabilities.validate()
    if not capabilities.private_archive_enabled:
        return None
    root = (Path(project_root).resolve() / capabilities.private_archive_root).resolve()
    private_root = (Path(project_root).resolve() / "data" / "private").resolve()
    if root == private_root or private_root not in root.parents:
        raise ValueError("Private archive capability míří mimo povolený private root.")
    return root


def owned_private_root(
    capabilities: CanonicalWorkstreamCapabilities,
    *,
    project_root: Path = PROJECT_ROOT,
) -> Path | None:
    capabilities.validate()
    if not capabilities.owned_private_root:
        return None
    root = (Path(project_root).resolve() / capabilities.owned_private_root).resolve()
    private_root = (Path(project_root).resolve() / "data" / "private").resolve()
    if root == private_root or private_root not in root.parents:
        raise ValueError("Owned private capability míří mimo povolený private root.")
    return root


def workstream_sandbox_policy(
    capabilities: CanonicalWorkstreamCapabilities,
    *,
    project_root: Path = PROJECT_ROOT,
) -> dict[str, Any]:
    archive_root = private_archive_root(capabilities, project_root=project_root)
    owned_root = owned_private_root(capabilities, project_root=project_root)
    canonical_private_root = (
        Path(project_root).resolve() / "data" / "private"
    ).resolve()
    if archive_root is not None:
        writable_roots = [str(archive_root)]
    elif owned_root is not None:
        writable_roots = [str(owned_root)]
    elif capabilities.source_data_read_only:
        writable_roots = []
    else:
        writable_roots = [str(canonical_private_root)]
    policy = {
        **HUMAN_ADAM_SANDBOX_POLICY,
        "networkAccess": capabilities.network_read_only_research,
        "writableRoots": writable_roots + list(map(str, interactive_file_access(
            Path(project_root).resolve(), writable=not capabilities.source_data_read_only
        ).write_roots)),
    }
    return policy


def workstream_private_capability_backend(
    record: CanonicalWorkstream,
    *,
    project_root: Path,
    canonical_private_root: Path,
) -> object | None:
    root = owned_private_root(
        record.capabilities,
        project_root=project_root,
    )
    if root is None:
        return None
    if record.workstream_id != JANICKA_R2_WORKSTREAM_ID:
        raise AppServerError(
            "Vlastněný private backend není pro pracovní proud registrovaný."
        )
    return JanickaR2Backend.bind(
        canonical_private_root=canonical_private_root,
        document_root=root,
    )


def private_archive_developer_instructions(
    capabilities: CanonicalWorkstreamCapabilities,
    *,
    project_root: Path = PROJECT_ROOT,
) -> str:
    root = private_archive_root(capabilities, project_root=project_root)
    if root is None:
        return ""
    return (
        " Tento pracovní proud ma uzkou vyjimku z obecneho zakazu prace mimo "
        "izolovany workspace: deklarovany zivy archiv je "
        f"{root}. Tento koren smi byt primo cten pro diagnostiku a na Miluv jasny "
        "pokyn smi byt pres API app.article_archive upravena jedna konkretni karta. "
        "Pro bezne cteni a jednu nedestruktivni upravu nazvu, textu, kategorie, tagu "
        "nebo zdrojovych poznamek nevyzaduj dalsi potvrzeni a nepouzivej tlacitko "
        "Zahajit vyvoj. Hodnota writable v DEVELOPMENT_CONTROL se tyka kodu, "
        "izolovaneho workspace a Gitu; vyjimku z ni tvori pouze explicitni "
        "private_archive_access ve stejnem bloku. Jedna logicka karta muze zahrnovat "
        "jeji text, metadata a registr. Vice karet nebo mechanicka zmena celeho vyberu "
        "je hromadna zmena. Mazani nebo odebirani, hromadna zmena, odeslani ven a "
        "systemovy zasah vyzaduji samostatne Milovo potvrzeni; pouzij existujici "
        "presnou potvrzovaci branu prislusneho API. Nikdy tyto operace neobchazej "
        "primym zapisem nebo obecnym shellovym prikazem. Mimo deklarovany koren "
        "je dalsi zapis mozny jen podle local_file_access; sit se ridi samostatnou capability "
        "pracovniho proudu a Git, "
        "checkpoint, commit, push i nasazeni dale obsluhuje pouze Cockpit. Pri cteni "
        "nebo uprave nevypisuj do terminalu cely soukromy fulltext; vrat jen redigovany "
        "technicky vysledek."
    )


def network_read_only_developer_instructions(
    capabilities: CanonicalWorkstreamCapabilities,
) -> str:
    capabilities.validate()
    if not capabilities.network_read_only_research:
        return " Sit zustava zakazana."
    return (
        " Sit je povolena pouze pro read-only vyzkum verejnych zdroju: webove "
        "hledani, verejnou dokumentaci a diagnosticke HTTPS GET nebo HEAD dotazy "
        "na katalogy a API. Nepouzivej POST, PUT, PATCH ani DELETE, neodesilej "
        "formulare, e-maily, webhooky, soubory ani jina data ven a neprihlasuj se "
        "k externim sluzbam. Neprovadej pres sit Git operace, push ani nasazeni. "
        "Soukrome ISBN nebo jiny soukromy identifikator pouzij v dotazu jen na "
        "Miluv vyslovny pokyn. Pokud zdroj vyzaduje API klic, ucet, souhlas s "
        "podminkami nebo externi zapis, pouze to oznam a akci neprovadej. Sitove "
        "opravneni nikdy nerozsiruje DEVELOPMENT_CONTROL ani zapisova prava. "
        "Jedinou vyjimkou je generativni volani, pokud aktualni DEVELOPMENT_CONTROL "
        "vyslovne uvadi trusted_external_generation=enabled a operace pouziva "
        "registrovanou capability s risk=external_generation. Tato vyjimka plati "
        "jen pro verejny, smysleny nebo jiny necitlivy vstup a lokalni ulozeni "
        "vysledku; nikdy pro private data, tajemstvi, komunikaci s lidmi, publikovani, "
        "nakupy, prihlaseni, Git push, nasazeni nebo destruktivni operace."
    )


def workstream_capability_developer_instructions(
    capabilities: CanonicalWorkstreamCapabilities,
    *,
    project_root: Path = PROJECT_ROOT,
) -> str:
    return (
        private_archive_developer_instructions(
            capabilities,
            project_root=project_root,
        )
        + network_read_only_developer_instructions(capabilities)
        + interactive_file_access(
            Path(project_root).resolve(), writable=not capabilities.source_data_read_only
        ).developer_instructions()
    )


_HUMAN_ADAM_CAPABILITIES = _catalog_workstream(HUMAN_ADAM_WORKSTREAM_ID).capabilities
_KNIHOVNA_CAPABILITIES = _catalog_workstream(KNIHOVNA_WORKSTREAM_ID).capabilities

HUMAN_ADAM_PROFILE_DEVELOPER_INSTRUCTIONS = (
    HUMAN_ADAM_DEVELOPER_INSTRUCTIONS
    + workstream_capability_developer_instructions(_HUMAN_ADAM_CAPABILITIES)
)

KNIHOVNA_DEVELOPER_INSTRUCTIONS = (
    HUMAN_ADAM_WORKSPACE_DEVELOPER_INSTRUCTIONS
    + DEVELOPMENT_CONTROL_DEVELOPER_INSTRUCTIONS
    + (
        " Aktivni pracovni profil je Knihovna v Samantha Cockpitu. Projektovy kontext "
        "hledej podle potreby v Samantha_Agent/memory/projects/vedecke_clanky.md. "
        "Kanonicky handoff je Samantha_Agent/memory/handoffs/"
        "knowledge_library_article_editing_2026_07_16.md a TVBCP je "
        "Samantha_Agent/memory/tvbcp/knihovna_cockpit.txt; plati spolecna pravidla "
        "povinneho zapisu a aktualni opravneni. Soukrome texty clanku, prilohy a metadata konkretnich osob "
        "nikdy automaticky nevypisuj do Gitu, logu, TVBCP ani odpovedi; zobraz jen "
        "nejmensi rozsah, ktery si Mila vyslovne vyzada. "
        "V bezne odpovedi uvadej jen samotny nazev souboru, pripadne nejkratsi nutnou "
        "relativni cestu pri shodnych nazvech."
    )
    + workstream_capability_developer_instructions(_KNIHOVNA_CAPABILITIES)
)


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class HumanAdamProfileManager:
    """Route one visible UI through unified canonical workstream backends."""

    def __init__(
        self,
        *,
        profiles: dict[str, dict[str, Any]],
        default_profile_id: str,
        state_path: Path = DEFAULT_PROFILE_STATE_PATH,
        runtime: LocalAppServerProcessController | None = None,
        development_semaphore: DevelopmentSemaphore | None = None,
        project_continuity: ProjectContinuityService | None = None,
        simple_main_deployment_receipt_path: Path | None = None,
        deferred_integration_store: DeferredIntegrationStore | None = None,
        completion_status_store: HumanAdamCompletionStatusStore | None = None,
        completion_job_store: HumanAdamCompletionJobStore | None = None,
        background_completion: bool | None = None,
        completion_fingerprint: Callable[[Path], str] = workspace_fingerprint,
        workstream_threads: WorkstreamThreadRegistry | None = None,
        workstream_memory: WorkstreamMemoryRegistry | None = None,
        project_workspaces: ProjectWorkspaceRegistry | None = None,
        trusted_external_generation_consent: TrustedExternalGenerationConsentStore | None = None,
        github_batch_mode: bool = False,
    ):
        if not profiles or default_profile_id not in profiles:
            raise ValueError("Pracovní profily Human–Adam nemají platný výchozí profil.")
        normalized_profiles: dict[str, dict[str, Any]] = {}
        for profile_id, profile in profiles.items():
            if not PROFILE_ID_RE.fullmatch(profile_id):
                raise ValueError("Pracovní profil Human–Adam má neplatný identifikátor.")
            if not isinstance(profile.get("service"), HumanAdamService):
                raise ValueError("Pracovní profil Human–Adam nemá platnou službu.")
            if profile["service"].work_profile_id != profile_id:
                raise ValueError("Profil a jeho služba nemají shodný bezpečný identifikátor.")
            normalized = dict(profile)
            normalized["workstream_binding"] = canonical_workstream_binding(
                profile_id=profile_id,
                profile=profile,
            )
            normalized_profiles[profile_id] = normalized
        self.profiles = normalized_profiles
        compatibility_adapters = tuple(
            CompatibilityWorkstreamAdapter(
                workstream_id=binding.workstream_id,
                profile_id=profile_id,
                service=profile["service"],
            )
            for profile_id, profile in self.profiles.items()
            if isinstance(
                (binding := profile.get("workstream_binding")),
                CanonicalWorkstreamBinding,
            )
        )
        self.workstream_backends = WorkstreamBackendRegistry(
            compatibility_adapters=compatibility_adapters,
        )
        self.grouped_workstream_selection = GroupedWorkstreamSelection(
            backend_registry=self.workstream_backends,
        )
        self.project_workspaces = project_workspaces
        self._project_integration_queue = None
        self.workstream_memory = workstream_memory
        if self.workstream_memory is not None:
            for profile in self.profiles.values():
                binding = profile.get("workstream_binding")
                if not isinstance(binding, CanonicalWorkstreamBinding):
                    continue
                memory_binding = self.workstream_memory.binding(binding.workstream_id)
                if (
                    binding.handoff_relative_path != memory_binding.handoff_relative_path
                    or binding.tvbcp_relative_path != memory_binding.tvbcp_relative_path
                ):
                    raise ValueError("Profil neodpovídá kanonické paměti pracovního proudu.")
        self.default_profile_id = default_profile_id
        self.state_path = Path(state_path)
        self.runtime = runtime or self.profiles[default_profile_id]["service"].runtime
        semaphore_path = (
            DEFAULT_DEVELOPMENT_SEMAPHORE_PATH
            if self.state_path == DEFAULT_PROFILE_STATE_PATH
            else self.state_path.with_name("development_semaphore.json")
        )
        self.development_semaphore = development_semaphore or DevelopmentSemaphore(semaphore_path)
        continuity_root = PROJECT_ROOT if self.state_path == DEFAULT_PROFILE_STATE_PATH else self.state_path.parent
        self.project_continuity = project_continuity or ProjectContinuityService(project_root=continuity_root)
        self.simple_main_deployment_receipt_path = Path(
            simple_main_deployment_receipt_path
            or (
                DEFAULT_SIMPLE_MAIN_DEPLOYMENT_RECEIPT
                if self.state_path == DEFAULT_PROFILE_STATE_PATH
                else self.state_path.with_name("simple_main_deployment.json")
            )
        )
        self._legacy_deferred_integration_store = (
            deferred_integration_store
            or DeferredIntegrationStore(
                (
                    PRIVATE_COMMUNICATION_ROOT
                    / "human_adam_deferred_integration.json"
                )
                if self.state_path == DEFAULT_PROFILE_STATE_PATH
                else self.state_path.with_name("deferred_integration.json")
            )
        )
        self.completion_status_store = (
            completion_status_store
            or HumanAdamCompletionStatusStore(
                DEFAULT_COMPLETION_STATUS_PATH
                if self.state_path == DEFAULT_PROFILE_STATE_PATH
                else self.state_path.with_name("completion_status.json")
            )
        )
        self.completion_job_store = (
            completion_job_store
            or HumanAdamCompletionJobStore(
                DEFAULT_COMPLETION_JOB_PATH
                if self.state_path == DEFAULT_PROFILE_STATE_PATH
                else self.state_path.with_name("completion_job.json")
            )
        )
        self.background_completion = (
            self.state_path == DEFAULT_PROFILE_STATE_PATH
            if background_completion is None
            else bool(background_completion)
        )
        self.completion_fingerprint = completion_fingerprint
        self.workstream_threads = workstream_threads
        canonical_private_root = self.profiles[default_profile_id][
            "service"
        ].workspace.canonical_private_root
        self.trusted_external_generation_consent = (
            trusted_external_generation_consent
            or TrustedExternalGenerationConsentStore(
                canonical_private_root
                / "communication"
                / "trusted_external_generation_consent.json"
            )
        )
        self.github_batch_mode = bool(github_batch_mode)
        from app.simple_development_portal import PortalDelegation
        self.simple_development_portal = PortalDelegation()
        self._lazy_services: dict[str, HumanAdamService] = {}
        self._state_lock = threading.RLock()
        self._operation_lock = threading.Lock()
        self._completion_worker_lock = threading.Lock()
        self._completion_worker: threading.Thread | None = None
        self._completion_rendered_answers: dict[str, str] = {}
        self._closing = threading.Event()
        self._work_controller = None
        self._state_error = ""
        self._active_profile_id, self._active_workstream_id = self._load_active_state()
        if self.background_completion:
            self._start_completion_worker()

    def _load_active_state(self) -> tuple[str, str]:
        default_workstream_id = self.workstream_backends.compatibility_workstream_id(
            self.default_profile_id
        )
        if not self.state_path.exists():
            return self.default_profile_id, default_workstream_id
        try:
            raw = json.loads(self.state_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            self._state_error = "Stav pracovního proudu nelze bezpečně načíst."
            return "", ""
        if not isinstance(raw, dict):
            self._state_error = "Stav pracovního proudu má neznámé schéma."
            return "", ""
        schema = raw.get("schema_version")
        if schema == LEGACY_PROFILE_STATE_SCHEMA:
            profile_id = str(raw.get("active_profile_id") or "").strip()
            if profile_id not in self.profiles:
                self._state_error = "Stav odkazuje na neznámý pracovní profil."
                return "", ""
            return (
                profile_id,
                self.workstream_backends.compatibility_workstream_id(profile_id),
            )
        if schema != WORKSTREAM_STATE_SCHEMA:
            self._state_error = "Stav pracovního proudu má neznámé schéma."
            return "", ""
        workstream_id = str(raw.get("active_workstream_id") or "").strip()
        try:
            binding = self.workstream_backends.binding(workstream_id)
        except AppServerError:
            self._state_error = "Stav odkazuje na neznámý pracovní proud."
            return "", ""
        adapter = binding.compatibility_adapter
        if adapter is not None:
            return adapter.profile_id, binding.record.workstream_id
        if self.workstream_threads is None:
            self._state_error = "Lazy aktivní proud nemá dostupný private backend."
            return "", ""
        try:
            self.workstream_threads.restore_active(
                workstream_id=binding.record.workstream_id
            )
        except (AppServerError, OSError, ValueError) as exc:
            self._state_error = str(exc)
            return "", ""
        return self.default_profile_id, binding.record.workstream_id

    def _write_active_workstream_id(self, workstream_id: str) -> str:
        binding = self.workstream_backends.binding(workstream_id)
        canonical_id = binding.record.workstream_id
        atomic_write_json(
            self.state_path,
            {
                "schema_version": WORKSTREAM_STATE_SCHEMA,
                "active_workstream_id": canonical_id,
                "updated_at": _now(),
            },
            ensure_ascii=False,
            indent=2,
        )
        return canonical_id

    def _set_active_workstream_id_unlocked(self, workstream_id: str) -> None:
        canonical_id = self._write_active_workstream_id(workstream_id)
        with self._state_lock:
            self._active_workstream_id = canonical_id
            self._state_error = ""

    @property
    def deferred_integration_store(self):
        if self.project_workspaces is not None:
            return self.project_workspaces.wip_store(self.active_workstream_id)
        return self._legacy_deferred_integration_store

    @property
    def active_profile_id(self) -> str:
        with self._state_lock:
            if self._state_error or self._active_profile_id not in self.profiles:
                raise AppServerError(self._state_error or "Aktivní pracovní profil není známý.")
            return self._active_profile_id

    @property
    def active_lazy_workstream_id(self) -> str:
        if self.workstream_threads is None:
            return ""
        return self.workstream_threads.active_workstream_id

    def _lazy_service(self, workstream_id: str) -> HumanAdamService:
        clean_id = str(workstream_id or "").strip()
        with self._state_lock:
            existing = self._lazy_services.get(clean_id)
        if existing is not None:
            return existing
        if self.workstream_threads is None or self.workstream_memory is None:
            raise AppServerError("Lazy pracovní proud nemá úplný servisní backend.")
        binding = self.workstream_memory.binding(clean_id)
        record = self.workstream_backends.binding(clean_id).record
        hub = self.workstream_threads.active_hub(expected_workstream_id=clean_id)
        base = self.profiles[self.default_profile_id]["service"]
        state_root = self.workstream_threads.state_root / clean_id
        capability_instructions = workstream_capability_developer_instructions(
            record.capabilities,
            project_root=base.workspace.canonical_project_root,
        )
        private_capability_backend = workstream_private_capability_backend(
            record,
            project_root=base.workspace.canonical_project_root,
            canonical_private_root=base.workspace.canonical_private_root,
        )
        if isinstance(private_capability_backend, JanickaR2Backend):
            capability_instructions += (
                private_capability_backend.developer_instructions()
            )
        service = HumanAdamService(
            runtime=base.runtime,
            workspace=(self.project_workspaces.manager(clean_id) if self.project_workspaces else base.workspace),
            state_path=state_root / "session.json",
            work_profile_id=clean_id,
            codex_binary=base.codex_binary,
            profile_getter=base.profile_getter,
            hub=hub,
            developer_instructions=(
                HUMAN_ADAM_DEVELOPER_INSTRUCTIONS + capability_instructions
            ),
            sandbox_policy=workstream_sandbox_policy(
                record.capabilities,
                project_root=base.workspace.canonical_project_root,
            ),
            private_capability_backend=private_capability_backend,
            tvbcp_relative_path=Path(binding.tvbcp_relative_path),
            tvbcp_title=f"{binding.name} – TVBCP",
        )
        service._profile = dict(base._profile)
        if service._profile:
            hub.model = str(service._profile.get("model") or "") or None
        with self._state_lock:
            return self._lazy_services.setdefault(clean_id, service)

    @property
    def active_service(self) -> HumanAdamService:
        return self.workstream_backends.service(
            self.active_workstream_id,
            lazy_service_factory=self._lazy_service,
        )

    @property
    def active_workstream_id(self) -> str:
        with self._state_lock:
            if self._state_error or not self._active_workstream_id:
                raise AppServerError(
                    self._state_error or "Aktivní pracovní proud není známý."
                )
            workstream_id = self._active_workstream_id
        binding = self.workstream_backends.binding(workstream_id)
        adapter = binding.compatibility_adapter
        if adapter is not None:
            if self.active_lazy_workstream_id or self.active_profile_id != adapter.profile_id:
                raise AppServerError("Aktivní kompatibilní proud nemá konzistentní backend.")
        elif self.active_lazy_workstream_id != workstream_id:
            raise AppServerError("Aktivní lazy proud nemá konzistentní backend.")
        return workstream_id

    @property
    def workspace(self) -> HumanAdamWorkspaceManager:
        return self.active_service.workspace

    @property
    def hub(self):
        return self.active_service.hub

    @property
    def work_profile_id(self) -> str:
        return self.active_service.work_profile_id

    def lazy_workstream_thread_status(self) -> dict[str, Any]:
        """Return the private phase-4.2 backend status without exposing it to UI."""

        if self.workstream_threads is None:
            return {"ok": True, "available": False, "workstreams": []}
        return {**self.workstream_threads.status(), "available": True}

    def lazy_workstream_memory_status(self) -> dict[str, Any]:
        """Return phase-4.3 bindings without creating missing documents."""

        if self.workstream_memory is None:
            return {"ok": True, "available": False, "workstreams": []}
        project_root = self.profiles[self.default_profile_id]["service"].workspace.project_root
        return {
            **self.workstream_memory.status(project_root=project_root),
            "available": True,
        }

    def grouped_workstream_status(self) -> dict[str, Any]:
        """Return the redacted menu model from one backend authority."""

        return self.grouped_workstream_selection.status(
            active_workstream_id=self.active_workstream_id,
            thread_status=(
                self.workstream_threads.status()
                if self.workstream_threads is not None
                else None
            ),
            memory_status=(
                self.workstream_memory.status(
                    project_root=self.profiles[self.default_profile_id][
                        "service"
                    ].workspace.project_root
                )
                if self.workstream_memory is not None
                else None
            ),
        )

    def open_lazy_workstream_thread(
        self,
        *,
        workstream_id: str,
        confirmed: bool,
    ) -> dict[str, Any]:
        """Internal phase-4.2 entrypoint; Cockpit API/UI integration follows later."""

        if self.workstream_threads is None:
            raise AppServerError("Soukromé vlákno pracovního proudu není dostupné.")
        if not self._operation_lock.acquire(blocking=False):
            raise SessionBusyError("Pracovní profil právě provádí jinou operaci.")
        try:
            return self.workstream_threads.open(
                workstream_id=workstream_id,
                confirmed=confirmed,
            )
        finally:
            self._operation_lock.release()

    def simple_main_checkpoint(
        self,
        *,
        commit_message: str,
        summary: str,
        next_step: str,
        confirmed: bool,
    ) -> dict[str, Any]:
        """Run the inactive direct-main backend from profile-owned metadata.

        No caller-controlled workstream ID or memory path crosses this boundary.
        The method is intentionally not exposed through Cockpit API or UI yet.
        """

        self._assert_project_integration_available()
        with self.profile_operation() as service:
            active_id = self.active_profile_id
            profile = self.profiles[active_id]
            binding = profile.get("workstream_binding")
            if not isinstance(binding, CanonicalWorkstreamBinding):
                raise AppServerError(
                    "Aktivní profil nemá v terminálu zaregistrovaný kanonický pracovní proud."
                )
            memory_binding = (
                self.workstream_memory.binding(binding.workstream_id)
                if self.workstream_memory is not None
                else None
            )
            peer_workspaces = tuple(
                candidate["service"].workspace
                for profile_id, candidate in self.profiles.items()
                if profile_id != active_id
            )
            result = complete_simple_main_checkpoint(
                workspace=service.workspace,
                request=SimpleMainCheckpointRequest(
                    workstream_id=binding.workstream_id,
                    commit_message=commit_message,
                    summary=summary,
                    next_step=next_step,
                    handoff_relative_path=(
                        memory_binding.handoff_relative_path
                        if memory_binding is not None
                        else binding.handoff_relative_path
                    ),
                    tvbcp_relative_path=(
                        memory_binding.tvbcp_relative_path
                        if memory_binding is not None
                        else binding.tvbcp_relative_path
                    ),
                    handoff_initial_content=(
                        self.workstream_memory.initial_handoff(memory_binding)
                        if self.workstream_memory is not None and memory_binding is not None
                        else ""
                    ),
                    tvbcp_initial_content=(
                        self.workstream_memory.initial_tvbcp(memory_binding)
                        if self.workstream_memory is not None and memory_binding is not None
                        else ""
                    ),
                    **self._checkpoint_operational_snapshot(
                        binding.workstream_id,
                        service=service,
                    ),
                ),
                confirmed=confirmed,
                peer_workspaces=peer_workspaces,
                defer_remote_push=self.github_batch_mode,
                allow_quick_gate=self.github_batch_mode,
            )
        return {
            **result,
            "workstream": {
                "id": binding.workstream_id,
                "type": binding.workstream_type,
                "name": binding.name,
            },
        }

    def simple_lazy_workstream_checkpoint(
        self,
        *,
        commit_message: str,
        summary: str,
        next_step: str,
        confirmed: bool,
    ) -> dict[str, Any]:
        """Checkpoint the active lazy stream from server-owned memory metadata."""

        self._assert_project_integration_available()
        if self.workstream_threads is None or self.workstream_memory is None:
            raise AppServerError("Lazy pracovní proud nemá kanonický checkpointový backend.")
        if not self._operation_lock.acquire(blocking=False):
            raise SessionBusyError("Pracovní profil právě provádí jinou operaci.")
        try:
            workstream_id = self.workstream_threads.checkpoint_workstream_id()
            self._assert_one_turn_writable_lazy_workstream(workstream_id)
            memory_binding = self.workstream_memory.binding(workstream_id)
            service = self.profiles[self.default_profile_id]["service"]
            peer_workspaces = tuple(
                profile["service"].workspace
                for profile in self.profiles.values()
                if profile["service"].workspace.project_root
                != service.workspace.project_root
            )
            result = complete_simple_main_checkpoint(
                workspace=service.workspace,
                request=SimpleMainCheckpointRequest(
                    workstream_id=memory_binding.workstream_id,
                    commit_message=commit_message,
                    summary=summary,
                    next_step=next_step,
                    handoff_relative_path=memory_binding.handoff_relative_path,
                    tvbcp_relative_path=memory_binding.tvbcp_relative_path,
                    handoff_initial_content=self.workstream_memory.initial_handoff(
                        memory_binding
                    ),
                    tvbcp_initial_content=self.workstream_memory.initial_tvbcp(
                        memory_binding
                    ),
                    **self._checkpoint_operational_snapshot(
                        memory_binding.workstream_id,
                        service=service,
                    ),
                ),
                confirmed=confirmed,
                peer_workspaces=peer_workspaces,
                defer_remote_push=self.github_batch_mode,
                allow_quick_gate=self.github_batch_mode,
            )
            return {
                **result,
                "workstream": {
                    "id": memory_binding.workstream_id,
                    "type": memory_binding.workstream_type,
                    "name": memory_binding.name,
                },
            }
        finally:
            self._operation_lock.release()

    def _checkpoint_operational_snapshot(
        self,
        workstream_id: str,
        *,
        service: HumanAdamService | None = None,
    ) -> dict[str, object]:
        selected_service = service or self.active_service
        receipt: dict[str, Any] = {}
        try:
            loaded = load_simple_main_deployment_receipt(
                self.simple_main_deployment_receipt_path
            )
            receipt = loaded
        except (AppServerError, OSError, TypeError, ValueError):
            receipt = {}
        legacy: dict[str, object] = {}
        deployment_evidence: dict[str, Any] = {}
        server_evidence: dict[str, Any] = {}
        if receipt:
            state = str(receipt.get("state") or "")
            deployment_evidence = {
                "state": state,
                "main_head": str(receipt.get("main_head") or ""),
                "expected_code_stamp": str(
                    receipt.get("expected_code_stamp") or ""
                ),
                "test_count": int(receipt.get("test_count") or 0),
                "smoke_count": int(receipt.get("smoke_count") or 0),
                "gate_mode": str(receipt.get("gate_mode") or "full"),
                "gate_passed": str(receipt.get("gate_mode") or "full")
                in {"full", "targeted", "quick"},
                "smoke_passed": state == "deployed",
                "deployed_at": str(receipt.get("deployed_at") or ""),
                "prepared_at": str(receipt.get("prepared_at") or ""),
            }
            if state == "deployed":
                legacy = {
                    "last_deployed_main_short": str(
                        receipt.get("main_head") or ""
                    )[:12],
                    "last_deployed_at": str(
                        receipt.get("deployed_at") or ""
                    ),
                    "last_deployed_test_count": int(
                        receipt.get("test_count") or 0
                    ),
                    "last_deployed_smoke_count": int(
                        receipt.get("smoke_count") or 0
                    ),
                    "last_deployed_gate_mode": str(
                        receipt.get("gate_mode") or "full"
                    ),
                }
                server_evidence = {
                    "code_stamp": str(
                        receipt.get("expected_code_stamp") or ""
                    )
                }
        try:
            runtime_status = selected_service.runtime.status()
        except (AppServerError, OSError, TypeError, ValueError):
            runtime_status = {}
        if not isinstance(runtime_status, dict):
            runtime_status = {}
        try:
            session = selected_service.hub.snapshot()
        except (AppServerError, SessionHubError, OSError, TypeError, ValueError):
            session = {}
        if not isinstance(session, dict):
            session = {}
        messages = session.get("messages")
        message_rows = messages if isinstance(messages, list) else []
        safe_messages = [
            {
                "status": str(item.get("status") or ""),
                "recovery_required": item.get("recovery_required") is True,
            }
            for item in message_rows[-200:]
            if isinstance(item, dict)
        ]
        return {
            **legacy,
            "operational_context": {
                "deployment_expected": True,
                "deployment": deployment_evidence,
                "runtime": {
                    "reachable": runtime_status.get("reachable")
                    if isinstance(runtime_status.get("reachable"), bool)
                    else None,
                },
                "session": {
                    "connected": session.get("connected")
                    if isinstance(session.get("connected"), bool)
                    else None,
                    "turn_busy": bool(session.get("turn_busy")),
                    "active_turn": bool(session.get("active_turn")),
                    "messages": safe_messages,
                },
                "server": server_evidence,
            },
        }

    def _assert_all_profile_sessions_idle(
        self,
        *,
        operation: str = "Jednoduché nasazení",
    ) -> None:
        """Block a shared Git operation while any workstream turn is unsafe."""

        services: list[tuple[str, HumanAdamService]] = [
            (
                self.workstream_backends.binding(
                    self.active_workstream_id
                ).record.name,
                self.active_service,
            )
        ]
        services.extend(
            (
                str(profile.get("label") or profile_id),
                profile["service"],
            )
            for profile_id, profile in self.profiles.items()
        )
        seen_hubs: set[int] = set()
        for label, service in services:
            hub_key = id(service.hub)
            if hub_key in seen_hubs:
                continue
            seen_hubs.add(hub_key)
            session = service.hub.snapshot()
            if session.get("turn_busy") or session.get("active_turn"):
                raise SessionBusyError(
                    f"{operation} nelze připravit: profil {label} má aktivní tah."
                )
            if self._has_uncertain_delivery(session):
                raise SessionBusyError(
                    f"{operation} nelze připravit: profil {label} má nevyřešené doručení."
                )

    def _canonical_binding(
        self,
        workstream_id: str,
    ) -> CanonicalWorkstreamBinding:
        """Resolve one canonical identity without relying on active UI state."""

        backend_binding = self.workstream_backends.binding(workstream_id)
        adapter = backend_binding.compatibility_adapter
        if adapter is not None:
            profile_binding = self.profiles[adapter.profile_id].get(
                "workstream_binding"
            )
            if isinstance(profile_binding, CanonicalWorkstreamBinding):
                return profile_binding
        memory_binding = (
            self.workstream_memory.binding(workstream_id)
            if self.workstream_memory is not None
            else None
        )
        if memory_binding is not None:
            return CanonicalWorkstreamBinding(
                workstream_id=memory_binding.workstream_id,
                workstream_type=memory_binding.workstream_type,
                name=memory_binding.name,
                handoff_relative_path=memory_binding.handoff_relative_path,
                tvbcp_relative_path=memory_binding.tvbcp_relative_path,
            )
        raise AppServerError(
            "Pracovní proud nemá kanonickou paměťovou vazbu."
        )

    def _active_canonical_binding(self) -> CanonicalWorkstreamBinding:
        return self._canonical_binding(self.active_workstream_id)

    def _peer_workspaces(
        self,
        active_workspace: HumanAdamWorkspaceManager,
    ) -> tuple[HumanAdamWorkspaceManager, ...]:
        """Return unique compatibility workspaces other than the active one."""

        active_key = active_workspace.workspace_root.resolve()
        peers: list[HumanAdamWorkspaceManager] = []
        seen: set[Path] = {active_key}
        for profile in self.profiles.values():
            workspace = profile["service"].workspace
            key = workspace.workspace_root.resolve()
            if key in seen:
                continue
            seen.add(key)
            peers.append(workspace)
        return tuple(peers)

    def _publication_workspace(self, service):
        if self.project_workspaces is None:
            return service.workspace
        from app.communication.main_publication_workspace import MainPublicationWorkspace
        return MainPublicationWorkspace(self.project_workspaces.source_repo)

    def _publication_peers(self, service):
        return () if self.project_workspaces is not None else self._peer_workspaces(service.workspace)

    def _main_remote_sync_workspaces(self) -> tuple[HumanAdamWorkspaceManager, ...]:
        """Return compatible legacy peers; managed projects publish main independently."""

        if self.project_workspaces is not None:
            status = self.active_service.workspace.status()
            if (not status.get('ok') or not status.get('project_binding_ready') or status.get('dirty')):
                raise AppServerError("Nejdřív dokonči začlenění aktivního projektu do main.")
            return ()
        unique: list[HumanAdamWorkspaceManager] = []
        seen: set[Path] = set()
        for profile in self.profiles.values():
            workspace = profile["service"].workspace
            key = workspace.workspace_root.resolve()
            if key in seen:
                continue
            seen.add(key)
            status = workspace.status()
            if (
                status.get("ok") is not True
                or status.get("prepared") is not True
                or status.get("project_ready") is not True
                or status.get("branch") != "main"
                or status.get("source_branch") != "main"
                or status.get("workspace_relation") != "aligned"
                or bool(status.get("dirty"))
                or bool(status.get("remotes"))
                or bool(status.get("local_checkpoint_ahead"))
                or bool(status.get("local_checkpoint_preserved"))
                or int(status.get("local_commit_count") or 0) != 0
                or int(status.get("source_pending_changes") or 0) != 0
                or str(status.get("head") or "")
                != str(status.get("source_head") or "")
            ):
                raise AppServerError(
                    "Ruční dorovnání blokuje profilový WIP, divergence nebo "
                    "workspace, který není čistě zarovnaný s lokálním main."
                )
            unique.append(workspace)
        if not unique:
            raise AppServerError(
                "Ruční dorovnání nemá žádný ověřený profilový workspace."
            )
        return tuple(unique)

    def audit_main_remote_sync(self) -> dict[str, Any]:
        """Offer a general read-only fast-forward plan for clean origin/main."""

        with self.profile_operation() as service:
            self._assert_all_profile_sessions_idle(operation="Dorovnání main")
            workspaces = self._main_remote_sync_workspaces()
            result = audit_clean_main_remote_sync(
                source_repo=service.workspace.source_repo,
            )
        return {
            **result,
            "profiles_ready": True,
            "profile_workspace_count": len(workspaces),
        }

    def audit_github_batch(self) -> dict[str, Any]:
        """Audit accumulated local commits without changing GitHub or main."""

        if not self.github_batch_mode:
            raise AppServerError("Dávkový GitHub režim není aktivní.")
        with self.profile_operation() as service:
            self._assert_all_profile_sessions_idle(
                operation="Audit denního GitHub balíčku"
            )
            workspaces = self._main_remote_sync_workspaces()
            result = audit_daily_github_batch(
                source_repo=service.workspace.source_repo,
            )
        return {
            **result,
            "profiles_ready": True,
            "profile_workspace_count": len(workspaces),
        }

    def push_github_batch(
        self,
        *,
        expected_origin_head: str,
        expected_local_head: str,
        confirmation: str,
    ) -> dict[str, Any]:
        """Apply the shared validation policy and push one exact audited daily batch."""

        if not self.github_batch_mode:
            raise AppServerError("Dávkový GitHub režim není aktivní.")
        with self.profile_operation() as service:
            self._assert_all_profile_sessions_idle(
                operation="Denní GitHub balíček"
            )
            self._main_remote_sync_workspaces()
            return push_daily_github_batch(
                workspace=self._publication_workspace(service),
                expected_origin_head=expected_origin_head,
                expected_local_head=expected_local_head,
                confirmation=confirmation,
            )

    def _luna_release_preflight(self, *, expected_head: str, workstream_id: str, service: Any) -> None:
        from app.communication.luna_release import release_target
        if self.active_workstream_id != workstream_id:
            raise AppServerError("Původní projekt předání se změnil.")
        release_target(workstream_id)
        self._assert_all_profile_sessions_idle(operation="Předaný p+n balíček")
        self._active_canonical_binding()
        self._main_remote_sync_workspaces()
        audit = audit_daily_github_batch(source_repo=service.workspace.source_repo)
        if (audit.get("state") != "aligned" or audit.get("local_head") != expected_head
                or audit.get("origin_head") != expected_head):
            raise AppServerError("Předaný main není přesně zarovnaný s GitHubem.")

    def validate_luna_release(self, *, expected_head: str, workstream_id: str) -> dict[str, Any]:
        """Shared validation policy when the exact batch is already on GitHub."""
        with self.profile_operation() as service:
            self._luna_release_preflight(expected_head=expected_head, workstream_id=workstream_id, service=service)
            gate = run_checkpoint_quality_gate(workspace=self._publication_workspace(service))
            self._luna_release_preflight(expected_head=expected_head, workstream_id=workstream_id, service=service)
            return {"ok": True, "gate": gate.public_dict()}

    def publish_luna_release(self, *, expected_head: str, workstream_id: str) -> dict[str, Any]:
        """Only the catalog-selected Pages adapter may publish a frozen job."""
        from app.communication.luna_release import PAGES_PROJECT_PATHS, release_target
        with self.profile_operation() as service:
            self._luna_release_preflight(expected_head=expected_head, workstream_id=workstream_id, service=service)
            if release_target(workstream_id) != "github_pages":
                raise AppServerError("Proud nemá registrovaný Pages cíl.")
            result = publish_mmtx_pages_current_main(source_repo=service.workspace.source_repo,
                                                     expected_head=expected_head,
                                                     smoke_path=PAGES_PROJECT_PATHS.get(workstream_id, ""))
            self._luna_release_preflight(expected_head=expected_head, workstream_id=workstream_id, service=service)
            return {**result, "ok": True}

    def _publish_active_pages_production(
        self,
        *,
        service: HumanAdamService,
    ) -> dict[str, object]:
        """Push a pending clean batch and publish the registered Pages target."""

        self._assert_all_profile_sessions_idle(operation="MMTX p+n")
        self._main_remote_sync_workspaces()
        audit = audit_daily_github_batch(source_repo=service.workspace.source_repo)
        pushed = False
        commit_count = 0
        if audit.get("state") == "ready" and audit.get("ready") is True:
            commit_count = int(audit.get("commit_count") or 0)
            push_daily_github_batch(
                workspace=self._publication_workspace(service),
                expected_origin_head=str(audit.get("origin_head") or ""),
                expected_local_head=str(audit.get("local_head") or ""),
                confirmation=GITHUB_BATCH_CONFIRMATION,
            )
            pushed = True
        elif audit.get("state") != "aligned":
            raise AppServerError(
                "GitHub balíček není v bezpečném fast-forward stavu; p+n se zastavilo."
            )
        publication = publish_mmtx_pages_current_main(
            source_repo=service.workspace.source_repo,
        )
        return {
            **publication,
            "pushed": pushed,
            "commit_count": commit_count,
        }

    def apply_main_remote_sync(
        self,
        *,
        expected_local_head: str,
        expected_origin_head: str,
        confirmed: bool,
    ) -> dict[str, Any]:
        """Apply one exact audited fast-forward and align every clean profile."""

        with self.profile_operation() as service:
            self._assert_all_profile_sessions_idle(operation="Dorovnání main")
            workspaces = self._main_remote_sync_workspaces()
            result = apply_clean_main_remote_sync(
                source_repo=service.workspace.source_repo,
                expected_local_head=expected_local_head,
                expected_origin_head=expected_origin_head,
                confirmed=confirmed,
            )
            rows: list[dict[str, Any]] = []
            for index, workspace in enumerate(workspaces):
                status = workspace.sync_from_main(confirmed=True)
                aligned = bool(
                    status.get("workspace_relation") == "aligned"
                    and not status.get("dirty")
                    and not status.get("remotes")
                    and str(status.get("head") or "")
                    == str(result.get("main_head") or "")
                )
                rows.append(
                    {
                        "workspace": "primary" if index == 0 else f"peer-{index}",
                        "aligned": aligned,
                        "head": str(status.get("head") or ""),
                    }
                )
                if not aligned:
                    return {
                        **result,
                        "ok": False,
                        "state": "main_aligned_profile_sync_pending",
                        "message": (
                            "Main je bezpečně dorovnaný, ale jeden čistý profil "
                            "ještě čeká na synchronizaci."
                        ),
                        "workspaces": rows,
                    }
        return {
            **result,
            "ok": True,
            "state": "aligned",
            "message": "Main i všechny čisté profilové workspaces jsou dorovnané.",
            "workspaces": rows,
        }

    def prepare_simple_main_deployment(
        self,
        *,
        previous_pid: int,
        confirmed: bool,
        restart_scheduler: Callable[[], dict[str, Any]] | None = None,
        expected_head: str = "",
    ) -> dict[str, Any]:
        """Bind the private clean-main deployment backend to the active workstream.

        Workstream, workspace and receipt paths remain server-owned. A trusted
        release job can pin its previously approved head; the same clean-main
        preflight rejects drift. The optional app-layer callback schedules the
        existing restart only after the complete pre-restart proof succeeds.
        """

        with self.profile_operation() as service:
            self._assert_all_profile_sessions_idle()
            binding = self._active_canonical_binding()
            source_head = expected_head or str(service.workspace.status().get("source_head") or "")
            peers = self._publication_peers(service)
            result = prepare_clean_main_deployment(
                workspace=self._publication_workspace(service),
                request=SimpleMainDeploymentRequest(
                    workstream_id=binding.workstream_id,
                    expected_head=source_head,
                    previous_pid=previous_pid,
                ),
                confirmed=confirmed,
                peer_workspaces=peers,
                receipt_path=self.simple_main_deployment_receipt_path,
                allow_origin_behind=self.github_batch_mode,
                quick_validation=self.github_batch_mode,
            )
            restart: dict[str, Any] = {
                "ready": True,
                "scheduled": False,
                "message": "Nasazení je připravené pro existující řízený restart worker.",
            }
            if restart_scheduler is not None:
                if not callable(restart_scheduler):
                    raise AppServerError("Řízený restart worker není platný.")
                scheduled = restart_scheduler()
                if not isinstance(scheduled, dict) or scheduled.get("ok") is not True:
                    raise AppServerError(
                        "Nasazení je ověřené, ale řízený restart se nepodařilo naplánovat."
                    )
                restart = {**scheduled, "ready": True, "scheduled": True}
        return {
            **result,
            "workstream": {
                "id": binding.workstream_id,
                "type": binding.workstream_type,
                "name": binding.name,
            },
            "restart": restart,
        }

    def audit_simple_main_deployment(self) -> dict[str, Any]:
        """Audit the active canonical workstream for one clean-main deployment."""

        with self.profile_operation() as service:
            self._assert_all_profile_sessions_idle()
            binding = self._active_canonical_binding()
            peers = self._publication_peers(service)
            result = audit_clean_main_deployment(
                workspace=self._publication_workspace(service),
                workstream_id=binding.workstream_id,
                peer_workspaces=peers,
                allow_origin_behind=self.github_batch_mode,
            )
        return {
            **result,
            "workstream": {
                "id": binding.workstream_id,
                "type": binding.workstream_type,
                "name": binding.name,
            },
            "handoff_takeover_check": {
                "state": "verified",
                "label": "Kanonický pracovní proud",
                "message": "Čistý main je svázaný s aktivním handoffem a TVBCP.",
                "target_handoff": binding.handoff_relative_path,
                "blocking": False,
            },
        }

    def verify_simple_main_deployment(
        self,
        *,
        observed_pid: int,
        observed_code_stamp: str,
    ) -> dict[str, Any]:
        """Verify a restarted clean-main deployment in its canonical workstream."""

        with self.profile_operation() as service:
            self._assert_all_profile_sessions_idle()
            receipt = load_simple_main_deployment_receipt(
                self.simple_main_deployment_receipt_path
            )
            workstream_id = str(receipt.get("workstream_id") or "")
            binding = self._canonical_binding(workstream_id)
            peers = self._publication_peers(service)
            result = verify_clean_main_deployment(
                workspace=self._publication_workspace(service),
                observed_pid=observed_pid,
                observed_code_stamp=observed_code_stamp,
                peer_workspaces=peers,
                receipt_path=self.simple_main_deployment_receipt_path,
                allow_origin_behind=self.github_batch_mode,
            )
        return {
            **result,
            "workstream": {
                "id": binding.workstream_id,
                "type": binding.workstream_type,
                "name": binding.name,
            },
        }

    def _workstream_capabilities(self) -> dict[str, Any]:
        lazy_id = self.active_lazy_workstream_id
        lazy = bool(lazy_id)
        backend_binding = self.workstream_backends.binding(
            self.active_workstream_id
        )
        one_turn_write = backend_binding.record.mode != "archived"
        capability_metadata = backend_binding.record.capabilities
        return {
            "conversation": True,
            "tvbcp": True,
            "development": one_turn_write,
            "checkpoint": one_turn_write,
            "deployment": True,
            "github_batch": self.github_batch_mode,
            "lazy_backend": lazy,
            "one_turn_write": one_turn_write,
            "write_authorization": "one_turn" if one_turn_write else "read_only",
            **capability_metadata.status_fields(),
        }

    def _assert_one_turn_writable_lazy_workstream(self, workstream_id: str) -> None:
        clean_id = str(workstream_id or "").strip().casefold()
        record = _catalog_workstream(clean_id)
        binding = self.workstream_backends.binding(clean_id)
        if binding.compatibility_adapter is not None:
            raise AppServerError(
                "Požadovaný pracovní proud není lazy backend."
            )
        if record.mode == "archived":
            raise AppServerError(
                "Archivovaný pracovní proud nelze otevřít pro jednorázový vývoj."
            )

    def _assert_legacy_only_backend(self, *, operation: str) -> None:
        if self.active_lazy_workstream_id:
            raise AppServerError(
                f"{operation} lazy pracovního proudu zatím není povolené."
            )

    @staticmethod
    def _checkpoint_reachable_from_main(
        *,
        source_repo: Path,
        checkpoint_head: str,
        source_head: str,
    ) -> bool | None:
        if not re.fullmatch(r"[0-9a-f]{40}", checkpoint_head):
            return None
        if not re.fullmatch(r"[0-9a-f]{40}", source_head):
            return None
        try:
            completed = subprocess.run(
                [
                    "/usr/bin/git",
                    "-C",
                    str(source_repo),
                    "merge-base",
                    "--is-ancestor",
                    checkpoint_head,
                    source_head,
                ],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        if completed.returncode == 0:
            return True
        if completed.returncode == 1:
            return False
        return None

    @staticmethod
    def _known_remote_pending_commit_count(source_repo: Path) -> int | None:
        """Return local-ahead count only when tracked main is not divergent/behind."""

        try:
            completed = subprocess.run(
                [
                    "/usr/bin/git",
                    "-C",
                    str(source_repo),
                    "rev-list",
                    "--left-right",
                    "--count",
                    "origin/main...main",
                ],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        if completed.returncode != 0:
            return None
        try:
            behind, ahead = (int(value) for value in completed.stdout.split())
        except (TypeError, ValueError):
            return None
        if behind != 0 or ahead < 0:
            return None
        return ahead

    def last_step_completion_status(self) -> dict[str, Any]:
        """Return the latest server result, rechecked against Git and workspace."""

        observed_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        try:
            service = self.active_service
            workstream_id = self.active_workstream_id
            record = self.completion_status_store.load(
                workstream_id=workstream_id
            )
            source_snapshot = service.workspace.status()
            deployment = load_completed_simple_main_deployment(
                self.simple_main_deployment_receipt_path,
            )
            reachable = (
                self._checkpoint_reachable_from_main(
                    source_repo=service.workspace.source_repo,
                    checkpoint_head=record.checkpoint_head,
                    source_head=str(source_snapshot.get("source_head") or ""),
                )
                if record is not None and record.state == CHECKPOINT_COMPLETED
                else None
            )
            completion_job = self.completion_job_store.load()
            job_active = bool(
                completion_job is not None
                and completion_job.workstream_id == workstream_id
                and completion_job.state in ACTIVE_COMPLETION_JOB_STATES
            )
            status = public_completion_status(
                record=record,
                observed_at=observed_at,
                source_snapshot=source_snapshot,
                deployment_snapshot=deployment,
                checkpoint_reachable=reachable,
                server_operation_active=(
                    self._operation_lock.locked() or job_active
                ),
            )
            pending_count = (
                self._known_remote_pending_commit_count(service.workspace.source_repo)
                if status.get("git_verified") is True
                else None
            )
            if pending_count is not None:
                status["pending_remote_commit_count"] = pending_count
                status["remote_push_deferred"] = pending_count > 0
            return status
        except (
            AppServerError,
            HumanAdamCompletionJobError,
            HumanAdamCompletionStatusError,
            OSError,
            TypeError,
            ValueError,
        ):
            return {
                "schema_version": 1,
                "server_authoritative": True,
                "state": "unverified",
                "record_state": "unverified",
                "workstream_id": "",
                "checkpoint_short": "",
                "current_main_short": "",
                "git_verified": False,
                "workspace_verified": False,
                "answer_persisted": None,
                "remote_push_deferred": False,
                "pending_remote_commit_count": 0,
                "deployment_state": "unknown",
                "failure_code": "",
                "observed_at": observed_at,
                "updated_at": "",
            }

    def _project_work_state(self, payload: dict[str, Any], workstream_id: str,
                            service: HumanAdamService) -> dict[str, Any]:
        """HA-01 reads receipts only; never invoke release status recovery."""
        from app.communication.luna_release import LunaReleaseStore, public_job

        errors: list[str] = []
        completion = dict(payload.get("last_step_completion") or {})
        job_snapshot = None
        job = None
        try:
            record = self.completion_status_store.load(workstream_id=workstream_id)
            if record is not None:
                if (record.updated_at != completion.get("updated_at")
                        or record.workstream_id != completion.get("workstream_id")):
                    errors.append("completion")
                    completion = {}
                else:
                    completion["client_message_id"] = record.client_message_id
            job = self.completion_job_store.load()
            if job is not None:
                job_snapshot = {key: getattr(job, key) for key in (
                    "workstream_id", "client_message_id", "state", "updated_at",
                )}
        except (AppServerError, HumanAdamCompletionJobError, HumanAdamCompletionStatusError,
                OSError, TypeError, ValueError):
            errors.append("completion")
            completion = {}
        release = None
        releases = []
        try:
            release_store = LunaReleaseStore(self.state_path.parent / "luna_release")
            release_store.load()  # Validate metadata health; never select a job by this global pointer.
            releases = release_store.recent(workstream_id)
            release = public_job(releases[0]) if releases else None
        except (AppServerError, OSError, TypeError, ValueError):
            errors.append("publication")
        active = (payload.get("workstream_selection") or {}).get("active") or {}
        session = payload.get("session") or {}
        current_session = service.hub.snapshot()
        consistent = (workstream_id == active.get("workstream_id")
                      and workstream_id == self.active_workstream_id
                      and service is self.active_service
                      and session.get("thread_id") == current_session.get("thread_id")
                      and session.get("connection_generation", 0) == current_session.get("connection_generation", 0)
                      and session == current_session)
        if not isinstance(payload.get("session"), dict):
            errors.append("session")
        result = build_human_adam_work_state(
            workstream_id=workstream_id, observed_at=datetime.now(timezone.utc).isoformat(),
            session_snapshot=payload.get("session"), runtime_snapshot=payload.get("runtime"),
            completion_snapshot=completion, completion_job_snapshot=job_snapshot,
            release_snapshot=release, snapshot_consistent=consistent,
            source_errors=tuple(errors),
        )
        from dataclasses import asdict
        from app.communication.human_adam_work import WorkStore
        from app.communication.human_adam_job_progress import build_server_job_progress
        from app.communication.simple_main_deploy import load_simple_main_deployment_receipt
        records, deployment = [], None
        try:
            records = WorkStore(self.state_path.parent/'owned_work').recent(workstream_id)
            if self.simple_main_deployment_receipt_path.exists():
                deployment = load_simple_main_deployment_receipt(self.simple_main_deployment_receipt_path)
        except (AppServerError, OSError, ValueError):
            errors.append('server_jobs')
        consistent = (consistent and workstream_id == self.active_workstream_id
            and service is self.active_service and session == service.hub.snapshot())
        if not consistent:
            result = build_human_adam_work_state(workstream_id=workstream_id,
                observed_at=result['observed_at'],session_snapshot=payload.get('session'),
                runtime_snapshot=payload.get('runtime'),snapshot_consistent=False)
        latest = next((row for row in reversed(session.get('messages') or [])
                       if row.get('thread_id') == session.get('thread_id')),{})
        result['server_jobs'] = build_server_job_progress(workstream_id=workstream_id,
            thread_id=session.get('thread_id',''), latest_client_id=latest.get('client_message_id',''),
            observed_at=result['observed_at'], records=records,
            completion_job=asdict(job) if job is not None else None,
            releases=releases, deployment=deployment,
            consistent=consistent, source_errors=errors,
            latest_received_at=latest.get('received_at') or session.get('updated_at',''),
            model_running=session.get('turn_busy') is True)
        current_job = next((row for row in result['server_jobs']['jobs']
            if row['job_id'] == result['server_jobs']['current_job_id']),None)
        if result['publication']['state'] == 'reported_active' and not (current_job and current_job['kind'] == 'release'):
            result['publication']['state'] = 'recorded'
            if result['summary']['state'] == 'publication_reported':
                result['summary'] = {'state':'ready' if result['connection']['state'] == 'connected' else 'disconnected',
                                     'operation_id':None}
        if not result['server_jobs']['consistent'] and result['summary']['state'] == 'ready':
            result['summary'] = {'state':'unverified','operation_id':None}
        import hashlib
        result['revision'] = hashlib.sha256(json.dumps({k:v for k,v in result.items()
            if k not in {'revision','observed_at'}},sort_keys=True).encode()).hexdigest()
        return result

    def status(self) -> dict[str, Any]:
        try:
            selection = self.grouped_workstream_status()
            service = self.active_service
            workstream_id = self.active_workstream_id
            payload = service.status()
            last_deployment = load_completed_simple_main_deployment(
                self.simple_main_deployment_receipt_path,
            )
            recent_deployment = load_recent_simple_main_deployment(
                self.simple_main_deployment_receipt_path,
            )
            result = {
                **payload,
                "workstream_selection": selection,
                "workstream_capabilities": self._workstream_capabilities(),
                "trusted_external_generation": self.trusted_external_generation_consent.status(),
                "local_file_access": interactive_file_access(
                    service.workspace.canonical_project_root
                ).bound_to(service.sandbox_policy).public_status(),
                "github_batch_mode": self.github_batch_mode,
                "development_semaphore": self.development_status(),
                "last_simple_main_deployment": last_deployment,
                "recent_simple_main_deployment": recent_deployment,
                "last_step_completion": self.last_step_completion_status(),
            }
            result["work_state"] = self._project_work_state(result, workstream_id, service)
            result["interrupted_work_continuation"] = self._interrupted_work_continuation(service)
            integration = self._project_pending_status() if self.project_workspaces is not None else {}
            result["project_integration_busy"] = bool((integration.get("integration_queue") or {}).get("active"))
            result["work_protocol"] = {"schema_version": 1, "server_owned": True,
                                       "start_path": "/api/human-adam/work/start",
                                       "read_path": "/api/human-adam/work",
                                       "command_protocol": 1, "steer_path": "/api/human-adam/work/steer",
                                       "command_read_path": "/api/human-adam/work/command",
                                       "interrupt_protocol": 1, "interrupt_path": "/api/human-adam/work/interrupt",
                                       "replays_on_restart": False, "legacy_send_waits": True}
            return result
        except (AppServerError, SessionHubError, OSError, ValueError) as exc:
            return {
                "ok": False,
                "status": "human_adam_profile_status_failed",
                "work_state": build_human_adam_work_state(
                    workstream_id="", observed_at=datetime.now(timezone.utc).isoformat(),
                    snapshot_consistent=False, source_errors=("session",),
                ),
                "message": str(exc),
                "workstream_selection": {
                    "ok": False,
                    "private_backend": True,
                    "active": {},
                    "workstreams": [],
                    "workstream_count": 0,
                },
                "trusted_external_generation": self.trusted_external_generation_consent.status(),
                "github_batch_mode": self.github_batch_mode,
                "development_semaphore": self.development_status(),
                "last_step_completion": self.last_step_completion_status(),
            }

    @contextmanager
    def profile_operation(self) -> Iterator[HumanAdamService]:
        if not self._operation_lock.acquire(blocking=False):
            raise SessionBusyError("Pracovní profil právě provádí jinou operaci.")
        try:
            yield self.active_service
        finally:
            self._operation_lock.release()

    def connect(self) -> dict[str, Any]:
        with self.profile_operation() as service:
            if self.project_workspaces is not None:
                self.project_workspaces.prepare(self.active_workstream_id)
            continuing = self._interrupted_work_continuation(service, require_connected=False)
            workspace_synced = False if continuing else self._sync_clean_active_workspace_from_main(
                service=service, advisory=True,
            )
            session = service.hub.snapshot()
            runtime_recovery_allowed = bool(
                not session.get("turn_busy")
                and not session.get("active_turn")
                and not self._has_uncertain_delivery(session)
            )
            result = service.connect(
                recover_unreachable_runtime=runtime_recovery_allowed,
                **({"preserve_interrupted_workspace": True} if continuing else {}),
                advisory=True,
            )
        return {
            **result,
            **self._workstream_status_fields(),
            "workspace_synced": workspace_synced,
        }

    @property
    def work_controller(self):
        from app.communication.human_adam_work import WorkController
        with self._state_lock:
            if self._work_controller is None:
                self._work_controller = WorkController(self.state_path.parent / "owned_work",
                                                       completion_reader=self._work_completion,
                                                       command_scope_guard=lambda record: self.active_workstream_id == record["scope"]["workstream_id"])
            return self._work_controller

    def _work_completion(self, record: dict) -> dict | None:
        """Read exact completion receipts, without Git audit or restarting a job."""
        job = self.completion_job_store.load()
        scope, client_id = record["scope"], record["client_request_id"]
        if job and job.workstream_id == scope["workstream_id"] and job.client_message_id == client_id:
            return {"kind": "completion", "job_id": job.idempotency_key,
                    "state": job.state if job.state in {"completed", "failed"} else "running"}
        status = self.completion_status_store.load(workstream_id=scope["workstream_id"])
        if record.get("completion") and status and status.client_message_id == client_id:
            if status.state in {CHECKPOINT_COMPLETED, NO_CHANGES_COMPLETED}:
                state = "completed"
            elif status.state in {CHECKPOINT_FAILED, TURN_FAILED, RECEIPT_INVALID, RECEIPT_MISSING, INTEGRATION_DEFERRED}:
                state = "failed"
            else:
                return None
            return {**record["completion"], "state": state}
        return None

    def submit_work(self, *, wait: bool = False, expected_workstream_id: str = "", **kwargs: Any) -> dict[str, Any]:
        from app.communication.human_adam_work import WorkReservation, normalized_request
        payload = normalized_request(kwargs)
        expected_workstream = expected_workstream_id or self.active_workstream_id
        def reserve():
            context = self.profile_operation()
            service = context.__enter__()
            try:
                if self.active_workstream_id != expected_workstream:
                    raise SessionBusyError("Projekt se před přijetím práce změnil.")
                session = service.hub.snapshot()
                if not session.get("connected") or not session.get("thread_id"):
                    raise AppServerError("Nejdřív výslovně připoj Human–Adam.")
                if session.get("turn_busy") or session.get("active_turn"):
                    raise SessionBusyError("Původní tah ještě běží.")
                if self._has_uncertain_delivery(session):
                    raise SessionDeliveryUnknownError("Nejdřív ověř původní nejisté doručení.")
                return WorkReservation(
                    scope={"workstream_id": expected_workstream, "profile_id": self.work_profile_id,
                           "thread_id": session["thread_id"],
                           "connection_generation": session.get("connection_generation", 0)},
                    session_path=service.hub.state_path,
                    execute=lambda observer: self._send_reserved(service, **payload, work_observer=observer),
                    release=lambda: context.__exit__(None, None, None),
                )
            except BaseException:
                context.__exit__(None, None, None)
                raise
        return self.work_controller.submit(expected_workstream, payload, reserve, wait=wait)

    def send(self, **kwargs: Any) -> dict[str, Any]:
        with self.profile_operation() as service:
            return self._send_reserved(service, **kwargs)

    def _interrupted_work_continuation(self, service, *, require_connected=True):
        """Read-only proof for the exact terminal owner, never generic dirty-WIP permission."""
        if self.project_workspaces is not None:
            return self._project_work_continuation(service, require_connected=require_connected)
        try:
            workspace = service.workspace.status()
            if (not workspace.get("dirty") or self.work_profile_id != "human_adam"
                    or self.active_lazy_workstream_id or not workspace.get("prepared")
                    or not workspace.get("ok") or workspace.get("remotes")
                    or workspace.get("branch") != "main" or workspace.get("source_branch") != "main"
                    or workspace.get("local_checkpoint_ahead") or workspace.get("local_checkpoint_preserved")
                    or int(workspace.get("local_commit_count") or 0)
                    or self._foreign_wip_blockers("human_adam")):
                return None
            marker = self.deferred_integration_store.verify_owned(
                workstream_id=self.active_workstream_id, workspace_status=workspace,
                allowed_states=frozenset({OWNED_WIP_MISSING_METADATA}), allow_source_ahead=True)
            session = service.hub.snapshot()
            if ((require_connected and not session.get("connected")) or session.get("turn_busy") or session.get("active_turn")
                    or self._has_uncertain_delivery(session)):
                return None
            entry = next((e for e in session.get("messages", [])
                          if e.get("client_message_id") == marker.client_message_id), None)
            if (not entry or entry.get("status") != "interrupted" or entry.get("terminal_confirmed") is not True
                    or entry.get("recovery_required") or entry.get("thread_id") != session.get("thread_id")):
                return None
            from app.communication.human_adam_work import WorkStore, operation_id
            identity = operation_id(self.active_workstream_id, marker.client_message_id)
            parent = WorkStore(self.state_path.parent / "owned_work").load(identity)
            if (not parent or parent["lifecycle_state"] != "interrupted" or parent["delivery_state"] != "confirmed"
                    or parent["thread_id"] != entry["thread_id"] or parent["turn_id"] != entry.get("turn_id")
                    or parent["scope"]["profile_id"] != self.work_profile_id):
                return None
            return {"client_message_id": marker.client_message_id, "operation_id": identity,
                    "thread_id": entry["thread_id"], "workstream_id": self.active_workstream_id,
                    "integration_deferred": marker.integration_deferred or
                        workspace.get("workspace_relation") == "source_ahead"}
        except (AppServerError, OSError, ValueError, TypeError):
            return None

    def _project_work_continuation(self, service, *, require_connected=True):
        try:
            workspace = service.workspace.status()
            if (not workspace.get("ok") or not workspace.get("prepared")
                    or not workspace.get("project_binding_ready")
                    or workspace.get("project_migration_required") or workspace.get("remotes")
                    or workspace.get("project_workstream_id") != self.active_workstream_id):
                return None
            marker = self.deferred_integration_store.verify_owned(
                workstream_id=self.active_workstream_id, workspace_status=workspace,
                allow_source_ahead=True, project_workspace=True)
            session = service.hub.snapshot()
            if ((require_connected and not session.get("connected")) or session.get("turn_busy")
                    or session.get("active_turn") or self._has_uncertain_delivery(session)):
                return None
            entry = next((e for e in session.get("messages", [])
                          if e.get("client_message_id") == marker.client_message_id), None)
            if (not entry or entry.get("status") not in {"interrupted", "completed"}
                    or (entry.get("status") == "interrupted" and entry.get("terminal_confirmed") is not True)
                    or entry.get("recovery_required") or not entry.get("turn_id")
                    or entry.get("thread_id") != session.get("thread_id")):
                return None
            from app.communication.human_adam_work import WorkStore, operation_id
            identity = operation_id(self.active_workstream_id, marker.client_message_id)
            parent = WorkStore(self.state_path.parent / "owned_work").load(identity)
            if (not parent or parent["lifecycle_state"] != entry["status"]
                    or parent["delivery_state"] != "confirmed"
                    or parent["thread_id"] != entry["thread_id"] or parent["turn_id"] != entry["turn_id"]
                    or parent["scope"]["profile_id"] != self.work_profile_id
                    or parent["scope"]["workstream_id"] != self.active_workstream_id):
                return None
            return {"client_message_id":marker.client_message_id, "operation_id":identity,
                    "thread_id":entry["thread_id"], "workstream_id":self.active_workstream_id,
                    "integration_deferred":True,
                    "continuation_kind":"interrupted" if entry["status"] == "interrupted" else "completed_wip"}
        except (AppServerError, OSError, ValueError, TypeError, KeyError):
            return None

    def _send_reserved(self, service: HumanAdamService, **kwargs: Any) -> dict[str, Any]:
        if self.project_workspaces is not None and kwargs.get("write_intent") is True:
            with self.project_workspaces.write_lease(self.active_workstream_id):
                return self._send_reserved_in_workspace(service, **kwargs)
        return self._send_reserved_in_workspace(service, **kwargs)

    def _send_reserved_in_workspace(self, service: HumanAdamService, **kwargs: Any) -> dict[str, Any]:
        previous_client_id = kwargs.pop("continue_from_client_message_id", "")
        continuing = None
        previous_marker = None
        if previous_client_id:
            continuing = self._interrupted_work_continuation(service)
            if (kwargs.get("write_intent") is not True or continuing is None
                    or continuing["client_message_id"] != previous_client_id):
                raise AppServerError("Zastavená práce nebo její změny už neodpovídají potvrzenému pokračování.")
        workspace_synced = False if continuing else self._sync_clean_active_workspace_from_main(
            service=service, advisory=kwargs.get("write_intent") is not True
        )
        observed_code_stamp = str(
            kwargs.pop("observed_code_stamp", "") or ""
        )
        active_id = self.work_profile_id
        lazy_id = self.active_lazy_workstream_id
        write_intent = kwargs.pop("write_intent", False) is True
        writable = False
        state = "not_requested"
        control_source = "one_turn_direct_main_authorization"
        control_owner = "none"
        integration_deferred = False
        if write_intent:
            if lazy_id:
                self._assert_one_turn_writable_lazy_workstream(lazy_id)
            integration_deferred = continuing["integration_deferred"] if continuing else self._assert_one_turn_write_ready(
                service=service,
                active_id=active_id,
                lazy_id=lazy_id,
            )
            writable = True
            state = (
                "authorized_isolated_source_wip"
                if integration_deferred
                else "authorized_once"
            )
            if integration_deferred:
                control_source = "one_turn_isolated_source_wip_authorization"
            control_owner = active_id
        control_lines = [
            "[DEVELOPMENT_CONTROL]",
            f"source={control_source}",
            f"profile_id={active_id}",
            f"lease_state={state}",
            f"lease_owner_id={control_owner}",
            f"writable={'true' if writable else 'false'}",
            f"integration_deferred={'true' if integration_deferred else 'false'}",
        ]
        if self.project_workspaces is not None:
            control_lines.extend(("workspace_scope=project_owned",
                "workspace_workstream_id=" + self.active_workstream_id,
                "rule=Use this project's own workspace and recorded base. Changes in other copies "
                "or source main do not block this authorized edit. Never sync/reset/rebase preserved "
                "work or run legacy direct-main integration; controlled integration is a separate step."))
        if continuing:
            control_lines.extend(("continuing_interrupted_work=true",
                "rule=Continue the same explicitly resumed work with its preserved edits. "
                "Do not restart already completed external actions or switch to an unrelated task."))
        control_lines.extend(
            self.trusted_external_generation_consent.development_control_lines(
                registered_capability_ids=tuple(
                    record.capability_id
                    for record in all_capabilities()
                    if record.risk == RiskLevel.EXTERNAL_GENERATION
                )
            )
        )
        capability_metadata = self.workstream_backends.binding(
            self.active_workstream_id
        ).record.capabilities
        archive_root = private_archive_root(
            capability_metadata,
            project_root=service.workspace.canonical_project_root,
        )
        if archive_root is not None:
            control_lines.extend(
                (
                    f"workspace_writable={'true' if writable else 'false'}",
                    "private_archive_access=read_diagnose_and_explicit_single_edit",
                    f"private_archive_root={archive_root}",
                    "private_archive_confirmation_required="
                    + ",".join(
                        capability_metadata.private_archive_confirmation_required
                    ),
                    "rule=When workspace_writable=false, do not change workspace files "
                    "or Git. The only write exception is one explicitly requested, "
                    "non-destructive card edit under private_archive_root through "
                    "app.article_archive. Never bypass confirmation gates.",
                )
            )
        else:
            canonical_private_root = service.workspace.canonical_private_root
            if capability_metadata.source_data_read_only:
                control_lines.extend(
                    (
                        f"workspace_writable={'true' if writable else 'false'}",
                        "canonical_private_access=read_only",
                        f"canonical_private_root={canonical_private_root}",
                        "canonical_private_confirmation_required=none",
                        "rule=Development authorization applies only to project code, "
                        "tests, Git-safe memory and Git. Never change or delete source "
                        "user data under canonical_private_root, even when "
                        "workspace_writable=true. Never copy private content into Git, "
                        "logs, handoff or TVBCP.",
                    )
                )
                private_backend = service.private_capability_backend
                if isinstance(private_backend, JanickaR2Backend):
                    control_lines.extend(
                        private_backend.development_control_lines()
                    )
            else:
                control_lines.extend(
                    (
                        f"workspace_writable={'true' if writable else 'false'}",
                        "canonical_private_access=read_diagnose_and_explicit_single_edit",
                        f"canonical_private_root={canonical_private_root}",
                        "canonical_private_confirmation_required="
                        "delete,bulk_change,external_send,secret_operation,system_change",
                        "rule=When workspace_writable=false, do not change workspace files "
                        "or Git. One clearly requested, non-destructive private edit under "
                        "canonical_private_root remains allowed. Read and diagnose this "
                        "canonical root directly; never infer its absence from the isolated "
                        "workspace. Never copy private content into Git, logs, handoff or TVBCP.",
                    )
                )
            if integration_deferred:
                control_lines.extend(
                    (
                        "rule=You may edit and test only inside the isolated workspace.",
                        "rule=The source main has terminal WIP. Do not run git add, "
                        "commit, checkpoint, push, merge, rebase, reset or deployment. "
                        "Leave successful changes uncommitted for a later conflict audit.",
                    )
                )
            else:
                control_lines.append(
                    "rule=When writable=false, do not change workspace files or Git. "
                    "Explicit private and local_file_access exceptions remain separate."
                )
        if not writable:
            control_lines.append("advisory_base=recorded_workspace_head; source changes do not authorize workspace edits")
        control_lines.extend(interactive_file_access(
            service.workspace.canonical_project_root
        ).bound_to(service.sandbox_policy).control_lines())
        control_lines.append("[/DEVELOPMENT_CONTROL]")
        live_status_block = workstream_live_status_model_block(
            self.workstream_live_status(
                observed_code_stamp=observed_code_stamp
            )
        )
        completion_status_block = completion_status_model_block(
            self.last_step_completion_status()
        )
        development_control_block = (
            live_status_block
            + "\n\n"
            + completion_status_block
            + "\n\n"
            + "\n".join(control_lines)
        )
        completion_instruction = automatic_completion_instruction(
            writable=writable,
            integration_deferred=integration_deferred,
        )
        if completion_instruction:
            development_control_block = (
                development_control_block + "\n\n" + completion_instruction
            )
        user_text = str(kwargs.get("text") or "")
        publication_authorized = explicit_publish_and_deploy_command(user_text)
        operation_instruction = automatic_operation_instruction(
            workstream_id=self.active_workstream_id,
            production_deployment_target=(
                capability_metadata.production_deployment_target
            ),
            publication_authorized=publication_authorized,
        )
        if operation_instruction:
            development_control_block = (
                development_control_block + "\n\n" + operation_instruction
            )
        client_message_id = str(kwargs.get("client_message_id") or "").strip()
        if writable:
            workspace_before_turn = service.workspace.status()
            self.completion_status_store.begin(
                workstream_id=self.active_workstream_id,
                client_message_id=client_message_id,
                base_head=str(workspace_before_turn.get("head") or ""),
            )
        ownership_started = bool(
            write_intent
            and (
                self.project_workspaces is not None or active_id == "human_adam"
                or (bool(lazy_id) and active_id == lazy_id)
            )
        )
        if ownership_started:
            if continuing:
                observer = kwargs.get("work_observer")
                if observer is not None:
                    observer.store.change(observer.identity, observer.owner, "work_continued",
                                          fields={"continuation_of": continuing["operation_id"]})
                previous_marker = self.deferred_integration_store.continue_interrupted(
                    workstream_id=self.active_workstream_id, previous_client_id=previous_client_id,
                    client_message_id=client_message_id, workspace_status=service.workspace.status(),
                    **({"project_workspace":True} if self.project_workspaces else {}))
            else:
                self.deferred_integration_store.begin(
                    workstream_id=self.active_workstream_id,
                    client_message_id=client_message_id,
                    workspace_status=service.workspace.status(),
                    integration_deferred=integration_deferred,
                    **({"project_workspace":True} if self.project_workspaces else {}),
                )
        from app.simple_development_portal import control_block
        delegation_token = None
        try:
            delegation_token = self.simple_development_portal.issue(
                manager=self, service=service, workstream_id=self.active_workstream_id,
                client_message_id=client_message_id, writable=writable,
            )
            development_control_block += control_block(delegation_token)
            result = service.send(
                **kwargs,
                development_control_block=development_control_block,
                advisory=not writable,
                **({"preserve_interrupted_workspace": True} if continuing else {}),
            )
        except Exception:
            if writable:
                try:
                    session = service.hub.snapshot()
                    uncertain = self._has_uncertain_delivery(session)
                    self.completion_status_store.update(
                        workstream_id=self.active_workstream_id,
                        client_message_id=client_message_id,
                        state=(
                            COMPLETION_DELIVERY_UNCERTAIN
                            if uncertain
                            else TURN_FAILED
                        ),
                        failure_code=(
                            "delivery_uncertain"
                            if uncertain
                            else "turn_failed"
                        ),
                    )
                except (
                    HumanAdamCompletionStatusError,
                    OSError,
                    TypeError,
                    ValueError,
                ):
                    pass
            if ownership_started:
                try:
                    session = service.hub.snapshot()
                    if previous_marker and not any(e.get("client_message_id") == client_message_id
                                                   for e in session.get("messages", [])):
                        self.deferred_integration_store.cancel_undispatched_continuation(
                            previous_marker, client_message_id=client_message_id,
                            workspace_status=service.workspace.status())
                    elif self._has_uncertain_delivery(session):
                        self.deferred_integration_store.mark_delivery_unknown(
                            workstream_id=self.active_workstream_id,
                            client_message_id=client_message_id,
                            workspace_status=service.workspace.status(),
                        )
                    elif previous_marker and service.workspace.status().get("dirty"):
                        self.deferred_integration_store.finalize(
                            workstream_id=self.active_workstream_id, client_message_id=client_message_id,
                            workspace_status=service.workspace.status(), completion=None)
                    else:
                        self.deferred_integration_store.clear(
                            client_message_id=client_message_id,
                        )
                except (DeferredIntegrationError, OSError, TypeError, ValueError):
                    pass
            raise
        finally:
            self.simple_development_portal.revoke(delegation_token)
        interrupted = result.get("entry") or {}
        if interrupted.get("status") == "interrupted" and interrupted.get("terminal_confirmed") is True:
            if writable:
                self.completion_status_store.update(workstream_id=self.active_workstream_id,
                    client_message_id=client_message_id, state=TURN_FAILED, failure_code="turn_failed")
            if ownership_started:
                workspace = service.workspace.status()
                if workspace.get("dirty"):
                    self.deferred_integration_store.finalize(workstream_id=self.active_workstream_id,
                        client_message_id=client_message_id, workspace_status=workspace, completion=None)
                else:
                    self.deferred_integration_store.clear(client_message_id=client_message_id)
            return {**result, "workspace_synced": workspace_synced,
                    "automatic_operation": {"state": "interrupted", "attempted": False},
                    "automatic_completion": {"state": "interrupted", "attempted": False}}
        transient_images = result.pop("_generated_images", [])
        delivered_entry = result.get("entry")
        image_import = import_completed_generated_images(
            service=self,
            client_message_id=client_message_id,
            request_text=(
                str(delivered_entry.get("user_text") or "")
                if isinstance(delivered_entry, dict)
                else ""
            ),
            generated_images=transient_images,
        )
        completed = self._complete_successful_turn(
            service=service,
            active_id=active_id,
            writable=writable,
            integration_deferred=integration_deferred,
            ownership_started=ownership_started,
            client_message_id=client_message_id,
            publication_authorized=publication_authorized,
            production_deployment_target=(
                capability_metadata.production_deployment_target
            ),
            result=result,
        )
        return {
            **completed,
            "workspace_synced": workspace_synced,
            "image_import": image_import,
        }

    def _sync_clean_active_workspace_from_main(
        self,
        *,
        service: HumanAdamService,
        advisory: bool = False,
    ) -> bool:
        """Fast-forward clean work only; advisory work may use the recorded base."""

        workspace = service.workspace.status()
        if self.project_workspaces is not None:
            return False  # Each project keeps its recorded base until controlled integration.
        if not workspace.get("source_update_available"):
            return False
        session = service.hub.snapshot()
        if session.get("turn_busy") or session.get("active_turn"):
            raise SessionBusyError(
                "Workspace nelze aktualizovat během aktivního tahu Adama."
            )
        if self._has_uncertain_delivery(session):
            raise SessionBusyError(
                "Workspace nelze aktualizovat, dokud není vyřešené nejisté doručení."
            )
        if advisory and workspace.get("workspace_relation") == "source_ahead" and (
            workspace.get("dirty") or workspace.get("local_checkpoint_ahead")
            or int(workspace.get("source_pending_changes") or 0) > 0
        ):
            return False
        if int(workspace.get("source_pending_changes") or 0) > 0:
            raise AppServerError(
                "Zdrojový main má pracovní změny; aktivní profil nyní nelze "
                "bezpečně aktualizovat."
            )
        self._assert_target_workspace(workspace)
        if workspace.get("workspace_relation") != "source_ahead":
            raise AppServerError(
                "Aktivní workspace není v jednoznačném stavu pro automatickou "
                "synchronizaci."
            )
        workspace = service.workspace.sync_from_main(confirmed=True)
        self._assert_target_workspace(workspace)
        if (
            workspace.get("source_update_available")
            or workspace.get("workspace_relation") != "aligned"
        ):
            raise AppServerError(
                "Aktivní workspace se nepodařilo bezpečně synchronizovat s main."
            )
        return True

    def _assert_one_turn_write_ready(
        self,
        *,
        service: HumanAdamService,
        active_id: str,
        lazy_id: str,
    ) -> bool:
        if lazy_id:
            self._assert_one_turn_writable_lazy_workstream(lazy_id)
            if self.workstream_memory is None:
                raise AppServerError(
                    "Pracovní proud nemá kanonickou paměť pro bezpečný checkpoint."
                )
            memory_binding = self.workstream_memory.binding(lazy_id)
            if memory_binding.workstream_id != self.active_workstream_id:
                raise AppServerError(
                    "Aktivní pracovní proud nemá konzistentní kanonickou vazbu."
                )
        else:
            binding = self.workstream_backends.binding(self.active_workstream_id)
            adapter = binding.compatibility_adapter
            if adapter is None or adapter.profile_id != active_id:
                raise AppServerError(
                    "Aktivní pracovní proud nemá konzistentní direct-main adaptér."
                )

        session = service.hub.snapshot()
        if not session.get("connected"):
            raise AppServerError("Nejdřív výslovně připoj Human–Adam.")
        if session.get("turn_busy") or session.get("active_turn"):
            raise SessionBusyError("Vývoj nelze zahájit během aktivního tahu Adama.")
        if self._has_uncertain_delivery(session):
            raise SessionBusyError(
                "Vývoj nelze zahájit, dokud není vyřešené nejisté doručení."
            )

        active_workspace = service.workspace.status()
        if self.project_workspaces is not None:
            if (not active_workspace.get("ok") or not active_workspace.get("project_binding_ready")
                    or active_workspace.get("project_workstream_id") != self.active_workstream_id
                    or active_workspace.get("head") != active_workspace.get("project_base_head")
                    or active_workspace.get("project_migration_required")):
                raise AppServerError("Projektová kopie vyžaduje ověření vlastnictví nebo migrace WIP.")
            if active_workspace.get("dirty"):
                raise AppServerError("Pro vlastní rozpracovanou práci použij ověřené Pokračovat ve vývoji.")
            if active_workspace.get("workspace_relation") not in {"aligned", "source_ahead"}:
                raise AppServerError("Projektový základ se rozešel s main; vyžaduje řízené začlenění.")
            return True
        self._assert_target_workspace(active_workspace)
        if int(active_workspace.get("source_pending_changes") or 0) > 0:
            if active_id != "human_adam" or lazy_id:
                raise AppServerError(
                    "Main má pracovní změny; jednorázový vývoj zůstává uzamčený."
                )
            self._assert_isolated_source_wip_write_ready(
                active_workspace=active_workspace,
            )
            return True

        self._sync_clean_source_ahead_workspaces_for_one_turn()

        active_workspace = service.workspace.status()
        self._assert_target_workspace(active_workspace)
        if int(active_workspace.get("source_pending_changes") or 0) > 0:
            raise AppServerError(
                "Main má pracovní změny; jednorázový vývoj zůstává uzamčený."
            )
        if active_workspace.get("workspace_relation") != "aligned":
            raise AppServerError(
                "Aktivní workspace není synchronní s main; před vývojem jej bezpečně synchronizuj."
            )

        for row in self._development_workspace_rows():
            blocker = self._row_blocker(row)
            if blocker:
                raise AppServerError("Jednorázový vývoj blokuje workspace: " + blocker)
            if int(row.get("source_pending_changes") or 0) > 0:
                raise AppServerError(
                    f"Main má pracovní změny viditelné z workspace {row['label']}; vývoj zůstává uzamčený."
                )
            if row.get("workspace_relation") != "aligned":
                raise AppServerError(
                    f"Workspace {row['label']} není synchronní s main; vývoj zůstává uzamčený."
                )
        return False

    def reclassify_last_clean_failed_turn_as_no_changes(
        self,
        *,
        confirmed: bool,
    ) -> dict[str, Any]:
        """Reclassify one proven clean advisory turn without erasing its audit trail."""

        if not confirmed:
            raise AppServerError(
                "Překlasifikace čistého poradního tahu vyžaduje výslovné potvrzení."
            )
        with self.profile_operation() as service:
            self._assert_all_profile_sessions_idle()
            workstream_id = self.active_workstream_id
            record = self.completion_status_store.load(
                workstream_id=workstream_id
            )
            if (
                record is None
                or record.state != TURN_FAILED
                or record.failure_code != "turn_failed"
                or record.checkpoint_head
            ):
                raise AppServerError(
                    "Poslední stav není čistý neúspěšný tah vhodný k překlasifikaci."
                )
            workspace = service.workspace.status()
            if (
                workspace.get("ok") is not True
                or workspace.get("prepared") is not True
                or bool(workspace.get("dirty"))
                or int(workspace.get("source_pending_changes") or 0) != 0
                or workspace.get("workspace_relation") not in {"aligned", "source_ahead"}
                or bool(workspace.get("local_checkpoint_ahead"))
                or bool(workspace.get("local_checkpoint_preserved"))
                or int(workspace.get("local_commit_count") or 0) != 0
            ):
                raise AppServerError(
                    "Workspace není čistý; poradní tah nelze bezpečně překlasifikovat."
                )
            session = service.hub.snapshot()
            messages = session.get("messages")
            entry = (
                next(
                    (
                        item
                        for item in messages
                        if isinstance(item, dict)
                        and item.get("client_message_id") == record.client_message_id
                    ),
                    None,
                )
                if isinstance(messages, list)
                else None
            )
            if (
                not isinstance(entry, dict)
                or entry.get("status") != "completed"
                or entry.get("delivery_confirmed") is not True
                or bool(entry.get("recovery_required"))
            ):
                raise AppServerError(
                    "Původní tah nemá úplný důkaz bezpečného doručení."
                )
            answer = entry.get("answer")
            if (
                parse_turn_completion(answer).state != "absent"
                or parse_human_adam_operation(answer).state != "absent"
            ):
                raise AppServerError(
                    "Původní tah obsahuje dokončovací nebo provozní účtenku."
                )
            job = self.completion_job_store.load()
            if (
                job is not None
                and job.client_message_id == record.client_message_id
                and job.state in ACTIVE_COMPLETION_JOB_STATES
            ):
                raise AppServerError(
                    "Dokončovací job tohoto tahu je stále aktivní."
                )
            updated = self.completion_status_store.update(
                workstream_id=workstream_id,
                client_message_id=record.client_message_id,
                state=NO_CHANGES_COMPLETED,
                failure_code="",
                answer_persisted=record.answer_persisted,
            )
        return {
            "ok": True,
            "state": updated.state,
            "workstream_id": updated.workstream_id,
            "workspace_verified": True,
            "delivery_verified": True,
            "audit_preserved": True,
        }

    def _assert_isolated_source_wip_write_ready(
        self,
        *,
        active_workspace: dict[str, Any],
    ) -> None:
        """Allow only isolated edits while terminal WIP keeps integration locked."""

        if active_workspace.get("workspace_relation") != "aligned":
            raise AppServerError(
                "Main má pracovní změny a aktivní workspace není zarovnaný s "
                "posledním commitem; izolovaný vývoj zůstává uzamčený."
            )
        for row in self._development_workspace_rows():
            blocker = self._row_blocker(row)
            if blocker:
                raise AppServerError("Izolovaný vývoj blokuje workspace: " + blocker)
            if row.get("workspace_relation") != "aligned":
                raise AppServerError(
                    f"Workspace {row['label']} není zarovnaný s posledním commitem; "
                    "izolovaný vývoj zůstává uzamčený."
                )

    def _sync_clean_source_ahead_workspaces_for_one_turn(self) -> None:
        rows = self._development_workspace_rows()
        for row in rows:
            blocker = self._row_blocker(row)
            if blocker:
                raise AppServerError("Jednorázový vývoj blokuje workspace: " + blocker)
            if int(row.get("source_pending_changes") or 0) > 0:
                raise AppServerError(
                    f"Main má pracovní změny viditelné z workspace {row['label']}; "
                    "vývoj zůstává uzamčený."
                )
            if row.get("workspace_relation") not in {"aligned", "source_ahead"}:
                raise AppServerError(
                    f"Workspace {row['label']} není v bezpečném stavu pro "
                    "jednorázový vývoj."
                )

        for row in rows:
            if row.get("workspace_relation") != "source_ahead":
                continue
            profile = self.profiles[str(row["id"])]
            profile_service = profile["service"]
            session = profile_service.hub.snapshot()
            if session.get("turn_busy") or session.get("active_turn"):
                raise SessionBusyError(
                    f"Workspace {row['label']} nelze před vývojem synchronizovat "
                    "během aktivního tahu Adama."
                )
            if self._has_uncertain_delivery(session):
                raise SessionBusyError(
                    f"Workspace {row['label']} nelze před vývojem synchronizovat, "
                    "dokud není vyřešené nejisté doručení."
                )

            workspace = profile_service.workspace.status()
            self._assert_target_workspace(workspace)
            if int(workspace.get("source_pending_changes") or 0) > 0:
                raise AppServerError(
                    f"Main má pracovní změny viditelné z workspace {row['label']}; "
                    "vývoj zůstává uzamčený."
                )
            relation = str(workspace.get("workspace_relation") or "unknown")
            if relation == "aligned":
                continue
            if relation != "source_ahead":
                raise AppServerError(
                    f"Workspace {row['label']} se během kontroly změnil; "
                    "vývoj zůstává uzamčený."
                )
            workspace = profile_service.workspace.sync_from_main(confirmed=True)
            self._assert_target_workspace(workspace)
            if workspace.get("workspace_relation") != "aligned":
                raise AppServerError(
                    f"Workspace {row['label']} se nepodařilo bezpečně "
                    "synchronizovat s main."
                )

    @staticmethod
    def _completion_answer(visible_answer: str, note: str) -> str:
        clean_answer = str(visible_answer or "").strip()
        clean_note = str(note or "").strip()
        if clean_answer and clean_note:
            return f"{clean_answer}\n\n—\n{clean_note}"
        return clean_answer or clean_note

    @staticmethod
    def _store_completed_answer(
        *,
        service: HumanAdamService,
        entry: dict[str, Any],
        answer: str,
    ) -> bool:
        client_message_id = str(entry.get("client_message_id") or "")
        entry["answer"] = answer
        if client_message_id:
            try:
                service.hub.replace_completed_answer(
                    client_message_id=client_message_id,
                    answer=answer,
                )
                return True
            except (SessionHubError, OSError, ValueError):
                return False
        return False

    def _completion_checkpoint(
        self,
        *,
        service: HumanAdamService,
        active_id: str,
        metadata: TurnCompletionMetadata,
        idempotency_key: str = "",
    ) -> dict[str, Any]:
        if self.project_workspaces is not None:
            raise AppServerError("Projektový checkpoint čeká na řízené začlenění; změny zůstávají v jeho kopii.")
        lazy_id = self.active_lazy_workstream_id
        if lazy_id:
            if (
                active_id != lazy_id
                or self.workstream_threads is None
                or self.workstream_memory is None
            ):
                raise AppServerError("Aktivní lazy pracovní proud nemá úplný checkpointový backend.")
            self._assert_one_turn_writable_lazy_workstream(lazy_id)
            checkpoint_id = self.workstream_threads.checkpoint_workstream_id()
            if checkpoint_id != lazy_id:
                raise AppServerError("Aktivní lazy pracovní proud se před checkpointem změnil.")
            memory_binding = self.workstream_memory.binding(lazy_id)
            binding_id = memory_binding.workstream_id
            handoff_path = memory_binding.handoff_relative_path
            tvbcp_path = memory_binding.tvbcp_relative_path
            handoff_initial = self.workstream_memory.initial_handoff(memory_binding)
            tvbcp_initial = self.workstream_memory.initial_tvbcp(memory_binding)
            peers = tuple(
                candidate["service"].workspace
                for candidate in self.profiles.values()
                if candidate["service"].workspace.project_root
                != service.workspace.project_root
            )
        else:
            profile = self.profiles[active_id]
            binding = profile.get("workstream_binding")
            if not isinstance(binding, CanonicalWorkstreamBinding):
                raise AppServerError(
                    "Aktivní profil nemá v terminálu zaregistrovaný kanonický pracovní proud."
                )
            memory_binding = (
                self.workstream_memory.binding(binding.workstream_id)
                if self.workstream_memory is not None
                else None
            )
            binding_id = binding.workstream_id
            handoff_path = (
                memory_binding.handoff_relative_path
                if memory_binding is not None
                else binding.handoff_relative_path
            )
            tvbcp_path = (
                memory_binding.tvbcp_relative_path
                if memory_binding is not None
                else binding.tvbcp_relative_path
            )
            handoff_initial = (
                self.workstream_memory.initial_handoff(memory_binding)
                if self.workstream_memory is not None and memory_binding is not None
                else ""
            )
            tvbcp_initial = (
                self.workstream_memory.initial_tvbcp(memory_binding)
                if self.workstream_memory is not None and memory_binding is not None
                else ""
            )
            peers = tuple(
                candidate["service"].workspace
                for profile_id, candidate in self.profiles.items()
                if profile_id != active_id
            )
        return complete_simple_main_checkpoint(
            workspace=service.workspace,
            request=SimpleMainCheckpointRequest(
                workstream_id=binding_id,
                commit_message=metadata.commit_message,
                summary=metadata.summary,
                next_step=metadata.next_step,
                handoff_relative_path=handoff_path,
                tvbcp_relative_path=tvbcp_path,
                handoff_initial_content=handoff_initial,
                tvbcp_initial_content=tvbcp_initial,
                decision=metadata.decision,
                proposed_next_steps=metadata.proposed_next_steps,
                idempotency_key=idempotency_key,
                **self._checkpoint_operational_snapshot(
                    binding_id,
                    service=service,
                ),
            ),
            confirmed=True,
            peer_workspaces=peers,
            defer_remote_push=self.github_batch_mode,
            allow_quick_gate=self.github_batch_mode,
        )

    @staticmethod
    def _completion_job_commit_exists(
        service: HumanAdamService,
        idempotency_key: str,
    ) -> bool:
        trailer = f"Human-Adam-Completion: {idempotency_key}"
        for repo in (service.workspace.workspace_root, service.workspace.source_repo):
            try:
                completed = subprocess.run(
                    [
                        "/usr/bin/git",
                        "-C",
                        str(repo),
                        "log",
                        "--all",
                        "--max-count=100",
                        "--format=%B%x00",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=True,
                )
            except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
                continue
            if any(trailer in body.splitlines() for body in completed.stdout.split("\0")):
                return True
        return False

    @staticmethod
    def _transient_completion_failure(exc: BaseException) -> bool:
        current: BaseException | None = exc
        seen: set[int] = set()
        while current is not None and id(current) not in seen:
            seen.add(id(current))
            if (
                isinstance(current, HumanAdamGateError)
                and current.failure_type in {"gate_timeout", "gate_process_error"}
            ):
                return True
            current = current.__cause__ or current.__context__
        return False

    def _service_for_completion_job(
        self,
        job: HumanAdamCompletionJob,
    ) -> HumanAdamService:
        binding = self.workstream_backends.binding(job.workstream_id)
        adapter = binding.compatibility_adapter
        if adapter is not None:
            if adapter.profile_id != job.profile_id:
                raise HumanAdamCompletionJobError(
                    "Dokončovací úloha neodpovídá pracovnímu profilu."
                )
            return adapter.service
        if self.active_lazy_workstream_id != job.workstream_id:
            raise HumanAdamCompletionJobError(
                "Dokončovací úloha neodpovídá aktivnímu pracovnímu proudu."
            )
        return self._lazy_service(job.workstream_id)

    def _completion_job_answer(
        self,
        *,
        job: HumanAdamCompletionJob,
        note: str,
    ) -> bool:
        try:
            service = self._service_for_completion_job(job)
            entry = {
                "client_message_id": job.client_message_id,
                "answer": job.visible_answer,
            }
            rendered = self._completion_answer(job.visible_answer, note)
            self._completion_rendered_answers[job.client_message_id] = rendered
            return self._store_completed_answer(
                service=service,
                entry=entry,
                answer=rendered,
            )
        except (AppServerError, HumanAdamCompletionJobError, OSError, ValueError):
            return False

    def _finish_completion_job_success(
        self,
        *,
        job: HumanAdamCompletionJob,
        checkpoint: dict[str, Any],
    ) -> dict[str, Any]:
        checkpoint_short = str(checkpoint.get("checkpoint_short") or "")
        all_aligned = checkpoint.get("all_workspaces_aligned") is not False
        alignment_note = (
            "Všechny profilové workspaces jsou čisté a synchronizované."
            if all_aligned
            else "Checkpoint je hotový; jeden čistý profil se dorovná při příštím Připojit."
        )
        deployed = load_completed_simple_main_deployment(
            self.simple_main_deployment_receipt_path,
        )
        deployed_short = str((deployed or {}).get("main_short") or "")
        if deployed_short and deployed_short == checkpoint_short:
            runtime_note = (
                f"Běžící Cockpit je serverově ověřený na stejném commitu "
                f"`{checkpoint_short}`."
            )
        elif deployed_short:
            runtime_note = (
                f"Běžící Cockpit používá commit `{deployed_short}`; nový commit "
                f"`{checkpoint_short}` v něm zatím neběží. Pokud má změna ovlivnit "
                "Cockpit, proveď v panelu Práce jednou audit nasazení do Cockpitu "
                "a jednou potvrzené nasazení."
            )
        else:
            runtime_note = (
                "Běžící verzi Cockpitu nelze serverově potvrdit; Git checkpoint "
                "sám nasazení do Cockpitu nedokládá."
            )
        if checkpoint.get("remote_push_deferred") is True:
            git_note = (
                f"Lokální Git dokončen: commit `{checkpoint_short}` je začleněný "
                f"do main; GitHub push čeká v denním balíčku "
                f"({int(checkpoint.get('pending_remote_commit_count') or 0)} commitů). "
            )
        else:
            git_note = (
                f"Git dokončen: testy prošly, commit `{checkpoint_short}` je "
                "začleněný do main a pushnutý na GitHub. "
            )
        answer_persisted = self._completion_job_answer(
            job=job,
            note=git_note + alignment_note + " " + runtime_note,
        )
        try:
            self.completion_status_store.update(
                workstream_id=job.workstream_id,
                client_message_id=job.client_message_id,
                state=CHECKPOINT_COMPLETED,
                checkpoint_head=str(checkpoint.get("checkpoint_head") or ""),
                answer_persisted=answer_persisted,
                remote_push_deferred=checkpoint.get("remote_push_deferred") is True,
                pending_remote_commit_count=int(
                    checkpoint.get("pending_remote_commit_count") or 0
                ),
            )
            completion_status_persisted = True
        except (
            HumanAdamCompletionStatusError,
            OSError,
            TypeError,
            ValueError,
        ):
            completion_status_persisted = False
        finished = self.completion_job_store.update(
            job,
            state=COMPLETION_JOB_COMPLETED,
            checkpoint_head=str(checkpoint.get("checkpoint_head") or ""),
            failure_code="",
        )
        marker_cleared = True
        if (
            job.profile_id == "human_adam"
            or job.profile_id == job.workstream_id
        ):
            try:
                self.deferred_integration_store.clear(
                    client_message_id=job.client_message_id
                )
            except DeferredIntegrationError:
                marker_cleared = False
        return {
            "state": "completed" if all_aligned else "completed_sync_pending",
            "attempted": True,
            "checkpoint": checkpoint,
            "answer_persisted": answer_persisted,
            "completion_status_persisted": completion_status_persisted,
            "ownership_marker_cleared": marker_cleared,
            "job_state": finished.state,
        }

    def _finish_completion_job_failure(
        self,
        *,
        job: HumanAdamCompletionJob,
        exc: BaseException,
        failure_code: str,
    ) -> dict[str, Any]:
        answer_persisted = self._completion_job_answer(
            job=job,
            note=(
                f"Samoobnovitelné dokončení bylo bezpečně zastaveno: {exc} "
                "Rozpracované změny nebo zachovaný lokální commit zůstaly viditelné."
            ),
        )
        try:
            self.completion_status_store.update(
                workstream_id=job.workstream_id,
                client_message_id=job.client_message_id,
                state=CHECKPOINT_FAILED,
                failure_code="checkpoint_failed",
                answer_persisted=answer_persisted,
            )
            completion_status_persisted = True
        except (
            HumanAdamCompletionStatusError,
            OSError,
            TypeError,
            ValueError,
        ):
            completion_status_persisted = False
        finally:
            self.completion_job_store.update(
                job,
                state=COMPLETION_JOB_FAILED,
                failure_code=failure_code,
            )
        return {
            "state": "failed",
            "attempted": True,
            "message": str(exc),
            "answer_persisted": answer_persisted,
            "completion_status_persisted": completion_status_persisted,
            "job_state": COMPLETION_JOB_FAILED,
        }

    def _execute_completion_job(
        self,
        *,
        operation_already_locked: bool,
    ) -> dict[str, Any] | None:
        lease = self.completion_job_store.acquire_worker_lease()
        if lease is None:
            return None
        operation_acquired = False
        try:
            if not operation_already_locked:
                while not self._closing.is_set():
                    if self._operation_lock.acquire(timeout=0.5):
                        operation_acquired = True
                        break
                if not operation_acquired:
                    return None
            while True:
                job = self.completion_job_store.load()
                if job is None or job.state not in ACTIVE_COMPLETION_JOB_STATES:
                    return None
                service = self._service_for_completion_job(job)
                commit_exists = self._completion_job_commit_exists(
                    service,
                    job.idempotency_key,
                )
                workspace = service.workspace.status()
                if not commit_exists:
                    if (
                        str(workspace.get("head") or "").casefold() != job.base_head
                        or not workspace.get("dirty")
                        or self.completion_fingerprint(service.workspace.workspace_root)
                        != job.workspace_fingerprint
                    ):
                        return self._finish_completion_job_failure(
                            job=job,
                            exc=HumanAdamCompletionJobError(
                                "Workspace už neodpovídá přesnému otisku přijaté práce."
                            ),
                            failure_code="workspace_changed",
                        )
                running = self.completion_job_store.update(
                    job,
                    state=COMPLETION_JOB_RUNNING,
                    attempts=min(2, job.attempts + 1),
                    failure_code="",
                )
                metadata = TurnCompletionMetadata(
                    commit_message=running.commit_message,
                    summary=running.summary,
                    next_step=running.next_step,
                    decision=running.decision,
                    proposed_next_steps=running.proposed_next_steps,
                )
                try:
                    checkpoint = self._completion_checkpoint(
                        service=service,
                        active_id=running.profile_id,
                        metadata=metadata,
                        idempotency_key=running.idempotency_key,
                    )
                except (AppServerError, SessionHubError, OSError, ValueError) as exc:
                    if (
                        self._transient_completion_failure(exc)
                        and running.attempts < 2
                    ):
                        self.completion_job_store.update(
                            running,
                            state=RETRY_WAITING,
                            failure_code="transient_gate_failure",
                        )
                        time.sleep(0.2)
                        continue
                    return self._finish_completion_job_failure(
                        job=running,
                        exc=exc,
                        failure_code=(
                            "transient_retry_exhausted"
                            if self._transient_completion_failure(exc)
                            else "checkpoint_failed"
                        ),
                    )
                return self._finish_completion_job_success(
                    job=running,
                    checkpoint=checkpoint,
                )
        finally:
            if operation_acquired:
                self._operation_lock.release()
            lease.close()

    def _start_completion_worker(self) -> None:
        try:
            job = self.completion_job_store.load()
        except HumanAdamCompletionJobError:
            return
        if job is None or job.state not in ACTIVE_COMPLETION_JOB_STATES:
            return
        with self._completion_worker_lock:
            if self._completion_worker is not None and self._completion_worker.is_alive():
                return
            worker = threading.Thread(
                target=self._execute_completion_job,
                kwargs={"operation_already_locked": False},
                name="human-adam-completion",
                daemon=True,
            )
            self._completion_worker = worker
            worker.start()

    def _schedule_completion_job(
        self,
        *,
        service: HumanAdamService,
        active_id: str,
        client_message_id: str,
        metadata: TurnCompletionMetadata,
        visible_answer: str,
    ) -> dict[str, Any]:
        workspace = service.workspace.status()
        base_head = str(workspace.get("head") or "").strip().casefold()
        fingerprint = self.completion_fingerprint(service.workspace.workspace_root)
        workstream_id = self.active_workstream_id
        key = completion_idempotency_key(
            workstream_id=workstream_id,
            client_message_id=client_message_id,
            base_head=base_head,
            workspace_fingerprint=fingerprint,
        )
        job = self.completion_job_store.create(
            workstream_id=workstream_id,
            profile_id=active_id,
            client_message_id=client_message_id,
            base_head=base_head,
            workspace_fingerprint=fingerprint,
            idempotency_key=key,
            commit_message=metadata.commit_message,
            summary=metadata.summary,
            next_step=metadata.next_step,
            decision=metadata.decision,
            proposed_next_steps=metadata.proposed_next_steps,
            visible_answer=visible_answer,
        )
        pending_note = (
            "Implementace je připravená; server nyní samostatně dokončuje testovací "
            "bránu, checkpoint a začlenění do lokálního main. Úloha přežije restart "
            "Cockpitu a stejný commit nevytvoří podruhé."
        )
        answer_persisted = self._completion_job_answer(job=job, note=pending_note)
        if self.background_completion:
            self._start_completion_worker()
            response = {
                "state": "queued",
                "attempted": False,
                "durable": True,
                "answer_persisted": answer_persisted,
            }
        else:
            completed = self._execute_completion_job(operation_already_locked=True)
            response = completed or {
                "state": "queued",
                "attempted": False,
                "durable": True,
                "answer_persisted": answer_persisted,
            }
        rendered = self._completion_rendered_answers.pop(client_message_id, "")
        if rendered:
            response["rendered_answer"] = rendered
        return response

    def _complete_successful_turn(
        self,
        *,
        service: HumanAdamService,
        active_id: str,
        writable: bool,
        integration_deferred: bool = False,
        ownership_started: bool = False,
        client_message_id: str = "",
        publication_authorized: bool = False,
        production_deployment_target: str = "",
        result: dict[str, Any],
    ) -> dict[str, Any]:
        """Finish a delivered writable turn, or leave its work visibly recoverable."""

        def record_completion_state(
            state: str,
            *,
            checkpoint_head: str = "",
            failure_code: str = "",
            answer_persisted: bool | None = None,
            remote_push_deferred: bool = False,
            pending_remote_commit_count: int = 0,
        ) -> bool:
            if not writable:
                return True
            try:
                self.completion_status_store.update(
                    workstream_id=self.active_workstream_id,
                    client_message_id=client_message_id,
                    state=state,
                    checkpoint_head=checkpoint_head,
                    failure_code=failure_code,
                    answer_persisted=answer_persisted,
                    remote_push_deferred=remote_push_deferred,
                    pending_remote_commit_count=pending_remote_commit_count,
                )
                return True
            except (
                HumanAdamCompletionStatusError,
                OSError,
                TypeError,
                ValueError,
            ):
                return False

        if result.get("duplicate_prevented") is True:
            if ownership_started:
                try:
                    if not service.workspace.status().get("dirty"):
                        self.deferred_integration_store.clear()
                except (DeferredIntegrationError, OSError, TypeError, ValueError):
                    pass
            entry = result.get("entry")
            if isinstance(entry, dict):
                operation = parse_human_adam_operation(entry.get("answer"))
                if operation.state != "absent":
                    answer = self._completion_answer(
                        operation.visible_answer,
                        "Opakovaná zpráva byla rozpoznána; provozní operace se znovu nespustila.",
                    )
                    self._store_completed_answer(service=service, entry=entry, answer=answer)
                    return {
                        **result,
                        "entry": entry,
                        "automatic_operation": {
                            "state": "duplicate_prevented",
                            "attempted": False,
                        },
                        "automatic_completion": {
                            "state": "duplicate_prevented",
                            "attempted": False,
                        },
                    }
                parsed = parse_turn_completion(entry.get("answer"))
                if parsed.state != "absent":
                    answer = self._completion_answer(
                        parsed.visible_answer,
                        "Opakovaná zpráva byla rozpoznána; automatické dokončení se znovu nespustilo.",
                    )
                    self._store_completed_answer(service=service, entry=entry, answer=answer)
            return {
                **result,
                "automatic_completion": {"state": "duplicate_prevented", "attempted": False},
            }
        entry = result.get("entry")
        if not isinstance(entry, dict):
            record_completion_state(
                TURN_FAILED,
                failure_code="turn_failed",
            )
            return {
                **result,
                "automatic_operation": {"state": "unavailable", "attempted": False},
                "automatic_completion": {"state": "unavailable", "attempted": False},
            }
        operation: ParsedHumanAdamOperation = parse_human_adam_operation(
            entry.get("answer")
        )
        if publication_authorized and production_deployment_target == "github_pages":
            operation = ParsedHumanAdamOperation(
                state="valid",
                visible_answer=(
                    operation.visible_answer
                    or str(entry.get("answer") or "").strip()
                ),
                request=HumanAdamOperationRequest(operation_id=MMTX_PAGES_DEPLOY),
            )
        workspace = service.workspace.status()
        dirty = bool(workspace.get("dirty"))
        parsed: ParsedTurnCompletion = parse_turn_completion(entry.get("answer"))
        ownership_record = None
        if ownership_started:
            client_message_id = str(entry.get("client_message_id") or "").strip()
            try:
                if dirty:
                    ownership_record = self.deferred_integration_store.finalize(
                        workstream_id=self.active_workstream_id,
                        client_message_id=client_message_id,
                        workspace_status=workspace,
                        completion=(
                            parsed.metadata
                            if parsed.state == "valid"
                            else None
                        ),
                    )
                else:
                    self.deferred_integration_store.clear(
                        client_message_id=client_message_id,
                    )
            except DeferredIntegrationError as exc:
                note = (
                    f"Zapisovací tah skončil, ale private ownership marker nelze "
                    f"bezpečně dokončit: {exc} Změny zůstaly viditelné a další "
                    f"zápis i integrace zůstávají servisně blokované."
                )
                answer = self._completion_answer(parsed.visible_answer, note)
                answer_persisted = self._store_completed_answer(
                    service=service,
                    entry=entry,
                    answer=answer,
                )
                completion_status_persisted = record_completion_state(
                    CHECKPOINT_FAILED,
                    failure_code="checkpoint_failed",
                    answer_persisted=answer_persisted,
                )
                return {
                    **result,
                    "entry": entry,
                    "automatic_completion": {
                        "state": "ownership_finalize_failed",
                        "attempted": False,
                        "ownership_marker": False,
                        "answer_persisted": answer_persisted,
                        "completion_status_persisted": completion_status_persisted,
                    },
                }
        if operation.state != "absent":
            if dirty:
                note = (
                    "Provozní operace se nespustila: workspace obsahuje pracovní změny. "
                    "Změny zůstaly viditelné a bez checkpointu."
                )
                answer = self._completion_answer(operation.visible_answer, note)
                answer_persisted = self._store_completed_answer(
                    service=service,
                    entry=entry,
                    answer=answer,
                )
                completion_status_persisted = record_completion_state(
                    RECEIPT_MISSING,
                    failure_code="metadata_missing",
                    answer_persisted=answer_persisted,
                )
                return {
                    **result,
                    "entry": entry,
                    "automatic_operation": {
                        "state": "blocked_dirty",
                        "attempted": False,
                        "answer_persisted": answer_persisted,
                    },
                    "automatic_completion": {
                        "state": "metadata_missing",
                        "attempted": False,
                        "completion_status_persisted": completion_status_persisted,
                    },
                }
            if operation.state != "valid" or operation.request is None:
                note = (
                    "Provozní operace se nespustila: "
                    + (operation.error or "chybí platná provozní účtenka.")
                )
                answer = self._completion_answer(operation.visible_answer, note)
                answer_persisted = self._store_completed_answer(
                    service=service,
                    entry=entry,
                    answer=answer,
                )
                completion_status_persisted = record_completion_state(
                    TURN_FAILED,
                    failure_code="turn_failed",
                    answer_persisted=answer_persisted,
                )
                return {
                    **result,
                    "entry": entry,
                    "automatic_operation": {
                        "state": "invalid",
                        "attempted": False,
                        "answer_persisted": answer_persisted,
                    },
                    "automatic_completion": {
                        "state": "not_needed",
                        "attempted": False,
                        "completion_status_persisted": completion_status_persisted,
                    },
                }
            try:
                operation_document = execute_human_adam_operation(
                    operation.request,
                    workstream_id=self.active_workstream_id,
                    publication_authorized=publication_authorized,
                    production_publisher=(
                        lambda: self._publish_active_pages_production(service=service)
                        if production_deployment_target == "github_pages"
                        else None
                    ),
                )
                operation_state = "completed"
            except (HumanAdamOperationError, OSError, TypeError, ValueError):
                operation_document = {"status": "failed", "redacted": True}
                operation_state = "failed"
            safe_json = json.dumps(
                operation_document,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            note = (
                "Provozní operace hlavního backendu:\n\n"
                f"```json\n{safe_json}\n```"
            )
            answer = self._completion_answer(operation.visible_answer, note)
            answer_persisted = self._store_completed_answer(
                service=service,
                entry=entry,
                answer=answer,
            )
            completion_status_persisted = record_completion_state(
                (
                    NO_CHANGES_COMPLETED
                    if operation_state == "completed"
                    else TURN_FAILED
                ),
                failure_code=("" if operation_state == "completed" else "turn_failed"),
                answer_persisted=answer_persisted,
            )
            return {
                **result,
                "entry": entry,
                "automatic_operation": {
                    "state": operation_state,
                    "attempted": True,
                    "operation_id": operation.request.operation_id,
                    "result": operation_document,
                    "answer_persisted": answer_persisted,
                },
                "automatic_completion": {
                    "state": "not_needed",
                    "attempted": False,
                    "completion_status_persisted": completion_status_persisted,
                },
            }
        if not dirty and parsed.state == "absent":
            completion_status_persisted = record_completion_state(
                NO_CHANGES_COMPLETED,
            )
            return {
                **result,
                "automatic_operation": {"state": "not_needed", "attempted": False},
                "automatic_completion": {
                    "state": "no_changes" if writable else "not_needed",
                    "attempted": False,
                    "completion_status_persisted": completion_status_persisted,
                },
            }

        if not dirty:
            note = "Automatické dokončení se nespustilo: tah nezanechal změnu souborů."
            answer = self._completion_answer(parsed.visible_answer, note)
            answer_persisted = self._store_completed_answer(
                service=service,
                entry=entry,
                answer=answer,
            )
            completion_status_persisted = record_completion_state(
                NO_CHANGES_COMPLETED,
                answer_persisted=answer_persisted,
            )
            return {
                **result,
                "entry": entry,
                "automatic_completion": {
                    "state": "no_changes",
                    "attempted": False,
                    "answer_persisted": answer_persisted,
                    "completion_status_persisted": completion_status_persisted,
                },
            }

        if integration_deferred:
            if (parsed.state != "valid" or parsed.metadata is None) and self.project_workspaces is None:
                detail = parsed.error or "Chybí platná dokončovací účtenka."
                note = (
                    f"Změny zůstaly bezpečně v izolovaném workspace a jejich původ "
                    f"je doložený private markerem, ale chybí dokončovací údaje: "
                    f"{detail} Použij potvrzenou recovery v panelu Práce."
                )
                answer = self._completion_answer(parsed.visible_answer, note)
                answer_persisted = self._store_completed_answer(
                    service=service,
                    entry=entry,
                    answer=answer,
                )
                completion_status_persisted = record_completion_state(
                    (
                        RECEIPT_MISSING
                        if parsed.state == "absent"
                        else RECEIPT_INVALID
                    ),
                    failure_code=(
                        "metadata_missing"
                        if parsed.state == "absent"
                        else "metadata_invalid"
                    ),
                    answer_persisted=answer_persisted,
                )
                return {
                    **result,
                    "entry": entry,
                    "automatic_completion": {
                        "state": "deferred_metadata_missing",
                        "attempted": False,
                        "ownership_marker": bool(ownership_record),
                        "metadata_recovery_required": True,
                        "answer_persisted": answer_persisted,
                        "completion_status_persisted": completion_status_persisted,
                    },
                }
            note = ("Změny a testy jsou zachované ve vlastní projektové kopii bez commitu. "
                    "Další práci lze výslovně obnovit i po přepnutí projektu; začlenění do main "
                    "se zařadí přes potvrzenou frontu v panelu Práce." if self.project_workspaces else (
                "Změny a testy zůstaly bezpečně v izolovaném workspace bez commitu. "
                "Zdrojový main obsahuje terminálový WIP; checkpoint, push a začlenění "
                "čekají na čistý main, shodu private ownership markeru a samostatné "
                "potvrzení integrace."
            ))
            answer = self._completion_answer(parsed.visible_answer, note)
            answer_persisted = self._store_completed_answer(
                service=service,
                entry=entry,
                answer=answer,
            )
            completion_status_persisted = record_completion_state(
                COMPLETION_INTEGRATION_DEFERRED,
                failure_code="integration_deferred",
                answer_persisted=answer_persisted,
            )
            return {
                **result,
                "entry": entry,
                "automatic_completion": {
                    "state": "deferred_project_workspace" if self.project_workspaces else "deferred_source_wip",
                    "attempted": False,
                    "ownership_marker": bool(ownership_record),
                    "answer_persisted": answer_persisted,
                    "completion_status_persisted": completion_status_persisted,
                },
            }

        if not writable:
            note = (
                "Automatické dokončení bylo bezpečně zastaveno: tah neměl oprávnění "
                "k zápisu. Změny zůstaly viditelné ve workspace."
            )
            answer = self._completion_answer(parsed.visible_answer, note)
            answer_persisted = self._store_completed_answer(
                service=service,
                entry=entry,
                answer=answer,
            )
            completion_status_persisted = record_completion_state(
                (
                    RECEIPT_MISSING
                    if parsed.state == "absent"
                    else RECEIPT_INVALID
                ),
                failure_code=(
                    "metadata_missing"
                    if parsed.state == "absent"
                    else "metadata_invalid"
                ),
                answer_persisted=answer_persisted,
            )
            return {
                **result,
                "entry": entry,
                "automatic_completion": {
                    "state": "not_authorized",
                    "attempted": False,
                    "answer_persisted": answer_persisted,
                },
            }

        if parsed.state != "valid" or parsed.metadata is None:
            detail = parsed.error or "Chybí platná dokončovací účtenka."
            recovery_note = (
                "jejich původ je doložený private markerem a panel Práce "
                "nabídne potvrzenou recovery."
                if ownership_record is not None
                else "private marker není dostupný; změny zůstávají servisně blokované."
            )
            note = (
                f"Automatický checkpoint byl bezpečně zastaven: {detail} "
                f"Změny zůstaly viditelné, {recovery_note}"
            )
            answer = self._completion_answer(parsed.visible_answer, note)
            answer_persisted = self._store_completed_answer(
                service=service,
                entry=entry,
                answer=answer,
            )
            completion_status_persisted = record_completion_state(
                (
                    RECEIPT_MISSING
                    if parsed.state == "absent"
                    else RECEIPT_INVALID
                ),
                failure_code=(
                    "metadata_missing"
                    if parsed.state == "absent"
                    else "metadata_invalid"
                ),
                answer_persisted=answer_persisted,
            )
            return {
                **result,
                "entry": entry,
                "automatic_completion": {
                    "state": "metadata_missing" if parsed.state == "absent" else "metadata_invalid",
                    "attempted": False,
                    "message": detail,
                    "ownership_marker": bool(ownership_record),
                    "metadata_recovery_required": bool(ownership_record),
                    "answer_persisted": answer_persisted,
                    "completion_status_persisted": completion_status_persisted,
                },
            }

        receipt_status_persisted = record_completion_state(RECEIPT_ACCEPTED)
        if not receipt_status_persisted:
            note = (
                "Automatický checkpoint se nespustil: serverový stav dokončení "
                "nelze bezpečně uložit. Změny zůstaly viditelné ve workspace."
            )
            answer = self._completion_answer(parsed.visible_answer, note)
            answer_persisted = self._store_completed_answer(
                service=service,
                entry=entry,
                answer=answer,
            )
            return {
                **result,
                "entry": entry,
                "automatic_completion": {
                    "state": "completion_status_unavailable",
                    "attempted": False,
                    "answer_persisted": answer_persisted,
                    "completion_status_persisted": False,
                },
            }

        try:
            automatic_completion = self._schedule_completion_job(
                service=service,
                active_id=active_id,
                client_message_id=str(entry.get("client_message_id") or ""),
                metadata=parsed.metadata,
                visible_answer=parsed.visible_answer,
            )
        except (
            AppServerError,
            HumanAdamCompletionJobError,
            SessionHubError,
            OSError,
            ValueError,
        ) as exc:
            note = (
                f"Samoobnovitelné dokončení se nepodařilo bezpečně naplánovat: {exc} "
                "Rozpracované změny nebo zachovaný lokální commit zůstaly viditelné."
            )
            answer = self._completion_answer(parsed.visible_answer, note)
            answer_persisted = self._store_completed_answer(
                service=service,
                entry=entry,
                answer=answer,
            )
            completion_status_persisted = record_completion_state(
                CHECKPOINT_FAILED,
                failure_code="checkpoint_failed",
                answer_persisted=answer_persisted,
            )
            return {
                **result,
                "entry": entry,
                "automatic_completion": {
                    "state": "failed",
                    "attempted": True,
                    "message": str(exc),
                    "answer_persisted": answer_persisted,
                    "completion_status_persisted": completion_status_persisted,
                },
            }
        rendered_answer = str(automatic_completion.get("rendered_answer") or "")
        if rendered_answer:
            entry["answer"] = rendered_answer
        return {
            **result,
            "entry": entry,
            "automatic_completion": {
                key: value
                for key, value in automatic_completion.items()
                if key != "rendered_answer"
            },
        }

    def tvbcp(self) -> dict[str, Any]:
        service = self.active_service
        lazy_id = self.active_lazy_workstream_id
        if not lazy_id:
            return service.tvbcp()
        if self.workstream_memory is None:
            raise AppServerError("Lazy pracovní proud nemá kanonickou paměťovou vazbu.")
        binding = self.workstream_memory.binding(lazy_id)
        return service.tvbcp(
            initial_content=self.workstream_memory.initial_tvbcp(binding),
        )

    def thread_rotation_status(self) -> dict[str, Any]:
        with self.profile_operation() as service:
            return service.thread_rotation_status()

    def rotate_thread(self, **kwargs: Any) -> dict[str, Any]:
        with self.profile_operation() as service:
            return service.rotate_thread(**kwargs)

    def delivery_recovery_status(self) -> dict[str, Any]:
        with self.profile_operation() as service:
            return service.delivery_recovery_status()

    def recover_completed_delivery(self, **kwargs: Any) -> dict[str, Any]:
        with self.profile_operation() as service:
            return service.recover_completed_delivery(**kwargs)

    def workstream_live_status(
        self,
        *,
        observed_code_stamp: str = "",
    ) -> dict[str, Any]:
        """Build one redacted read-only snapshot for UI and later consumers."""

        observed_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        try:
            service = self.active_service
            workstream_id = self.active_workstream_id
        except (AppServerError, SessionHubError, OSError, TypeError, ValueError):
            return build_workstream_live_status(
                workstream_id="unknown",
                observed_at=observed_at,
                source_snapshot={},
                remote_snapshot={},
                workspace_snapshots=(),
            )

        try:
            source_snapshot = service.workspace.status()
        except (AppServerError, OSError, TypeError, ValueError):
            source_snapshot = {}
        try:
            if self.github_batch_mode:
                remote_snapshot = audit_daily_github_batch(
                    source_repo=service.workspace.source_repo,
                    refresh_remote=False,
                )
            else:
                remote_snapshot = audit_clean_main_remote_sync(
                    source_repo=service.workspace.source_repo
                )
        except (AppServerError, OSError, TypeError, ValueError):
            remote_snapshot = {}

        workspace_snapshots: list[dict[str, Any]] = []
        seen_workspaces: set[int] = set()
        candidate_services = [
            service,
            *(
                candidate["service"]
                for candidate in self.profiles.values()
                if isinstance(candidate.get("service"), HumanAdamService)
            ),
        ]
        for candidate_service in candidate_services:
            workspace = candidate_service.workspace
            identity = id(workspace)
            if identity in seen_workspaces:
                continue
            seen_workspaces.add(identity)
            try:
                snapshot = workspace.status()
            except (AppServerError, OSError, TypeError, ValueError):
                snapshot = {}
            workspace_snapshots.append(
                dict(snapshot) if isinstance(snapshot, dict) else {}
            )

        operational = self._checkpoint_operational_snapshot(
            workstream_id,
            service=service,
        ).get("operational_context")
        context = operational if isinstance(operational, dict) else {}
        return build_workstream_live_status(
            workstream_id=workstream_id,
            observed_at=observed_at,
            source_snapshot=(
                source_snapshot if isinstance(source_snapshot, dict) else {}
            ),
            remote_snapshot=(
                remote_snapshot if isinstance(remote_snapshot, dict) else {}
            ),
            workspace_snapshots=tuple(workspace_snapshots),
            deployment_snapshot=(
                context.get("deployment")
                if isinstance(context.get("deployment"), dict)
                else {}
            ),
            runtime_snapshot=(
                context.get("runtime")
                if isinstance(context.get("runtime"), dict)
                else {}
            ),
            session_snapshot=(
                context.get("session")
                if isinstance(context.get("session"), dict)
                else {}
            ),
            server_snapshot={"code_stamp": str(observed_code_stamp or "")},
        )

    def work_review(
        self,
        *,
        observed_code_stamp: str = "",
    ) -> dict[str, Any]:
        work = self.active_service.work_review()
        return {
            **work,
            "github_batch_mode": self.github_batch_mode,
            "workstream_live_status": self.workstream_live_status(
                observed_code_stamp=observed_code_stamp
            ),
            "last_step_completion": self.last_step_completion_status(),
            "pending_integration_audit": self.pending_integration_status(
                work_review=work
            ),
            "development_semaphore": self.development_status(),
            "project_continuity": self.project_continuity_status(),
            "handoff_proposal": self.handoff_proposal_status(work_review=work),
        }

    def _assert_project_integration_available(self):
        if self.project_workspaces is not None:
            raise AppServerError("Projektové změny jsou zachované v jejich vlastní kopii. Řízené začlenění do main je další krok vývoje.")

    @property
    def project_integration_queue(self):
        if self.project_workspaces is None:
            raise AppServerError("Projektová fronta není v tomto režimu dostupná.")
        with self._state_lock:
            if self._project_integration_queue is None:
                from app.communication.project_integration import ProjectIntegrationQueue
                self._project_integration_queue = ProjectIntegrationQueue(self.project_workspaces,
                    memory=self.workstream_memory, completion_callback=self._project_integration_completed)
            return self._project_integration_queue

    def _project_integration_completed(self, job):
        record = self.completion_status_store.load(workstream_id=job['workstream_id'])
        if record is not None and record.client_message_id == job['client_message_id']:
            self.completion_status_store.update(workstream_id=job['workstream_id'],
                client_message_id=job['client_message_id'], state=CHECKPOINT_COMPLETED,
                checkpoint_head=job['checkpoint_head'], remote_push_deferred=True)

    def _request_project_integration(self, *, metadata=None, expected_scope=None):
        with self.profile_operation() as service:
            if not isinstance(expected_scope,dict) or expected_scope.get('workstream_id') != self.active_workstream_id:
                raise AppServerError("Potvrzení patří jinému projektu.")
            previous = self.project_integration_queue.find_scope(expected_scope)
            if previous is not None:
                if metadata is not None and any(previous['request'].get(k) != (list(v) if isinstance(v,tuple) else v)
                                                for k,v in asdict(metadata).items()):
                    raise AppServerError("Stejnému potvrzení už patří jiné dokončovací údaje.")
                if previous['state'] == 'completed':
                    return {"ok":True, "duplicate_prevented":True, "queued":False,
                            "checkpoint_head":previous['checkpoint_head'],
                            "checkpoint_short":previous['checkpoint_head'][:12],
                            "remote_push_deferred":True}
                if previous['state'] in {'preparing','validating','applying'}:
                    return {"ok":True, "duplicate_prevented":True, "queued":True,
                            "integration_job_id":previous['id'], "remote_push_deferred":True}
                if previous['state'] in {'conflict','attention','failed','stale'}:
                    raise AppServerError("Původní integrace vyžaduje kontrolu; její kroky znovu nespouštím.")
            proof = self._project_work_continuation(service, require_connected=False)
            if proof is None:
                raise AppServerError("Chybí přesný potvrzený konec původní práce a její vlastnictví.")
            marker = self.deferred_integration_store.load()
            scope = self._project_integration_scope(proof, marker, retry_of=expected_scope.get('retry_of'))
            if expected_scope != scope:
                raise AppServerError("Projekt nebo potvrzovaná práce se od zobrazení změnily.")
            completion = metadata or marker.completion
            job = self.project_integration_queue.enqueue(workstream_id=self.active_workstream_id,
                proof=proof, metadata=completion, retry_of=expected_scope.get('retry_of'))
            if job['state'] == 'queued':
                self.project_integration_queue.start()
        return {"ok":True, "queued":True, "integration_job_id":job['id'],
                "remote_push_deferred":True, "pending_integration_audit":self._project_pending_status()}

    @staticmethod
    def _project_integration_scope(proof, marker, *, retry_of=None):
        return {**({"retry_of":retry_of} if retry_of else {}),"workstream_id":proof['workstream_id'], "client_message_id":marker.client_message_id,
                "operation_id":proof['operation_id'],
                "revision":hashlib.sha256(json.dumps(asdict(marker),sort_keys=True,ensure_ascii=False).encode()).hexdigest()}

    def _project_pending_status(self):
        try:
            workspace = self.active_service.workspace.status()
            if not workspace.get("ok") or not workspace.get("project_binding_ready"):
                raise AppServerError("Projektová kopie nemá ověřenou identitu.")
            continuation = self._project_work_continuation(self.active_service, require_connected=False)
            pending = bool(workspace.get("dirty"))
            verified = continuation is not None
            job = self.project_integration_queue.current(self.active_workstream_id, workspace)
            marker = self.deferred_integration_store.load() if verified else None
            metadata = marker.completion if marker else None
            fresh_candidate = bool(job and job['state']=='attention' and job.get('reason') in
                {'main_changed_during_validation','release_started_during_validation'})
            available = verified and (job is None or job.get('retry_allowed') or fresh_candidate)
            recover = bool(available and metadata is None)
            integrate = bool(available and metadata is not None)
            return {"ok":True, "read_only":True, "writes_performed":False,
                    "pending":pending, "state":OWNED_WIP_MISSING_METADATA if recover else
                        "ready_for_confirmed_integration" if integrate else
                        "project_integration_"+job['state'] if job else "project_copy_ready",
                    "label":job['label'] if job else "Projektová práce je zachovaná" if pending else "Vlastní projektová kopie",
                    "message":"Potvrzené změny zpracuje trvalá fronta v odděleném kandidátu. Konfliktní práce zůstane zachovaná.",
                    "next_step":"Doplň dokončovací údaje." if recover else "Potvrď zařazení do fronty." if integrate else
                        "Push a nasazení zůstávají samostatně potvrzené." if job and job['state']=='completed' else
                        "Sleduj stav fronty; nejistý krok neopakuj." if job else "Pokračuj podle plánu.",
                    "can_continue":verified and not (job and job.get('active')),
                    "ownership_marker_verified":verified, "ownership_marker_required":True,
                    "requires_service_decision":bool(job and job['state'] in {'attention','conflict','failed','stale'}) or pending and not available and not (job and job.get('active')),
                    "can_integrate":integrate, "can_recover":recover, "metadata_required":recover,
                    "confirmation_text":OWNED_WIP_RECOVERY_CONFIRMATION if recover else DEFERRED_INTEGRATION_CONFIRMATION,
                    "overlap_count":int(job.get('conflict_count') or 0) if job else 0,
                    "overlap_paths":[], "integration_queue":job,
                    "integration_scope":self._project_integration_scope(continuation,marker,retry_of=job['id'] if fresh_candidate else None) if verified else None}
        except (AppServerError, OSError, ValueError, TypeError):
            return {"ok":False, "pending":True, "state":"project_identity_unverified",
                    "can_integrate":False, "can_recover":False, "can_continue":False,
                    "requires_service_decision":True}

    def pending_integration_status(
        self,
        *,
        work_review: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Add profile-level fail-closed checks to the workspace-only audit."""

        if self.project_workspaces is not None:
            return self._project_pending_status()
        try:
            active_id = self.active_profile_id
            if active_id != "human_adam":
                return {
                    "ok": True,
                    "read_only": True,
                    "writes_performed": False,
                    "pending": False,
                    "state": "not_applicable",
                    "label": "Žádný odložený WIP",
                    "message": (
                        "Aktivní pracovní proud používá přímý checkpoint do main."
                    ),
                    "next_step": "Žádná samostatná integrace není potřeba.",
                    "requires_service_decision": False,
                    "overlap_count": 0,
                    "overlap_paths": [],
                }
            review = (
                work_review
                if isinstance(work_review, dict)
                else self.active_service.work_review()
            )
            audit = review.get("pending_integration_audit")
            if not isinstance(audit, dict) or audit.get("ok") is not True:
                raise AppServerError(
                    "Workspace neposkytl ověřený audit čekající integrace."
                )
            result = dict(audit)
            marker = None
            marker_error = ""
            try:
                marker = self.deferred_integration_store.load()
            except DeferredIntegrationError as exc:
                marker_error = str(exc)
            if marker is not None and marker.state == DELIVERY_UNKNOWN:
                return {
                    **result,
                    "pending": True,
                    "state": "blocked_delivery_unknown",
                    "label": "Zapisovací tah má nejisté doručení",
                    "message": (
                        "Provizorní ownership marker existuje, ale dokončení tahu "
                        "nebylo potvrzené."
                    ),
                    "next_step": (
                        "Nic neopakuj ani neintegruj; nejdřív vyřeš nejisté doručení."
                    ),
                    "requires_service_decision": True,
                    "ownership_marker_required": True,
                    "ownership_marker_verified": False,
                    "can_integrate": False,
                    "can_recover": False,
                }
            if marker is not None and marker.state == IN_PROGRESS:
                return {
                    **result,
                    "pending": True,
                    "state": "blocked_turn_interrupted",
                    "label": "Zapisovací tah nemá konečný důkaz",
                    "message": (
                        "Provizorní ownership marker zůstal ve stavu probíhajícího tahu."
                    ),
                    "next_step": (
                        "Nic neopakuj ani neintegruj; nejdřív proveď servisní kontrolu relace."
                    ),
                    "requires_service_decision": True,
                    "ownership_marker_required": True,
                    "ownership_marker_verified": False,
                    "can_integrate": False,
                    "can_recover": False,
                }
            if result.get("pending") is not True:
                return {
                    **result,
                    "ownership_marker_required": True,
                    "ownership_marker_verified": False,
                    "can_integrate": False,
                    "can_recover": False,
                }
            foreign_blockers = self._foreign_wip_blockers(active_id)
            if foreign_blockers:
                return {
                    **result,
                    "state": "blocked_foreign_wip",
                    "label": "Integraci blokuje cizí WIP",
                    "message": "Jiný profil má rozpracovanou nebo neověřenou práci.",
                    "next_step": "Nejdřív bezpečně vyřeš cizí WIP; nic neintegruj.",
                    "requires_service_decision": True,
                    "foreign_blocker_count": len(foreign_blockers),
                    "ownership_marker_required": True,
                    "ownership_marker_verified": False,
                    "can_integrate": False,
                    "can_recover": False,
                }
            if result.get("state") != "ready_for_confirmed_integration":
                return {
                    **result,
                    "ownership_marker_required": True,
                    "ownership_marker_verified": False,
                    "can_integrate": False,
                    "can_recover": False,
                }
            workspace_status = self.active_service.workspace.status()
            continuation = self._interrupted_work_continuation(self.active_service)
            if continuation is not None:
                return {**result, "state": "owned_interrupted_work", "pending": True,
                        "label": "Práce je zastavená, změny jsou zachované",
                        "message": "Zastavený tah má potvrzený konec a odpovídající vlastnictví rozpracovaných změn.",
                        "next_step": "Použij Pokračovat ve vývoji a napiš navazující pokyn.",
                        "requires_service_decision": False, "ownership_marker_required": True,
                        "ownership_marker_verified": True, "metadata_required": False,
                        "can_integrate": False, "can_recover": False, "can_continue": True}
            if marker is not None and marker.state == OWNED_WIP_MISSING_METADATA:
                try:
                    self.deferred_integration_store.verify_owned(
                        workstream_id=self.active_workstream_id,
                        workspace_status=workspace_status,
                        allowed_states=frozenset({OWNED_WIP_MISSING_METADATA}),
                    )
                except DeferredIntegrationError as exc:
                    return {
                        **result,
                        "state": "blocked_ownership_mismatch",
                        "label": "Ownership marker neodpovídá aktuálnímu WIP",
                        "message": str(exc),
                        "next_step": (
                            "Nic neintegruj; změna základu nebo fingerprintu "
                            "vyžaduje servisní rozhodnutí."
                        ),
                        "requires_service_decision": True,
                        "ownership_marker_required": True,
                        "ownership_marker_verified": False,
                        "can_integrate": False,
                        "can_recover": False,
                    }
                return {
                    **result,
                    "state": OWNED_WIP_MISSING_METADATA,
                    "label": "WIP je bezpečně vlastněný, chybí dokončovací údaje",
                    "message": (
                        "Private marker vznikl před zapisovacím tahem a odpovídá "
                        "přesnému WIP; model pouze vynechal dokončovací účtenku."
                    ),
                    "next_step": (
                        "Doplň git-safe název, souhrn a další krok a použij "
                        "samostatně potvrzenou recovery bránu."
                    ),
                    "requires_service_decision": False,
                    "ownership_marker_required": True,
                    "ownership_marker_verified": True,
                    "metadata_required": True,
                    "can_integrate": False,
                    "can_recover": True,
                    "confirmation_text": OWNED_WIP_RECOVERY_CONFIRMATION,
                }
            try:
                self.deferred_integration_store.verify(
                    workstream_id=self.active_workstream_id,
                    workspace_status=workspace_status,
                )
            except DeferredIntegrationError as exc:
                return {
                    **result,
                    "state": "blocked_ownership_unverified",
                    "label": "Chybí ověřený původ odloženého WIP",
                    "message": marker_error or str(exc),
                    "next_step": (
                        "Použij servisní rozhodnutí; bez shodného private markeru "
                        "nic neintegruj."
                    ),
                    "requires_service_decision": True,
                    "ownership_marker_required": True,
                    "ownership_marker_verified": False,
                    "can_integrate": False,
                    "can_recover": False,
                }
            return {
                **result,
                "message": (
                    "Main je čistý, workspace stojí na společném commitu a private "
                    "ownership marker odpovídá přesnému WIP."
                ),
                "next_step": "Použij samostatně potvrzenou integrační bránu.",
                "ownership_marker_required": True,
                "ownership_marker_verified": True,
                "can_integrate": True,
                "can_recover": False,
                "confirmation_text": DEFERRED_INTEGRATION_CONFIRMATION,
            }
        except (AppServerError, OSError, TypeError, ValueError) as exc:
            return {
                "ok": False,
                "read_only": True,
                "writes_performed": False,
                "pending": False,
                "state": "audit_unavailable",
                "label": "Audit čekající integrace není dostupný",
                "message": str(exc),
                "next_step": "Nic neintegruj; nejdřív obnov bezpečný audit.",
                "requires_service_decision": True,
                "overlap_count": 0,
                "overlap_paths": [],
            }

    @staticmethod
    def _recovery_completion_metadata(
        *,
        commit_message: str,
        summary: str,
        next_step: str,
    ) -> TurnCompletionMetadata:
        payload = json.dumps(
            {
                "commit_message": str(commit_message or ""),
                "summary": str(summary or ""),
                "decision": "",
                "next_step": str(next_step or ""),
                "proposed_next_steps": [],
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )
        parsed = parse_turn_completion(
            "Recovery dokončovacích údajů.\n\n"
            f"{COMPLETION_MARKER_START}\n{payload}\n{COMPLETION_MARKER_END}"
        )
        if parsed.state != "valid" or parsed.metadata is None:
            raise AppServerError(
                parsed.error or "Recovery nemá platné dokončovací údaje."
            )
        return parsed.metadata

    def _integrate_deferred_record(
        self,
        *,
        service: HumanAdamService,
        record: Any,
        operation: str,
    ) -> dict[str, Any]:
        completion = record.completion
        if not isinstance(completion, TurnCompletionMetadata):
            raise AppServerError(
                "Ownership marker nemá platné dokončovací údaje."
            )
        result = self._completion_checkpoint(
            service=service,
            active_id=self.work_profile_id,
            metadata=completion,
        )
        marker_cleared = True
        try:
            self.deferred_integration_store.clear(
                client_message_id=record.client_message_id,
            )
        except DeferredIntegrationError:
            marker_cleared = False
        return {
            **result,
            "operation": operation,
            "ownership_marker_required": True,
            "ownership_marker_verified": True,
            "ownership_marker_cleared": marker_cleared,
            "source_advanced_automation": False,
        }

    def integrate_deferred_changes(
        self,
        *,
        confirmation: str,
        expected_scope: dict | None = None,
    ) -> dict[str, Any]:
        """Integrate one exact deferred Human–Adam or lazy turn on an unchanged base."""

        if self.project_workspaces is not None:
            if str(confirmation or "").strip() != DEFERRED_INTEGRATION_CONFIRMATION:
                raise AppServerError("Začlenění vyžaduje přesné existující potvrzení.")
            return self._request_project_integration(expected_scope=expected_scope)
        if str(confirmation or "").strip() != DEFERRED_INTEGRATION_CONFIRMATION:
            raise AppServerError(
                "Integrace odloženého WIP vyžaduje přesnou potvrzovací větu."
            )
        with self.profile_operation() as service:
            if self.active_profile_id != "human_adam" or (
                not self.active_lazy_workstream_id
                and self.active_workstream_id != HUMAN_ADAM_WORKSTREAM_ID
            ):
                raise AppServerError(
                    "Odloženou integraci lze použít jen v Human–Adam nebo lazy proudu."
                )
            review = service.work_review()
            audit = self.pending_integration_status(work_review=review)
            if (
                audit.get("state") != "ready_for_confirmed_integration"
                or audit.get("can_integrate") is not True
                or audit.get("ownership_marker_verified") is not True
            ):
                if audit.get("requires_service_decision") is True:
                    raise AppServerError(
                        "Odložená integrace vyžaduje servisní rozhodnutí; "
                        f"{str(audit.get('next_step') or 'nic neintegruj.')}"
                    )
                raise AppServerError(
                    str(audit.get("next_step") or "Odložená integrace není připravená.")
                )
            workspace_status = service.workspace.status()
            record = self.deferred_integration_store.verify(
                workstream_id=self.active_workstream_id,
                workspace_status=workspace_status,
            )
            return self._integrate_deferred_record(
                service=service,
                record=record,
                operation="confirmed_deferred_integration",
            )

    def recover_owned_changes(
        self,
        *,
        confirmation: str,
        expected_scope: dict | None = None,
        commit_message: str,
        summary: str,
        next_step: str,
    ) -> dict[str, Any]:
        """Complete one exact Human–Adam or lazy WIP with missing model receipt."""

        if self.project_workspaces is not None:
            if str(confirmation or "").strip() != OWNED_WIP_RECOVERY_CONFIRMATION:
                raise AppServerError("Dokončení vyžaduje přesné existující potvrzení.")
            metadata = self._recovery_completion_metadata(commit_message=commit_message,
                summary=summary, next_step=next_step)
            return self._request_project_integration(metadata=metadata, expected_scope=expected_scope)
        if str(confirmation or "").strip() != OWNED_WIP_RECOVERY_CONFIRMATION:
            raise AppServerError(
                "Recovery vlastněného WIP vyžaduje přesnou potvrzovací větu."
            )
        metadata = self._recovery_completion_metadata(
            commit_message=commit_message,
            summary=summary,
            next_step=next_step,
        )
        with self.profile_operation() as service:
            if self.active_profile_id != "human_adam" or (
                not self.active_lazy_workstream_id
                and self.active_workstream_id != HUMAN_ADAM_WORKSTREAM_ID
            ):
                raise AppServerError(
                    "Recovery vlastněného WIP lze použít jen v Human–Adam nebo lazy proudu."
                )
            review = service.work_review()
            audit = self.pending_integration_status(work_review=review)
            if (
                audit.get("state") != OWNED_WIP_MISSING_METADATA
                or audit.get("can_recover") is not True
                or audit.get("ownership_marker_verified") is not True
            ):
                if audit.get("requires_service_decision") is True:
                    raise AppServerError(
                        "Recovery vyžaduje servisní rozhodnutí; "
                        f"{str(audit.get('next_step') or 'nic neintegruj.')}"
                    )
                raise AppServerError(
                    str(audit.get("next_step") or "Recovery není připravená.")
                )
            workspace_status = service.workspace.status()
            record = self.deferred_integration_store.attach_completion(
                workstream_id=self.active_workstream_id,
                workspace_status=workspace_status,
                completion=metadata,
            )
            return self._integrate_deferred_record(
                service=service,
                record=record,
                operation="confirmed_owned_wip_recovery",
            )

    def handoff_proposal_status(
        self,
        *,
        work_review: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Derive a non-persistent handoff draft from one owned checkpoint."""
        waiting = {
            "ok": True,
            "available": False,
            "read_only": True,
            "blocking": False,
            "writes_performed": False,
            "state": "waiting_checkpoint",
            "label": "Čeká na checkpoint",
            "message": "Návrh vznikne až po checkpointu vlastněném tímto profilem.",
            "draft": "",
            "changed_files": [],
        }
        try:
            active_id = self.active_profile_id
            lease = self.development_semaphore.status()
            if (
                lease.get("ok") is not True
                or lease.get("active") is not True
                or lease.get("owner_id") != active_id
            ):
                return waiting
            binding = {
                "project_id": str(lease.get("project_id") or ""),
                "project_label": str(lease.get("project_label") or ""),
                "handoff_path": str(lease.get("handoff_path") or ""),
                "tvbcp_path": str(lease.get("tvbcp_path") or ""),
            }
            review = work_review if work_review is not None else self.active_service.work_review()
            return self.project_continuity.handoff_proposal(
                binding=binding,
                topic=str(lease.get("topic") or ""),
                workspace_review=review,
            )
        except (AppServerError, ProjectContinuityError, OSError, TypeError, ValueError) as exc:
            return {
                **waiting,
                "ok": False,
                "state": "unverifiable",
                "label": "Nelze připravit",
                "message": str(exc),
            }

    def project_continuity_status(self) -> dict[str, Any]:
        """Return project choices and conservative read-only freshness evidence."""
        try:
            active_id = self.active_profile_id
            profile = self.profiles[active_id]
            default_label = str(profile.get("default_project_name") or "")
            projects = self.project_continuity.public_catalog()
            default_project_id = self.project_continuity.default_project_id(default_label)
            lease = self.development_semaphore.status()
            binding = {
                "project_id": str(lease.get("project_id") or ""),
                "project_label": str(lease.get("project_label") or ""),
                "handoff_path": str(lease.get("handoff_path") or ""),
                "tvbcp_path": str(lease.get("tvbcp_path") or ""),
            }
            include_profile_receipt = bool(
                binding["project_id"] and binding["project_id"] == default_project_id
            )
            active_workstream_id = self.active_workstream_id
            deployment_summary = (
                load_completed_simple_main_deployment(
                    self.simple_main_deployment_receipt_path,
                    expected_workstream_id=active_workstream_id,
                )
                if include_profile_receipt
                else None
            )
            audit = self.project_continuity.audit(
                binding=binding,
                workspace_root=self.active_service.workspace.project_root,
                workspace_review=self.active_service.workspace.review(),
                deployment_summary=deployment_summary,
                expected_workstream_id=active_workstream_id,
            )
            if (
                binding["project_id"]
                and lease.get("active") is True
                and lease.get("owner_id") == TERMINAL_OWNER_ID
                and audit.get("state") != "unverifiable"
            ):
                audit = {
                    **audit,
                    "state": "unverifiable",
                    "label": "Nelze ověřit",
                    "message": (
                        "Projektová vazba je uložená, ale Cockpit nezná přesný pracovní strom "
                        "terminálového Adama."
                    ),
                    "reasons": [
                        "Audit terminálového WIP vyžaduje pozdější bezpečnou registraci jeho workspace.",
                        *list(audit.get("reasons") or []),
                    ],
                }
            return {
                "ok": True,
                "read_only": True,
                "blocking": False,
                "projects": projects,
                "default_project_id": default_project_id,
                "binding": binding,
                "audit": audit,
            }
        except (AppServerError, ProjectContinuityError, OSError, ValueError) as exc:
            return {
                "ok": False,
                "read_only": True,
                "blocking": False,
                "projects": [],
                "default_project_id": "",
                "binding": {},
                "audit": {
                    "ok": False,
                    "read_only": True,
                    "blocking": False,
                    "state": "unverifiable",
                    "label": "Nelze ověřit",
                    "message": str(exc),
                    "reasons": [],
                    "evidence": [],
                },
            }

    def takeover_handoff_check(
        self,
        *,
        deployment_audit: dict[str, Any],
        active_service: HumanAdamService | None = None,
    ) -> dict[str, Any]:
        """Return a warning-only proof for the handoff selected by the lease."""
        fallback = {
            "ok": False,
            "read_only": True,
            "blocking": False,
            "writes_performed": False,
            "state": "unverifiable",
            "label": "Nelze ověřit",
            "message": "Kontrola handoffu selhala bezpečně; nasazení zatím neblokuje.",
            "handoff_in_checkpoint": False,
        }
        try:
            service = active_service or self.active_service
            owner_id = str(getattr(service, "work_profile_id", "") or "")
            lease = self.development_semaphore.status()
            if (
                lease.get("ok") is not True
                or lease.get("active") is not True
                or lease.get("owner_id") != owner_id
            ):
                return fallback
            if deployment_audit.get("ok") is not True or deployment_audit.get("ready") is not True:
                return fallback
            binding = {
                "project_id": str(lease.get("project_id") or ""),
                "project_label": str(lease.get("project_label") or ""),
                "handoff_path": str(lease.get("handoff_path") or ""),
                "tvbcp_path": str(lease.get("tvbcp_path") or ""),
            }
            changes = deployment_audit.get("changes")
            if not isinstance(changes, list):
                return fallback
            return self.project_continuity.takeover_handoff_check(
                binding=binding,
                checkpoint_changes=changes,
                project_dir_name=service.workspace.project_root.name,
            )
        except (AppServerError, ProjectContinuityError, OSError, TypeError, ValueError):
            return fallback

    def checkpoint(self, **kwargs: Any) -> dict[str, Any]:
        self._assert_project_integration_available()
        self._assert_legacy_only_backend(operation="Ruční WIP checkpoint")
        with self.profile_operation() as service:
            self.development_semaphore.assert_owner(self.active_profile_id)
            result = service.checkpoint(**kwargs)
        if result.get("checkpoint_created"):
            return {**result, "work": self.work_review()}
        return result

    @staticmethod
    def _workspace_has_wip(status: dict[str, Any]) -> bool:
        return bool(
            status.get("dirty")
            or status.get("local_checkpoint_ahead")
            or status.get("local_checkpoint_preserved")
            or status.get("workspace_relation") == "diverged"
        )

    def _development_workspace_rows(self) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for profile_id, profile in self.profiles.items():
            status = profile["service"].workspace.status()
            rows.append(
                {
                    "id": profile_id,
                    "label": str(profile.get("label") or profile_id),
                    "dirty": bool(status.get("dirty")),
                    "change_count": int(status.get("change_count") or 0),
                    "workspace_relation": str(status.get("workspace_relation") or "unknown"),
                    "local_checkpoint_ahead": bool(status.get("local_checkpoint_ahead")),
                    "local_checkpoint_preserved": bool(status.get("local_checkpoint_preserved")),
                    "local_commit_count": int(status.get("local_commit_count") or 0),
                    "source_pending_changes": int(status.get("source_pending_changes") or 0),
                    "head": str(status.get("head") or ""),
                    "prepared": bool(status.get("prepared")),
                    "ok": bool(status.get("ok")),
                    "has_remotes": bool(status.get("remotes")),
                    "has_wip": self._workspace_has_wip(status),
                }
            )
        return rows

    @staticmethod
    def _row_blocker(row: dict[str, Any]) -> str:
        label = str(row.get("label") or row.get("id") or "Neznámý profil")
        if row.get("dirty"):
            return f"{label} má {int(row.get('change_count') or 0)} necheckpointovaných změn."
        if row.get("local_checkpoint_ahead"):
            return f"{label} má lokální WIP checkpoint čekající na rozhodnutí."
        if row.get("local_checkpoint_preserved"):
            return f"{label} má zachovaný rozvětvený WIP checkpoint."
        if row.get("workspace_relation") == "diverged":
            return f"{label} je rozvětvený proti main."
        if not row.get("prepared") or not row.get("ok") or row.get("has_remotes"):
            return f"{label} nemá ověřený bezpečný workspace."
        return ""

    def _foreign_wip_blockers(self, owner_id: str) -> list[str]:
        blockers: list[str] = []
        for row in self._development_workspace_rows():
            if row["id"] == owner_id:
                continue
            blocker = self._row_blocker(row)
            if blocker:
                blockers.append(blocker)
        return blockers

    def _safe_to_release(self) -> bool:
        rows = self._development_workspace_rows()
        return bool(
            rows
            and all(not self._row_blocker(row) for row in rows)
            and all(int(row.get("source_pending_changes") or 0) == 0 for row in rows)
        )

    def development_status(self) -> dict[str, Any]:
        lease = self.development_semaphore.status()
        try:
            active_id = self.active_profile_id
            rows = self._development_workspace_rows()
        except (AppServerError, OSError, ValueError) as exc:
            return {
                **lease,
                "ok": False,
                "message": str(exc),
                "workspace_rows": [],
                "blockers": ["Stav profilových workspaces nelze bezpečně ověřit."],
                "can_acquire_profile": False,
                "can_acquire_terminal": False,
                "can_checkpoint": False,
                "can_deploy": False,
                "can_release": False,
            }
        owner_id = str(lease.get("owner_id") or "")
        blockers = self._foreign_wip_blockers(owner_id) if lease.get("active") else []
        lease_active = lease.get("active") is True and lease.get("ok") is True
        lease_running = lease_active and lease.get("mode") == "active"
        free = lease.get("ok") is True and not lease.get("active")
        any_profile_wip = any(row.get("has_wip") for row in rows)
        source_dirty = any(int(row.get("source_pending_changes") or 0) > 0 for row in rows)
        lazy = bool(self.active_lazy_workstream_id)
        return {
            **lease,
            "workspace_rows": rows,
            "blockers": blockers,
            "can_acquire_profile": bool(
                not lazy
                and free
                and not source_dirty
                and not any(row.get("has_wip") for row in rows if row["id"] != active_id)
            ),
            "can_acquire_terminal": bool(not lazy and free and not any_profile_wip),
            "can_checkpoint": bool(not lazy and lease_running and owner_id == active_id),
            "can_deploy": bool(not lazy and lease_running and owner_id == active_id and not blockers),
            "can_pause": bool(not lazy and lease_running),
            "can_resume": bool(not lazy and lease_active and lease.get("mode") == "paused"),
            "can_release": bool(not lazy and lease_active and self._safe_to_release()),
        }

    def change_development_semaphore(
        self,
        *,
        operation: str,
        expected_revision: int,
        topic: str,
        confirmed: bool,
        project_id: str = "",
        handoff_path: str = "",
    ) -> dict[str, Any]:
        self._assert_legacy_only_backend(operation="Změna vývojového semaforu")
        clean_operation = str(operation or "").strip()
        if not self._operation_lock.acquire(blocking=False):
            raise SessionBusyError("Vývojový semafor nelze změnit během jiné profilové operace.")
        try:
            lease = self.development_semaphore.status()
            if lease.get("ok") is not True:
                raise AppServerError(str(lease.get("message") or "Vývojový semafor není ověřený."))
            active_id = self.active_profile_id
            active_profile = self.profiles[active_id]
            active_workspace = active_profile["service"].workspace.status()
            project_binding: dict[str, str] = {}
            if clean_operation in {"acquire_profile", "acquire_terminal"}:
                try:
                    projects = self.project_continuity.catalog()
                except ProjectContinuityError:
                    if self.state_path == DEFAULT_PROFILE_STATE_PATH:
                        raise
                    projects = ()
                if projects:
                    default_id = self.project_continuity.default_project_id(
                        str(active_profile.get("default_project_name") or "")
                    )
                    fallback_tvbcp = (
                        active_profile["service"].tvbcp_relative_path.as_posix()
                        if str(project_id or "").strip() == default_id
                        else ""
                    )
                    project_binding = self.project_continuity.resolve_binding(
                        project_id=project_id,
                        handoff_path=handoff_path,
                        fallback_tvbcp_path=fallback_tvbcp,
                    )
            if clean_operation == "acquire_profile":
                blockers = self._foreign_wip_blockers(active_id)
                if blockers or int(active_workspace.get("source_pending_changes") or 0) > 0:
                    raise AppServerError("Vývoj nelze převzít: " + " ".join(blockers or ["Hlavní repo má pracovní změny."]))
                self.development_semaphore.acquire(
                    owner_id=active_id,
                    owner_label=str(active_profile.get("label") or active_id),
                    workspace_label=f"Profil {str(active_profile.get('label') or active_id)}",
                    base_head=str(active_workspace.get("head") or ""),
                    topic=topic,
                    project_binding=project_binding,
                    expected_revision=expected_revision,
                    confirmed=confirmed,
                )
            elif clean_operation == "acquire_terminal":
                blockers = [self._row_blocker(row) for row in self._development_workspace_rows()]
                blockers = [item for item in blockers if item]
                if blockers:
                    raise AppServerError("Terminál nelze označit jako vlastníka: " + " ".join(blockers))
                self.development_semaphore.acquire(
                    owner_id=TERMINAL_OWNER_ID,
                    owner_label="Terminálový Adam",
                    workspace_label="Hlavní terminál / samostatný worktree",
                    base_head=str(active_workspace.get("source_head") or ""),
                    topic=topic,
                    project_binding=project_binding,
                    expected_revision=expected_revision,
                    confirmed=confirmed,
                )
            elif clean_operation in {"pause", "resume"}:
                owner_id = str(lease.get("owner_id") or "")
                self.development_semaphore.set_mode(
                    owner_id=owner_id,
                    mode="paused" if clean_operation == "pause" else "active",
                    expected_revision=expected_revision,
                    confirmed=confirmed,
                )
            elif clean_operation == "release":
                owner_id = str(lease.get("owner_id") or "")
                self.development_semaphore.release(
                    owner_id=owner_id,
                    expected_revision=expected_revision,
                    confirmed=confirmed,
                    safe_to_release=self._safe_to_release(),
                )
            else:
                raise AppServerError("Neznámá operace vývojového semaforu.")
            return self.development_status()
        finally:
            self._operation_lock.release()

    def assert_deployment_allowed(self, owner_id: str) -> None:
        self.development_semaphore.assert_owner(owner_id)
        blockers = self._foreign_wip_blockers(owner_id)
        if blockers:
            raise AppServerError("Nasazení blokuje cizí WIP: " + " ".join(blockers))

    def _workstream_status_fields(self) -> dict[str, Any]:
        selection = self.grouped_workstream_status()
        return {
            "workstream_selection": selection,
            "workstream_capabilities": self._workstream_capabilities(),
        }

    @staticmethod
    def _has_uncertain_delivery(session: dict[str, Any]) -> bool:
        """Treat a later confirmed turn as the recovery boundary for older uncertainty."""
        for item in reversed(session.get("messages") or []):
            if not isinstance(item, dict):
                continue
            status = str(item.get("status") or "")
            if status == "completed":
                return False
            if status in {"pending", "delivery_unknown"} or item.get("recovery_required") is True:
                return True
        return False

    @staticmethod
    def _assert_workspace_can_leave(status: dict[str, Any]) -> None:
        if not status.get("prepared") or not status.get("ok") or status.get("remotes"):
            raise AppServerError("Současný workspace není v bezpečném stavu pro přepnutí profilu.")
        if status.get("dirty"):
            raise AppServerError("Profil nelze přepnout: současný workspace má necheckpointované změny.")
        if status.get("local_checkpoint_ahead"):
            raise AppServerError("Profil nelze přepnout: současný WIP checkpoint čeká na rozhodnutí.")
        if status.get("workspace_relation") == "diverged":
            raise AppServerError("Profil nelze přepnout: současný workspace se rozešel s main.")

    @staticmethod
    def _assert_target_workspace(status: dict[str, Any]) -> None:
        if not status.get("prepared") or not status.get("ok") or status.get("remotes"):
            raise AppServerError("Cílový workspace není v bezpečném stavu.")
        if status.get("dirty") or status.get("local_checkpoint_ahead"):
            raise AppServerError("Cílový profil obsahuje rozpracovanou práci a nelze jej automaticky aktivovat.")
        if status.get("workspace_relation") == "diverged":
            raise AppServerError("Cílový workspace se rozešel s main; přepnutí je zablokované.")

    def _assert_session_can_leave(self, session: dict[str, Any]) -> None:
        if session.get("turn_busy") or session.get("active_turn"):
            raise SessionBusyError("Profil nelze přepnout během aktivního tahu Adama.")
        if self._has_uncertain_delivery(session):
            raise SessionBusyError(
                "Profil nelze přepnout, dokud není vyřešené nejisté doručení."
            )

    def _prepare_profile_workspace_unlocked(
        self,
        service: HumanAdamService,
    ) -> dict[str, Any]:
        target_status = service.workspace.status()
        if int(target_status.get("source_pending_changes") or 0) > 0:
            raise AppServerError(
                "Zdrojový main má pracovní změny; nový profil nyní nelze bezpečně připravit."
            )
        if not target_status.get("prepared"):
            target_status = service.workspace.prepare()
        self._assert_target_workspace(target_status)
        if target_status.get("source_update_available"):
            target_status = service.workspace.sync_from_main(confirmed=True)
        self._assert_target_workspace(target_status)
        return target_status

    @staticmethod
    def _target_recovery_allowed(service: HumanAdamService) -> bool:
        target_session = service.hub.snapshot()
        return bool(
            not target_session.get("turn_busy")
            and not target_session.get("active_turn")
            and not HumanAdamProfileManager._has_uncertain_delivery(target_session)
        )

    def _switch_unlocked(
        self,
        target_id: str,
        *,
        persist_active_workstream: bool = True,
    ) -> dict[str, Any]:
        current_id = self.active_profile_id
        target_workstream_id = self.workstream_backends.compatibility_workstream_id(
            target_id
        )
        if target_id == current_id:
            if persist_active_workstream:
                self._set_active_workstream_id_unlocked(target_workstream_id)
                return {**self.status(), "switched": False}
            return {"ok": True, "switched": False}
        current = self.profiles[current_id]["service"]
        target = self.profiles[target_id]["service"]
        self._assert_session_can_leave(current.hub.snapshot())
        self._assert_workspace_can_leave(current.workspace.status())
        self._assert_session_can_leave(target.hub.snapshot())
        self._prepare_profile_workspace_unlocked(target)

        target.connect(
            recover_unreachable_runtime=self._target_recovery_allowed(target)
        )
        try:
            current.hub.close()
            if persist_active_workstream:
                self._set_active_workstream_id_unlocked(target_workstream_id)
        except Exception:
            try:
                target.hub.close()
            finally:
                current.connect()
            raise
        with self._state_lock:
            self._active_profile_id = target_id
            self._state_error = ""
        if persist_active_workstream:
            return {**self.status(), "switched": True}
        return {"ok": True, "switched": True}

    def _grouped_workstream_row(self, workstream_id: str) -> dict[str, Any]:
        selection = self.grouped_workstream_status()
        row = next(
            (
                item
                for item in selection.get("workstreams") or []
                if isinstance(item, dict) and item.get("id") == workstream_id
            ),
            None,
        )
        if row is None:
            raise AppServerError("Požadovaný pracovní proud v katalogu neexistuje.")
        if row.get("available") is not True:
            raise AppServerError("Požadovaný pracovní proud zatím nelze bezpečně otevřít.")
        return row

    def _open_lazy_from_legacy_unlocked(
        self,
        *,
        workstream_id: str,
    ) -> dict[str, Any]:
        threads = self.workstream_threads
        if threads is None:
            raise AppServerError("Soukromé vlákno pracovního proudu není dostupné.")
        original_profile_id = self.active_profile_id
        shared = self.profiles[self.default_profile_id]["service"]
        try:
            if original_profile_id != self.default_profile_id:
                self._switch_unlocked(
                    self.default_profile_id,
                    persist_active_workstream=False,
                )
            self._assert_session_can_leave(shared.hub.snapshot())
            self._assert_workspace_can_leave(shared.workspace.status())
            self._prepare_profile_workspace_unlocked(shared)
            shared.connect(
                recover_unreachable_runtime=self._target_recovery_allowed(shared)
            )
            shared.hub.close()
            result = threads.open(workstream_id=workstream_id, confirmed=True)
            self._set_active_workstream_id_unlocked(workstream_id)
            return result
        except Exception as target_error:
            try:
                if threads.active_workstream_id == workstream_id:
                    threads.close_active(confirmed=True)
                if self.active_profile_id == self.default_profile_id:
                    shared.connect(
                        recover_unreachable_runtime=self._target_recovery_allowed(shared)
                    )
                if self.active_profile_id != original_profile_id:
                    self._switch_unlocked(
                        original_profile_id,
                        persist_active_workstream=False,
                    )
            except Exception as rollback_error:
                raise AppServerError(
                    "Cílový proud se nepřipojil a původní kompatibilní proud nelze obnovit."
                ) from rollback_error
            raise target_error

    def _restore_lazy_after_legacy_failure_unlocked(
        self,
        *,
        workstream_id: str,
    ) -> None:
        threads = self.workstream_threads
        if threads is None:
            raise AppServerError("Původní lazy proud nelze obnovit.")
        if self.active_profile_id != self.default_profile_id:
            self._switch_unlocked(
                self.default_profile_id,
                persist_active_workstream=False,
            )
        shared = self.profiles[self.default_profile_id]["service"]
        shared.hub.close()
        threads.open(workstream_id=workstream_id, confirmed=True)
        self._set_active_workstream_id_unlocked(workstream_id)

    def _activate_legacy_from_lazy_unlocked(
        self,
        *,
        profile_id: str,
        previous_lazy_id: str,
    ) -> dict[str, Any]:
        threads = self.workstream_threads
        if threads is None:
            raise AppServerError("Soukromé vlákno pracovního proudu není dostupné.")
        if self.active_profile_id != self.default_profile_id:
            raise AppServerError(
                "Lazy proud nemá konzistentní vlastnictví sdíleného pracovního profilu."
            )
        threads.checkpoint_workstream_id()
        shared = self.profiles[self.default_profile_id]["service"]
        self._prepare_profile_workspace_unlocked(shared)
        target = self.profiles[profile_id]["service"]
        self._assert_session_can_leave(target.hub.snapshot())
        if profile_id != self.default_profile_id:
            self._prepare_profile_workspace_unlocked(target)
        threads.close_active(confirmed=True)
        try:
            if profile_id == self.default_profile_id:
                target.connect(
                    recover_unreachable_runtime=self._target_recovery_allowed(target)
                )
                self._set_active_workstream_id_unlocked(
                    self.workstream_backends.compatibility_workstream_id(profile_id)
                )
                return {**self.status(), "switched": True}
            return self._switch_unlocked(profile_id)
        except Exception as target_error:
            try:
                self._restore_lazy_after_legacy_failure_unlocked(
                    workstream_id=previous_lazy_id
                )
            except Exception as rollback_error:
                raise AppServerError(
                    "Legacy proud se nepřipojil a původní lazy proud nelze obnovit."
                ) from rollback_error
            raise target_error

    def _activate_project_workspace_unlocked(self, target_id):
        previous_id = self.active_workstream_id
        previous_profile = self.active_profile_id
        previous = self.active_service
        previous_session = previous.hub.snapshot()
        self._assert_session_can_leave(previous_session)
        previous_connected = bool(previous_session.get("connected"))
        target = None
        self.project_workspaces.prepare(target_id)
        binding = self.workstream_backends.binding(target_id)
        previous_lazy = self.active_lazy_workstream_id
        try:
            if binding.compatibility_adapter is not None:
                if previous_lazy:
                    self.workstream_threads.close_active(confirmed=True)
                target = self.profiles[binding.profile_id]["service"]
                if target is not previous:
                    previous.hub.close()
                target.connect(advisory=True, recover_unreachable_runtime=self._target_recovery_allowed(target))
                with self._state_lock:
                    self._active_profile_id = binding.profile_id
            else:
                if not previous_lazy:
                    previous.hub.close()
                self.workstream_threads.open(workstream_id=target_id, confirmed=True)
                with self._state_lock:
                    self._active_profile_id = self.default_profile_id
            self._set_active_workstream_id_unlocked(target_id)
        except Exception:
            if target is not None and target is not previous:
                target.hub.close()
            if self.active_lazy_workstream_id and self.active_lazy_workstream_id != previous_lazy:
                self.workstream_threads.close_active(confirmed=True)
            with self._state_lock:
                self._active_profile_id = previous_profile
            if previous_lazy:
                if previous_connected:
                    self.workstream_threads.open(workstream_id=previous_id, confirmed=True)
                else:
                    self.workstream_threads.restore_active(workstream_id=previous_id)
            elif previous_connected:
                previous.connect(advisory=True)
            else:
                previous.hub.close()
            self._set_active_workstream_id_unlocked(previous_id)
            raise

    def activate_grouped_workstream(
        self,
        *,
        workstream_id: str,
        confirmed: bool,
    ) -> dict[str, Any]:
        """Atomically route one catalog selection across unified backends."""

        clean_id = str(workstream_id or "").strip()
        if not confirmed:
            raise AppServerError("Přepnutí pracovního proudu vyžaduje výslovné potvrzení.")
        if not self._operation_lock.acquire(blocking=False):
            raise SessionBusyError("Pracovní proud nelze přepnout během aktivní operace.")
        try:
            target = self._grouped_workstream_row(clean_id)
            previous = self.grouped_workstream_status().get("active") or {}
            previous_id = str(previous.get("workstream_id") or "")
            previous_lazy_id = (
                self.workstream_threads.active_workstream_id
                if self.workstream_threads is not None
                else ""
            )
            backend_binding = self.workstream_backends.binding(clean_id)
            if self.project_workspaces is not None:
                self._activate_project_workspace_unlocked(clean_id)
            elif backend_binding.compatibility_adapter is not None:
                profile_id = backend_binding.profile_id
                if profile_id not in self.profiles:
                    raise AppServerError(
                        "Kompatibilní pracovní proud nemá platný původní profil."
                    )
                if previous_lazy_id:
                    self._activate_legacy_from_lazy_unlocked(
                        profile_id=profile_id,
                        previous_lazy_id=previous_lazy_id,
                    )
                else:
                    self._switch_unlocked(profile_id)
            else:
                threads = self.workstream_threads
                if threads is None:
                    raise AppServerError("Soukromé vlákno pracovního proudu není dostupné.")
                if previous_lazy_id:
                    if self.active_profile_id != self.default_profile_id:
                        raise AppServerError(
                            "Lazy proud nemá konzistentní vlastnictví sdíleného pracovního profilu."
                        )
                    threads.checkpoint_workstream_id()
                    shared = self.profiles[self.default_profile_id]["service"]
                    self._prepare_profile_workspace_unlocked(shared)
                    try:
                        threads.open(workstream_id=clean_id, confirmed=True)
                        self._set_active_workstream_id_unlocked(clean_id)
                    except Exception as target_error:
                        if (
                            previous_lazy_id != clean_id
                            and threads.active_workstream_id == clean_id
                        ):
                            try:
                                threads.open(
                                    workstream_id=previous_lazy_id,
                                    confirmed=True,
                                )
                            except Exception as rollback_error:
                                raise AppServerError(
                                    "Cílový lazy proud nelze uložit a původní proud nelze obnovit."
                                ) from rollback_error
                        raise target_error
                else:
                    self._open_lazy_from_legacy_unlocked(workstream_id=clean_id)
            selection = self.grouped_workstream_status()
            return {
                **self.status(),
                "ok": True,
                "switched": clean_id != previous_id,
                "workstream": {
                    "id": target["id"],
                    "type": target["type"],
                    "name": target["name"],
                    "mode": target["mode"],
                    "backend": target["backend"],
                },
                "workstream_selection": selection,
            }
        finally:
            self._operation_lock.release()

    def switch(self, *, profile_id: str, confirmed: bool) -> dict[str, Any]:
        target_id = str(profile_id or "").strip()
        if not confirmed:
            raise AppServerError("Přepnutí pracovního profilu vyžaduje výslovné potvrzení.")
        if target_id not in self.profiles:
            raise AppServerError("Požadovaný pracovní profil neexistuje.")
        if self.active_lazy_workstream_id:
            return self.activate_grouped_workstream(
                workstream_id=self.workstream_backends.compatibility_workstream_id(
                    target_id
                ),
                confirmed=True,
            )
        if not self._operation_lock.acquire(blocking=False):
            raise SessionBusyError("Profil nelze přepnout během aktivní operace.")
        try:
            return self._switch_unlocked(target_id)
        finally:
            self._operation_lock.release()

    def close(self) -> None:
        if self._work_controller is not None:
            self._work_controller.close()
        self._closing.set()
        if self.workstream_threads is not None:
            self.workstream_threads.close()
        for profile in self.profiles.values():
            service = profile["service"]
            if service._hub is None:
                continue
            try:
                service._hub.close()
            except SessionBusyError:
                pass
        self.runtime.close()


def human_adam_profile_switch_action(
    payload: dict[str, Any],
    *,
    service: HumanAdamProfileManager,
) -> dict[str, Any]:
    try:
        if "profile_id" in payload:
            raise AppServerError(
                "Pole profile_id již není podporované; použij kanonické workstream_id."
            )
        workstream_id = str(payload.get("workstream_id") or "").strip()
        if not workstream_id:
            raise AppServerError(
                "Přepnutí pracovního proudu vyžaduje kanonické workstream_id."
            )
        return service.activate_grouped_workstream(
            workstream_id=workstream_id,
            confirmed=payload.get("confirmed") is True,
        )
    except (AppServerError, SessionHubError, OSError, ValueError) as exc:
        return {
            "ok": False,
            "status": "human_adam_profile_switch_failed",
            "message": str(exc),
        }


def human_adam_trusted_external_generation_action(
    payload: dict[str, Any],
    *,
    service: HumanAdamProfileManager,
) -> dict[str, Any]:
    try:
        operation = str(payload.get("operation") or "").strip().casefold()
        confirmation = str(payload.get("confirmation") or "").strip()
        if operation == "grant":
            if confirmation != GRANT_CONFIRMATION_TEXT:
                raise AppServerError(
                    "Trvalý souhlas vyžaduje přesné schválené znění."
                )
            status = service.trusted_external_generation_consent.grant()
            message = "Trvalý souhlas s bezpečným externím generováním je aktivní."
        elif operation == "revoke":
            if confirmation != REVOKE_CONFIRMATION_TEXT:
                raise AppServerError(
                    "Odvolání souhlasu vyžaduje přesnou potvrzovací větu."
                )
            status = service.trusted_external_generation_consent.revoke()
            message = "Trvalý souhlas s externím generováním byl odvolán."
        else:
            raise AppServerError("Neznámá operace trvalého souhlasu.")
        return {
            "ok": True,
            "trusted_external_generation": status,
            "message": message,
        }
    except (AppServerError, OSError, ValueError) as exc:
        return {
            "ok": False,
            "status": "trusted_external_generation_update_failed",
            "message": str(exc),
            "trusted_external_generation": service.trusted_external_generation_consent.status(),
        }


def human_adam_development_semaphore_status_action(
    *,
    service: HumanAdamProfileManager,
) -> dict[str, Any]:
    return service.development_status()


def human_adam_deferred_integration_action(
    payload: dict[str, Any],
    *,
    service: HumanAdamProfileManager,
) -> dict[str, Any]:
    try:
        return {
            "ok": True,
            **service.integrate_deferred_changes(
                confirmation=str(payload.get("confirmation") or ""),
                **({"expected_scope":payload.get("scope")} if getattr(service,"project_workspaces",None) is not None else {}),
            ),
        }
    except (
        AppServerError,
        DeferredIntegrationError,
        SessionHubError,
        OSError,
        TypeError,
        ValueError,
    ) as exc:
        return {
            "ok": False,
            "status": "human_adam_deferred_integration_failed",
            "message": str(exc),
            "pending_integration_audit": service.pending_integration_status(),
        }


def human_adam_owned_wip_recovery_action(
    payload: dict[str, Any],
    *,
    service: HumanAdamProfileManager,
) -> dict[str, Any]:
    try:
        return {
            "ok": True,
            **service.recover_owned_changes(
                confirmation=str(payload.get("confirmation") or ""),
                **({"expected_scope":payload.get("scope")} if getattr(service,"project_workspaces",None) is not None else {}),
                commit_message=str(payload.get("commit_message") or ""),
                summary=str(payload.get("summary") or ""),
                next_step=str(payload.get("next_step") or ""),
            ),
        }
    except (
        AppServerError,
        DeferredIntegrationError,
        SessionHubError,
        OSError,
        TypeError,
        ValueError,
    ) as exc:
        return {
            "ok": False,
            "status": "human_adam_owned_wip_recovery_failed",
            "message": str(exc),
            "pending_integration_audit": service.pending_integration_status(),
        }


def human_adam_development_semaphore_action(
    payload: dict[str, Any],
    *,
    service: HumanAdamProfileManager,
) -> dict[str, Any]:
    try:
        return {
            "ok": True,
            **service.change_development_semaphore(
                operation=str(payload.get("operation") or ""),
                expected_revision=int(payload.get("expected_revision")),
                topic=str(payload.get("topic") or ""),
                confirmed=payload.get("confirmed") is True,
                project_id=str(payload.get("project_id") or ""),
                handoff_path=str(payload.get("handoff_path") or ""),
            ),
        }
    except (AppServerError, SessionHubError, OSError, TypeError, ValueError) as exc:
        return {
            "ok": False,
            "status": "human_adam_development_semaphore_failed",
            "message": str(exc),
            "development_semaphore": service.development_status(),
        }


def human_adam_project_continuity_action(
    *,
    service: HumanAdamProfileManager,
) -> dict[str, Any]:
    return service.project_continuity_status()


def build_human_adam_profiles() -> HumanAdamProfileManager:
    runtime = LocalAppServerProcessController()
    legacy_human_workspace = HumanAdamWorkspaceManager()
    legacy_knihovna_workspace = HumanAdamWorkspaceManager(
        workspace_root=KNIHOVNA_PROFILE_ROOT / "workspace",
        metadata_path=KNIHOVNA_PROFILE_ROOT / "workspace_meta.json",
    )
    try:
        saved_selection = json.loads(DEFAULT_PROFILE_STATE_PATH.read_text(encoding="utf-8"))
        legacy_active_id = str(saved_selection.get("active_workstream_id") or "") if isinstance(saved_selection, dict) else ""
    except (OSError, ValueError, TypeError):
        legacy_active_id = ""
    project_workspaces = ProjectWorkspaceRegistry(
        source_repo=legacy_human_workspace.source_repo, catalog=WORKSTREAM_CATALOG,
        legacy={"layer-human-adam-development":legacy_human_workspace,
                "project-knowledge-library":legacy_knihovna_workspace},
        legacy_active_id=legacy_active_id,
    )
    human_workspace = project_workspaces.manager("layer-human-adam-development")
    human_service = HumanAdamService(
        runtime=runtime,
        workspace=human_workspace,
        state_path=DEFAULT_HUMAN_SESSION_PATH,
        work_profile_id="human_adam",
        developer_instructions=HUMAN_ADAM_PROFILE_DEVELOPER_INSTRUCTIONS,
        sandbox_policy=workstream_sandbox_policy(
            _HUMAN_ADAM_CAPABILITIES,
            project_root=human_workspace.canonical_project_root,
        ),
    )
    knihovna_workspace = project_workspaces.manager("project-knowledge-library")
    knihovna_service = HumanAdamService(
        runtime=runtime,
        workspace=knihovna_workspace,
        state_path=PRIVATE_COMMUNICATION_ROOT / "knihovna_session.json",
        work_profile_id="knihovna",
        developer_instructions=KNIHOVNA_DEVELOPER_INSTRUCTIONS,
        sandbox_policy=workstream_sandbox_policy(
            _KNIHOVNA_CAPABILITIES,
            project_root=knihovna_workspace.canonical_project_root,
        ),
        tvbcp_relative_path=KNIHOVNA_TVBCP_RELATIVE_PATH,
        tvbcp_title="Knihovna v Cockpitu",
    )
    workstream_memory = WorkstreamMemoryRegistry()

    def lazy_workstream_hub(
        record: CanonicalWorkstream,
        state_path: Path,
    ) -> CanonicalSessionHub:
        memory_binding = workstream_memory.binding(record.workstream_id)
        project_prefix = Path(human_service.workspace.project_dir_name)
        handoff_path = (project_prefix / memory_binding.handoff_relative_path).as_posix()
        tvbcp_path = (project_prefix / memory_binding.tvbcp_relative_path).as_posix()
        capability_instructions = workstream_capability_developer_instructions(
            record.capabilities,
            project_root=human_service.workspace.canonical_project_root,
        )
        private_capability_backend = workstream_private_capability_backend(
            record,
            project_root=human_service.workspace.canonical_project_root,
            canonical_private_root=human_service.workspace.canonical_private_root,
        )
        if isinstance(private_capability_backend, JanickaR2Backend):
            capability_instructions += (
                private_capability_backend.developer_instructions()
            )
        private_context_instructions = private_context_developer_instructions(
            workstream_id=record.workstream_id,
        )
        return human_service.detached_session_hub(
            state_path=state_path,
            workspace=project_workspaces.manager(record.workstream_id).workspace_root,
            developer_instructions=(
                HUMAN_ADAM_DEVELOPER_INSTRUCTIONS
                + " Lazy pracovni proud bezi z korene izolovane kopie repozitare PythonMF; "
                + "projektova pamet Samantha je proto pod Samantha_Agent/memory/. Aktivni "
                + "kanonicky pracovni proud: "
                + record.name
                + " ("
                + record.workstream_id
                + "). Kanonicky handoff: "
                + handoff_path
                + ". Kanonicky TVBCP: "
                + tvbcp_path
                + ". Pro tuto dvojici plati spolecna pravidla povinneho projektoveho "
                + "zapisu v povolenem vyvojovem tahu; zapis nespousti checkpoint. "
                + "Potvrzeny checkpoint Cockpitu je aktualizuje transakcne."
                + capability_instructions
                + private_context_instructions
            ),
            sandbox_policy=workstream_sandbox_policy(
                record.capabilities,
                project_root=human_service.workspace.canonical_project_root,
            ),
        )

    workstream_threads = WorkstreamThreadRegistry(
        state_root=PRIVATE_WORKSTREAM_THREAD_ROOT,
        hub_factory=lazy_workstream_hub,
        workspace_status=human_service.workspace.status,
        project_workspaces=project_workspaces,
        reserved_workstream_ids={
            "layer-human-adam-development",
            "project-knowledge-library",
        },
    )
    return HumanAdamProfileManager(
        profiles={
            "human_adam": {
                "label": "Human–Adam",
                "description": "Vývoj pracovního rozhraní Human–Adam",
                "default_project_name": "App-server rozhrani / novy Adam",
                "workstream": {
                    "id": "layer-human-adam-development",
                    "type": "Layer",
                    "name": "Human–Adam / vývojové prostředí",
                    "handoff": "memory/handoffs/human_adam_layer_workstream_start_2026_07_20.md",
                    "tvbcp": "memory/tvbcp/architektura_komunikace_samantha.txt",
                },
                "service": human_service,
            },
            "knihovna": {
                "label": "Knihovna",
                "description": "Články, přílohy a práce s Knihovnou v Cockpitu",
                "default_project_name": "Znalostni databaze / Knihovna clanku / Knowledge inbox",
                "workstream": {
                    "id": "project-knowledge-library",
                    "type": "Project",
                    "name": "Knihovna",
                    "handoff": "memory/handoffs/knowledge_library_article_editing_2026_07_16.md",
                    "tvbcp": "memory/tvbcp/knihovna_cockpit.txt",
                },
                "service": knihovna_service,
            },
        },
        default_profile_id="human_adam",
        runtime=runtime,
        workstream_threads=workstream_threads,
        workstream_memory=workstream_memory,
        project_workspaces=project_workspaces,
        github_batch_mode=True,
    )


HUMAN_ADAM = build_human_adam_profiles()
atexit.register(HUMAN_ADAM.close)
