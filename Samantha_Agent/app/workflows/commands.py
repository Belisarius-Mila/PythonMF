from __future__ import annotations

import json
import shlex
import subprocess
import unicodedata
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

from agents import function_tool


PROJECT_ROOT = Path(__file__).resolve().parents[3]
SAMANTHA_DIR = PROJECT_ROOT / "Samantha_Agent"
PYTHON_BIN = SAMANTHA_DIR / ".venv" / "bin" / "python"
BACKUP_SCRIPT = SAMANTHA_DIR / "scripts" / "backup_samantha_python.py"
HUMAN_ADAM_TAKEOVER_SCRIPT = SAMANTHA_DIR / "scripts" / "human_adam_takeover.py"
DEVELOPMENT_BRANCH_AUDIT_SCRIPT = SAMANTHA_DIR / "scripts" / "development_branch_audit.py"
CAMINO_C02B_T043_CONTROL_SCRIPT = SAMANTHA_DIR / "scripts" / "camino_c02b_t043_control.py"
CAMINO_C02B_T047_CONTROL_SCRIPT = SAMANTHA_DIR / "scripts" / "camino_c02b_t047_control.py"
CAMINO_C02B_NETWORK_CONTROL_SCRIPT = SAMANTHA_DIR / "scripts" / "camino_c02b_network_control.py"
CAMINO_C05A_LOOPBACK_SMOKE_SCRIPT = SAMANTHA_DIR / "scripts" / "camino_c05a_loopback_smoke.py"
CAMINO_C05B_PRIVATE_CONTROL_SCRIPT = SAMANTHA_DIR / "scripts" / "camino_c05b_private_control.py"
CAMINO_C05A_SMOKE_PYTHON = Path("/private/tmp/camino-c05a-venv/bin/python")
HUMAN_ADAM_TAKEOVER_CONFIRMATION = "POTVRZUJI PREVZETI HUMAN-ADAM WIP DO MAIN"
SECURE_BACKUP_ROOT = Path("/Volumes/SamanthaSecureBackup/SamanthaBackups")
DEFAULT_PENDING_COMMAND_PATH = SAMANTHA_DIR / "data" / "workflows" / "pending_command.json"

Preflight = Callable[["WorkflowCommand"], str]


@dataclass(frozen=True)
class WorkflowCommand:
    command_id: str
    title: str
    purpose: str
    aliases: tuple[str, ...]
    argv: tuple[str, ...]
    cwd: Path
    risk: str
    writes: str
    requires_confirmation: bool = False
    intent_keywords: tuple[str, ...] = ()
    required_keyword_groups: tuple[tuple[str, ...], ...] = ()
    preflight: Preflight | None = None
    confirmation_phrase: str = ""

    def exact_shell(self) -> str:
        return " ".join(shlex.quote(part) for part in self.argv)


def _camino_network_test_commands(label: str) -> tuple[WorkflowCommand, ...]:
    """Register fixed, separately gated T048–T050 synthetic test lifecycles."""
    lower = label.lower()
    script = str(CAMINO_C02B_NETWORK_CONTROL_SCRIPT)
    return (
        WorkflowCommand(
            command_id=f"camino_c02b_{lower}_start",
            title=f"Připravit privátní fyzický test Camino {label}",
            purpose=(
                "Spustí oddělený syntetický receiver se 14s pozdržením ověření a "
                "jedinou privátní Serve cestu; Funnel nezapíná."
                if label == "T050"
                else "Spustí oddělený syntetický receiver a jedinou privátní Serve cestu; Funnel nezapíná."
            ),
            aliases=(f"připrav camino {lower}", f"spusť camino {lower}"),
            argv=(str(PYTHON_BIN), script, label, "start"),
            cwd=SAMANTHA_DIR,
            risk="private_network_test_write",
            writes=(
                "soukromý běhový stav a token v data/private, jeden loopback proces, "
                "Serve cestu /camino-c02b a Mac schránku s privátní URL; "
                "nemění Funnel ani kořen Cockpitu"
            ),
            requires_confirmation=True,
            intent_keywords=("připrav", "spusť", "camino", "c02b", lower),
            required_keyword_groups=(("připrav", "spusť"), ("camino", "c02b"), (lower,)),
        ),
        WorkflowCommand(
            command_id=f"camino_c02b_{lower}_copy_token",
            title=f"Vložit testovací token Camino {label} do schránky",
            purpose="Po živé kontrole privátní trasy zkopíruje pouze token aktuálního běhu.",
            aliases=(f"zkopíruj token camino {lower}", f"vlož token camino {lower}"),
            argv=(str(PYTHON_BIN), script, label, "copy-token"),
            cwd=SAMANTHA_DIR,
            risk="private_clipboard_write",
            writes="Mac schránku s dočasným tokenem; nemění síť, Git ani projektová data",
            requires_confirmation=True,
            intent_keywords=("zkopíruj", "vlož", "token", "camino", lower),
            required_keyword_groups=(("zkopíruj", "vlož"), ("token",), ("camino",), (lower,)),
        ),
        WorkflowCommand(
            command_id=f"camino_c02b_{lower}_status",
            title=f"Ověřit stav a důkaz testu Camino {label}",
            purpose="Read-only ověří receiver, Serve/Funnel, relace, části a finální syntetické důkazy.",
            aliases=(f"stav camino {lower}", f"ověř camino {lower}"),
            argv=(str(PYTHON_BIN), script, label, "status"),
            cwd=SAMANTHA_DIR,
            risk="read_only_preview",
            writes="nic; pouze čte soukromý běhový stav a syntetické důkazy",
            requires_confirmation=False,
            intent_keywords=("stav", "ověř", "camino", "c02b", lower),
            required_keyword_groups=(("stav", "ověř", "zkontroluj"), ("camino", "c02b"), (lower,)),
        ),
        WorkflowCommand(
            command_id=f"camino_c02b_{lower}_stop",
            title=f"Ukončit privátní fyzický test Camino {label}",
            purpose="Odebere jen vlastněnou Serve cestu a receiver a porovná přesnou původní konfiguraci.",
            aliases=(f"ukonči camino {lower}", f"zastav camino {lower}"),
            argv=(str(PYTHON_BIN), script, label, "stop"),
            cwd=SAMANTHA_DIR,
            risk="private_network_test_write",
            writes=(
                "odebere pouze Serve cestu /camino-c02b, ukončí pouze vlastněný receiver "
                "a zapíše soukromý závěrečný stav; syntetický důkaz nemaže"
            ),
            requires_confirmation=True,
            intent_keywords=("ukonči", "zastav", "camino", "c02b", lower),
            required_keyword_groups=(("ukonči", "zastav"), ("camino", "c02b"), (lower,)),
        ),
    )


def _camino_c05b_private_commands() -> tuple[WorkflowCommand, ...]:
    """Register the bounded private C05a lifecycle used by C05b acceptance."""
    script = str(CAMINO_C05B_PRIVATE_CONTROL_SCRIPT)
    common = {
        "cwd": SAMANTHA_DIR,
        "intent_keywords": ("camino", "c05b", "soukromá", "služba"),
        "required_keyword_groups": (("camino",), ("c05b",)),
        "preflight": lambda command: _preflight_camino_c05b_private(command),
    }
    return (
        WorkflowCommand(
            command_id="camino_c05b_private_start",
            title="Spustit privátní službu pro Camino C05b",
            purpose=(
                "Spustí session-owned C05a jen na loopbacku, přidá jedinou privátní "
                "Serve cestu /camino-api a zkopíruje privátní HTTPS URL; Funnel nezapíná."
            ),
            aliases=("spusť camino c05b", "připrav privátní camino c05b"),
            argv=(str(PYTHON_BIN), script, "start"),
            risk="private_network_service_write",
            writes=(
                "soukromý stav mimo Git v Library/Application Support, jeden loopback proces, "
                "Serve cestu /camino-api a Mac schránku s privátní URL; nemění Funnel ani kořen Cockpitu"
            ),
            requires_confirmation=True,
            **common,
        ),
        WorkflowCommand(
            command_id="camino_c05b_private_copy_url",
            title="Vložit privátní adresu Camino C05b do schránky",
            purpose="Po živé kontrole služby zkopíruje pouze HTTPS adresu aktuálního C05b běhu.",
            aliases=("zkopíruj adresu camino c05b", "vlož adresu camino c05b"),
            argv=(str(PYTHON_BIN), script, "copy-url"),
            risk="private_clipboard_write",
            writes="Mac schránku s privátní HTTPS adresou; nemění síť, Git ani projektová data",
            requires_confirmation=True,
            **common,
        ),
        WorkflowCommand(
            command_id="camino_c05b_private_copy_token",
            title="Vložit privátní token Camino C05b do schránky",
            purpose="Po živé kontrole služby zkopíruje pouze token aktuálního C05b běhu.",
            aliases=("zkopíruj token camino c05b", "vlož token camino c05b"),
            argv=(str(PYTHON_BIN), script, "copy-token"),
            risk="private_clipboard_write",
            writes="Mac schránku s dočasným tokenem; nemění síť, Git ani projektová data",
            requires_confirmation=True,
            **common,
        ),
        WorkflowCommand(
            command_id="camino_c05b_private_status",
            title="Ověřit privátní službu Camino C05b",
            purpose="Read-only ověří vlastněný server, Serve/Funnel a redigované databázové počty.",
            aliases=("stav camino c05b", "ověř camino c05b"),
            argv=(str(PYTHON_BIN), script, "status"),
            risk="read_only_preview",
            writes="nic; pouze čte soukromý běhový stav a redigované důkazy",
            requires_confirmation=False,
            **common,
        ),
        WorkflowCommand(
            command_id="camino_c05b_private_storage_full_on",
            title="Zapnout řízený nedostatek místa Camino C05b",
            purpose=(
                "Restartuje pouze vlastněný C05a proces nad stejnými daty s testovací "
                "rezervou, aby nové mediální zápisy bezpečně vrátily insufficient_storage."
            ),
            aliases=("zapni nedostatek místa camino c05b", "simuluj plný mac camino c05b"),
            argv=(str(PYTHON_BIN), script, "storage-full-on"),
            risk="private_acceptance_fault_write",
            writes="restartuje jen vlastněný C05a proces a zapíše testovací režim; data ani Serve nemaže",
            requires_confirmation=True,
            **common,
        ),
        WorkflowCommand(
            command_id="camino_c05b_private_storage_full_off",
            title="Vypnout řízený nedostatek místa Camino C05b",
            purpose="Restartuje vlastněný C05a proces nad stejnými daty s běžnou rezervou místa.",
            aliases=("vypni nedostatek místa camino c05b", "obnov místo camino c05b"),
            argv=(str(PYTHON_BIN), script, "storage-full-off"),
            risk="private_acceptance_fault_write",
            writes="restartuje jen vlastněný C05a proces a zapíše běžný režim; data ani Serve nemaže",
            requires_confirmation=True,
            **common,
        ),
        WorkflowCommand(
            command_id="camino_c05b_private_rotate_epoch",
            title="Otočit epochu testovacího serveru Camino C05b",
            purpose=(
                "V odděleném C05b stavu simuluje obnovu staršího serveru; nic nemaže, "
                "vyžádá inventární porovnání a ponechá exporty blokované."
            ),
            aliases=("otoč epochu camino c05b", "simuluj obnovu camino c05b"),
            argv=(str(PYTHON_BIN), script, "rotate-epoch"),
            risk="private_acceptance_restore_write",
            writes="novou epochu a fail-closed příznaky pouze v oddělené C05b metadata databázi",
            requires_confirmation=True,
            **common,
        ),
        WorkflowCommand(
            command_id="camino_c05b_private_stop",
            title="Ukončit privátní službu Camino C05b",
            purpose=(
                "Odebere jen vlastněnou Serve cestu, zastaví vlastněný C05a proces, "
                "odvolá token a porovná původní Serve konfiguraci."
            ),
            aliases=("ukonči camino c05b", "zastav camino c05b"),
            argv=(str(PYTHON_BIN), script, "stop"),
            risk="private_network_service_write",
            writes=(
                "odebere pouze Serve cestu /camino-api, zastaví pouze vlastněný proces, "
                "odvolá jeho token a zachová soukromá data i důkaz"
            ),
            requires_confirmation=True,
            **common,
        ),
    )


def _camino_mac_film_commands() -> tuple[WorkflowCommand, ...]:
    script = str(SAMANTHA_DIR / "scripts/camino_mac_film_project.py")
    return (
        WorkflowCommand(
            command_id="camino_film_render", title="Vytvořit MP4 uloženého filmu Camino",
            purpose="Ověří uloženou revizi a vytvoří 720p náhled i 1080p MP4 v soukromé frontě.",
            aliases=("vytvoř mp4 camino",),
            argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/camino_film_editor.py"), "render", "--execute"),
            cwd=SAMANTHA_DIR, risk="private_write", requires_confirmation=True,
            writes="pouze nové filmové exporty a pracovní soubory; žádné změny originálů, telefonu, služby nebo sítě",
        ),
        WorkflowCommand(
            command_id="camino_mac_film_status", title="Ověřit filmový projekt 6. října na Macu",
            purpose="Read-only ověřuje uložený projekt, současné soukromí a původní soubory.",
            aliases=("stav filmu camino",), argv=(str(PYTHON_BIN), script, "status"),
            cwd=SAMANTHA_DIR, risk="read_only_preview", writes="nic",
        ),
        WorkflowCommand(
            command_id="camino_mac_film_create", title="Uložit filmový projekt z konečných Mac dat",
            purpose="Po potvrzení konečnosti 6. října vytvoří oddělený neměnný manifest a projekt.",
            aliases=("ulož projekt filmu camino",),
            argv=(str(PYTHON_BIN), script, "create", "--confirm-final-mac-data"),
            cwd=SAMANTHA_DIR, risk="private_write",
            writes="pouze nové soukromé filmové soubory; archiv, telefon, službu a síť nemění",
            requires_confirmation=True,
        ),
    )


def _camino_service_commands() -> tuple[WorkflowCommand, ...]:
    """M2c controls never install implicitly and never change the private proxy."""
    descriptions = (
        ("status", "stav", "Ověřit lokální službu Camino", "Read-only stav launchd; není důkaz HTTPS ani přenosu dat."),
        ("install", "nainstaluj", "Připravit službu Camino", "Vytvoří vypnutý LaunchAgent; službu nespustí."),
        ("upgrade", "aktualizuj", "Aktualizovat zastavenou službu Camino", "Uchová konfiguraci a DB snapshoty, přepne jen vlastní vypnutou službu na pevný Git release; nic nespustí."),
        ("start", "spusť", "Spustit službu Camino", "Snapshot před upgradem, loopback start a automatický návrat procesu přes launchd."),
        ("stop", "zastav", "Zastavit službu Camino", "Vypne pouze vlastní LaunchAgent, data a tokeny zachová."),
        ("stage-client-update", "připrav aktualizaci", "Připravit ověřenou aktualizaci iPhonu Camino", "Zkopíruje jen místně ověřený IPA a jeho účtenku do nové soukromé složky služby; archiv, síť a proces nemění."),
        ("enable-viewer", "povol viewer", "Povolit Camino pro Janu", "Nad zastavenou službou povolí zvolenou cestu a samostatné čtecí oprávnění."),
        ("disable-viewer", "zakaž viewer", "Odvolat Camino pro Janu", "Nad zastavenou službou zavře Viewer a odvolá všechny jeho čtecí tokeny."),
        ("copy-reader", "zkopíruj token", "Vložit čtecí token Camino do schránky", "Zkopíruje aktivní read-only token Jany; token nikdy nevypíše."),
    )
    script = str(SAMANTHA_DIR / "scripts" / "camino_service_control.py")
    return tuple(WorkflowCommand(
        command_id="camino_service_" + action.replace("-", "_"), title=title, purpose=purpose,
        aliases=(f"{verb} camino služba",),
        argv=(str(PYTHON_BIN), script, action) + (() if action == "status" else ("--confirm",)),
        cwd=SAMANTHA_DIR, risk="read_only_preview" if action == "status" else "private_service_write",
        writes="nic" if action == "status" else purpose + " Nemění Serve, Funnel, iPhone ani Git.",
        requires_confirmation=action != "status",
        intent_keywords=("camino", "služba", verb),
        required_keyword_groups=(("camino",), ("služba",), (verb,)),
    ) for action, verb, title, purpose in descriptions) + (WorkflowCommand(
        command_id="camino_service_prepare", title="Připravit nasazení Camino nad stávajícím archivem",
        purpose="Ověří zastavený archiv, vytvoří snapshoty, pevný release, trvalý Python a owner připojení; nic nespustí.",
        aliases=("připrav nasazení camino",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/camino_service_prepare.py"), "--confirm"),
        cwd=SAMANTHA_DIR, risk="private_service_write", requires_confirmation=True,
        writes="Soukromou přípravu mimo Git a nový owner token, pokud je starý odvolaný; nemění grant, epochu, blokace, launchd ani síť.",
        intent_keywords=("camino", "nasazení"), required_keyword_groups=(("camino",), ("nasazení",)),
    ),) + tuple(WorkflowCommand(
        command_id="camino_service_network_" + action,
        title="Camino privátní HTTPS: " + action,
        purpose="Ověří nebo spravuje jen vlastněnou Serve cestu; zachová Cockpit, data i granty.",
        aliases=("camino privátní https " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/camino_service_network.py"), action)
             + (() if action == "status" else ("--confirm",)),
        cwd=SAMANTHA_DIR, risk="read_only_preview" if action == "status" else "private_service_write",
        writes="nic" if action == "status" else "Pouze vlastněná Serve cesta /camino-api a soukromá účtenka; žádný Funnel.",
        requires_confirmation=action != "status",
        intent_keywords=("camino", "https", action),
        required_keyword_groups=(("camino",), ("https",), (action,)),
    ) for action in ("status", "enable", "disable"))


WORKFLOW_COMMANDS: tuple[WorkflowCommand, ...] = (
    *(WorkflowCommand(
        command_id='family_calendar_sms_'+action,
        title='Rodinný kalendář — SMS '+action,
        purpose='Soukromý stav/náhled; tick respektuje předem samostatně schválené SMS pravidlo.',
        aliases=('rodinný kalendář sms '+action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR/'scripts/family_calendar_sms.py'), action),
        cwd=SAMANTHA_DIR, risk='external_send' if action=='tick' else 'read_only',
        writes='Původní SMS účtenky a již schválené SMS' if action=='tick' else 'nic',
        requires_confirmation=action=='tick',
    ) for action in ('status', 'preview', 'tick')),
    *(WorkflowCommand(
        command_id="workspace_housekeeping_" + action.replace("-", "_"), title=f"Úklid pracovních kopií: {action}",
        purpose="Čtecí přehled nebo příprava neaktivního plánu úklidu; výběr kopií vyžaduje samostatné pojmenování.",
        aliases=(f"úklid pracovních kopií {action}",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/workspace_housekeeping.py"), action),
        cwd=SAMANTHA_DIR, risk="private_write" if action.startswith("prepare") else "read_only_preview",
        writes="soukromý návrh a u vybraných kopií ověřený archiv; bez aktivace a mazání" if action.startswith("prepare") else "nic",
    ) for action in ("preview", "prepare", "prepare-v2", "prepare-selected", "status")),
    *(WorkflowCommand(
        command_id="science_news_" + action.replace("-", "_"), title=f"ScienceNews: {action}",
        purpose="Stav, čtecí náhled zdrojů nebo neinstalovaný náhled plánovače vědeckých novinek.",
        aliases=(f"science news {action}",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/science_news.py"), action),
        cwd=SAMANTHA_DIR, risk="read_only_preview", writes="nic; žádný model ani aktivace služby",
    ) for action in ("status", "preview", "service-preview")),
    WorkflowCommand(
        command_id="science_news_tick", title="ScienceNews: schválený týdenní běh",
        purpose="Jeden běh podle samostatně aktivované role a rozpočtu; bez automatického opakování nejistého výsledku.",
        aliases=("science news tick",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/science_news.py"), "tick"),
        cwd=SAMANTHA_DIR, risk="paid_model_and_private_write", requires_confirmation=True,
        confirmation_phrase="POTVRZUJI SCHVALENY BEH SCIENCENEWS",
        writes="pouze soukromá fronta a rozpočet; bez aktivace se model nespustí",
    ),
    *(WorkflowCommand(
        command_id="calendar_overview_" + action,
        title="Čtecí přehled kalendářů: " + action,
        purpose="Stav nebo explicitní načtení vybraných kalendářů; žádné změny událostí.",
        aliases=("kalendářový přehled " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/calendar_overview.py"), action)
             + (() if action == "status" else ("--confirmed",)),
        cwd=SAMANTHA_DIR, risk="read_only" if action == "status" else "private_calendar_pilot",
        writes="nic" if action == "status" else "Pouze soukromý snímek/žádost a vlastní dočasná launchd úloha; žádné události nebo trvalý LaunchAgent.",
        requires_confirmation=action != "status",
    ) for action in ("status", "refresh", "authorize")),
    *(WorkflowCommand(
        command_id="photo_library_" + action,
        title="Fotografie Cockpitu: " + action,
        purpose="Sestavit helper, vyžádat přístup macOS nebo ověřit obrazovou roli Terry na třech syntetických snímcích.",
        aliases=("fotografie " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/photo_library.py"), action, "--confirmed"),
        cwd=SAMANTHA_DIR, risk="paid_model_and_private_write" if action == "vision-probe" else "private_photos_setup",
        writes="Vlastní pomocník a systémová žádost macOS; žádné mazání nebo odesílání fotografií.",
        requires_confirmation=action not in {"status", "vision-status"},
    ) for action in ("build", "status", "authorize", "vision-probe", "vision-status")),
    *(WorkflowCommand(
        command_id="photo_library_" + action,
        title="Pilot trvalých popisů fotografií: " + action,
        purpose="Pevný vzorek nejvýše12 snímků; trvalé popisy, místní textový/významový index a samostatné obrazové ověření. Nikdy celá knihovna.",
        aliases=("fotografie " + action,),
        argv=(str(PYTHON_BIN),str(SAMANTHA_DIR / "scripts/photo_library.py"),action,"--confirmed"),
        cwd=SAMANTHA_DIR,
        risk="paid_model_and_private_write" if action in {"captions-run","captions-verify"} else "read_only" if action == "captions-status" else "private_photos_pilot",
        writes="Pouze soukromý zmrazený vzorek, popisy a účtenky; žádná změna Fotek, mazání, zprávy nebo aktivace celé knihovny.",
        requires_confirmation=action not in {"captions-status","captions-search"},
    ) for action in ("captions-prepare","captions-run","captions-status","captions-search","captions-verify","captions-index-setup","captions-index-benchmark")),
    WorkflowCommand(
        command_id="photo_library_test_cleanup",
        title="Smazat přesně připravená testovací data fotografií",
        purpose="Jednorázově37 připnutých testovacích souborů; zachová popisy, modely, účtenky a originály. Potom se práce zastaví.",
        aliases=("smazat připravená testovací data fotografií",),
        argv=(str(PYTHON_BIN),str(SAMANTHA_DIR/'scripts/photo_library_test_cleanup.py'),'apply',
              '--manifest-digest','636b8f7f1f73316a249c845cb95c9c05af73159222bdf46e93028ada0fe35b01',
              '--confirmation','Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.'),
        cwd=SAMANTHA_DIR,risk="destructive",requires_confirmation=True,
        confirmation_phrase="Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.",
        writes="Pouze přesný hashově zmrazený seznam37 testovacích souborů a vlastní privátní účtenka; žádné další zpracování.",
    ),
    *(WorkflowCommand(
        command_id="photo_search_pilot_" + action,
        title="Čtecí prototyp hledání fotek: " + action,
        purpose="Schválené P0: sestavení nebo stav/oprávnění vlastního pomocníka; žádné změny Fotek, AI ani nasazení.",
        aliases=("fotky pilot " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/photo_search_pilot.py"), action, "--confirmed"),
        cwd=SAMANTHA_DIR, risk="private_photos_pilot",
        writes="Pouze vlastní soukromý helper a žádost; systémová oprávnění potvrzuje člověk na Macu.",
        requires_confirmation=True,
    ) for action in ("build", "status", "authorize")),
    *(WorkflowCommand(
        command_id="calendar_access_pilot_" + action.replace("-", "_"),
        title="Čtecí EventKit pilot: " + action,
        purpose="Ověřit místní kalendářový přístup a jednorázovou vlastní launchd zkoušku bez zápisu událostí.",
        aliases=("kalendářový pilot " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/calendar_access_pilot.py"), action)
             + (() if action == "status" else ("--confirmed",)),
        cwd=SAMANTHA_DIR, risk="read_only" if action == "status" else "private_calendar_pilot",
        writes="nic" if action == "status" else "Soukromý build/důkaz a případně vlastní dočasná launchd úloha; žádná událost nebo trvalý LaunchAgent.",
        requires_confirmation=action != "status",
    ) for action in ("build", "status", "authorize", "probe", "service-probe")),
    *(WorkflowCommand(
        command_id="continuous_email_service_" + action,
        title="Hodinová e-mailová služba: " + action,
        purpose="Připraví nebo spravuje pouze vlastní e-mailový LaunchAgent a zachová pozice zpráv.",
        aliases=("e-mailová služba " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/continuous_email_agent_service.py"), action)
             + (("--confirmation", "Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.")
                if action in {"install", "upgrade", "verify-restart"} else
                ("--confirmed",) if action in {"pause", "resume"} else ()),
        cwd=SAMANTHA_DIR,
        risk="read_only" if action == "status" else "private_service_write",
        writes="nic" if action == "status" else "Soukromý plán/stav; prepare/upgrade mohou spustit chybějící sdílený App Server bez modelového tahu. Instalace a obnova pouze vlastního LaunchAgentu po globální brzdě.",
        requires_confirmation=action in {"install", "upgrade", "verify-restart", "pause", "resume"},
        confirmation_phrase="Potvrzuji globální brzdu: rozumím riziku a chci pokračovat."
            if action in {"install", "upgrade", "verify-restart"} else "",
    ) for action in ("status", "prepare", "install", "upgrade", "pause", "resume", "verify-restart")),
    *(WorkflowCommand(
        command_id="agent_supervisor_" + action.replace("-", "_"),
        title="Dohled nad agenty: " + action,
        purpose="Čte ověřené stavy nebo provede potvrzený lokální vzorek; nikoho nerestartuje.",
        aliases=("dohlížitel " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/agent_supervisor.py"), action)
             + (("--confirmed",) if action == "check" else ()),
        cwd=SAMANTHA_DIR, risk="read_only" if action in {"status", "service-preview"} else "private_service_write",
        writes="nic" if action in {"status", "service-preview"} else "Soukromý stav dohledu; tick odesílá jen po předchozím opt-in.",
        requires_confirmation=action in {"check", "tick"},
    ) for action in ("status", "check", "tick", "service-preview")),
    WorkflowCommand(
        command_id="continuous_email_agent_readiness",
        title="Připravenost hodinové e-mailové služby",
        purpose="Ověří místní konfiguraci, roli, pozice a existenci socketu; bez připojení k poště či modelu.",
        aliases=("připravenost e-mailového agenta",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/continuous_email_agent.py"), "readiness"),
        cwd=SAMANTHA_DIR, risk="read_only", writes="nic",
    ),
    WorkflowCommand(
        command_id="continuous_email_agent_service_preview",
        title="Náhled hodinové e-mailové služby",
        purpose="Vypíše budoucí LaunchAgent a vypnutý konfigurační vzor; nic neinstaluje ani nespouští.",
        aliases=("náhled e-mailové služby",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/continuous_email_agent.py"), "service-preview"),
        cwd=SAMANTHA_DIR, risk="read_only", writes="nic",
    ),
    WorkflowCommand(
        command_id="continuous_email_agent_tick",
        title="Jeden omezený hodinový e-mailový cyklus",
        purpose="Pouze s aktivovanou konfigurací, schválenou e-mailovou rolí a výchozími pozicemi přečte nové celé zprávy a připraví návrhy.",
        aliases=("spusť hodinový e-mailový cyklus",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/continuous_email_agent.py"), "tick"),
        cwd=SAMANTHA_DIR, risk="private_model_processing", requires_confirmation=True,
        writes="Soukromé pozice, návrhy a počítadlo pokusů; bez SMTP, archivace a změn schránky.",
    ),
    WorkflowCommand(
        command_id="recovery_guide_revalidation_prepare",
        title="Obnovovací návod: příprava znovuověření runtime",
        purpose="Připraví přesný jednorázový syntetický test současného sdíleného runtime a návrh obnovení stávajícího správce.",
        aliases=("připrav znovuověření obnovovacího správce",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/recovery_guide_revalidate.py"), "prepare", "--request-id", "recovery-runtime-operator-reviewed-01"),
        cwd=SAMANTHA_DIR, risk="read_only_preview", writes="Pouze soukromý neměnný plán a syntetický vstup; bez modelu a změny aktivace.",
    ),
    *(WorkflowCommand(
        command_id="recovery_guide_" + action.replace("-", "_"),
        title="Obnovovací návod: " + action,
        purpose="Běhový run/tick používá samostatně schválenou aktivaci; ostatní vstupy jsou neplacené náhledy/stav.",
        aliases=("obnovovací návod " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/recovery_guide.py"), action),
        cwd=SAMANTHA_DIR, risk="paid_model_and_private_write" if action in {"run","tick"} else "read_only_preview",
        writes=("Po schválené aktivaci modelová revize, privátní účtenky a pouze přijaté kopie PythonMF/iCloud."
                if action in {"run","tick"} else "izolovaná cache tokenizeru v .venv/recovery_tokenizer; žádný modelový tah"
                if action == "preflight" else "nic; žádný modelový tah"),
        requires_confirmation=action in {"run","tick"},
    ) for action in ("preview", "preflight", "runtime", "schedule-preview", "status", "run", "tick")),
    *(WorkflowCommand(
        command_id="recovery_guide_" + action,
        title="Obnovovací plánovač: " + action,
        purpose="Neaktivní návrh LaunchAgentu nebo čtecí ověření CLI s minimálním PATH; bez instalace a modelu.",
        aliases=("obnovovací plánovač " + action,),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/recovery_guide_launchd.py"), *arguments),
        cwd=SAMANTHA_DIR, risk="read_only_preview", writes="nic; žádná instalace, služba ani modelový tah",
    ) for action,arguments in (("launchd_preview",()),("environment_preview",("--check-environment",)))),
    WorkflowCommand(
        command_id="continuous_email_agent_status",
        title="Stav průběžného e-mailového agenta",
        purpose="Přečte pouze agregované stavy návrhů a zdrojů, bez kontaktování pošty a modelu.",
        aliases=("stav průběžného agenta",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/continuous_email_agent.py"), "status"),
        cwd=SAMANTHA_DIR, risk="read_only", writes="nic",
    ),
    WorkflowCommand(
        command_id="continuous_email_agent_synthetic_test",
        title="Syntetická přejímka průběžného e-mailového agenta",
        purpose="Ověří úplné čtení, návrhy, obnovu a potvrzený archiv na umělých zprávách.",
        aliases=("syntetický test průběžného agenta",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/continuous_email_agent.py"), "synthetic-test"),
        cwd=SAMANTHA_DIR, risk="local_test", writes="jen dočasné syntetické testovací soubory",
    ),
    *(WorkflowCommand(
        command_id="backup_camino_" + mode.replace("-", "_"),
        title="Záloha živého Camina: " + mode,
        purpose="Konzistentní šifrovaná kopie DB, originálů, filmů a pevného releasu; ověření hashů a návrat vlastní služby.",
        aliases=("zálohuj camino",) if mode == "execute" else ("náhled zálohy camino",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/backup_camino.py"), "--" + mode),
        cwd=SAMANTHA_DIR,
        risk="external_backup_write" if mode == "execute" else "read_only_preview",
        writes="Nový šifrovaný doplněk zálohy; krátké pozastavení a návrat vlastní služby Camino." if mode == "execute" else "nic",
        requires_confirmation=mode == "execute",
    ) for mode in ("dry-run", "execute")),
    WorkflowCommand(
        command_id="preview_routine_report_review", title="Náhled předání kontroly dokumentace",
        purpose="Ukáže přesný typ a roli bez modelového tahu.",
        aliases=("náhled předání kontroly dokumentace",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/routine_task.py")),
        cwd=SAMANTHA_DIR, risk="read_only_preview", writes="nic",
    ),
    WorkflowCommand(
        command_id="run_routine_report_review", title="Prověřit dokumentaci reportů Solem",
        purpose="Jeden omezený audit veřejného katalogu a dokumentace, bez změn zdrojů.",
        aliases=("prověř dokumentaci reportů solem",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/routine_task.py"), "--run-confirmed"),
        cwd=SAMANTHA_DIR, risk="external_ai_review",
        writes="jediný dočasný modelový tah a prázdný runtime kontext; bez změny služeb a Gitu",
        requires_confirmation=True,
    ),
    WorkflowCommand(
        command_id="personal_connector_service_status",
        title="Ověřit automatické spouštění osobního konektoru",
        purpose="Ověří nastavení přihlášení, běžící proces a jeho poslední spojení bez čtení zpráv.",
        aliases=("stav služby osobního konektoru",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/personal_connector_service.py"), "status"),
        cwd=SAMANTHA_DIR, risk="read_only", writes="nic",
    ),
    WorkflowCommand(
        command_id="install_personal_connector_service",
        title="Zapnout osobní konektor po přihlášení",
        purpose="Nastaví jediný uživatelský LaunchAgent a obnovu procesu po pádu. Oprávnění nemění.",
        aliases=("zapni automatické spouštění osobního konektoru",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/personal_connector_service.py"), "install",
              "--confirmation", "Potvrzuji globální brzdu: rozumím riziku a chci pokračovat."),
        cwd=SAMANTHA_DIR, risk="system_configuration_write",
        writes="vlastní LaunchAgent osobního konektoru a jeho spuštění",
        requires_confirmation=True,
        confirmation_phrase="Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.",
    ),
    WorkflowCommand(
        command_id="prepare_autosave_service",
        title="Připravit trvalé autosave",
        purpose="Připraví kontrolovatelný LaunchAgent uvnitř projektu; systém nemění.",
        aliases=("připrav trvalé autosave",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/autosave_launchd.py"), "prepare"),
        cwd=SAMANTHA_DIR, risk="local_config_preview", writes="data/autosave_service, bez změny LaunchAgents",
        requires_confirmation=True,
    ),
    WorkflowCommand(
        command_id="install_autosave_service",
        title="Zapnout trvalé autosave po přihlášení",
        purpose="Vlastní LaunchAgent obnoví autosave po pádu; historické kopie nemaže.",
        aliases=("zapni trvalé autosave",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/autosave_launchd.py"), "install",
              "--confirmation", "Potvrzuji globální brzdu: rozumím riziku a chci pokračovat."),
        cwd=SAMANTHA_DIR, risk="system_configuration_write",
        writes="pouze vlastní autosave LaunchAgent a autosave proces; nemění Camino ani síť",
        requires_confirmation=True,
        confirmation_phrase="Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.",
    ),
    WorkflowCommand(
        command_id="restart_session_autosave",
        title="Obnovit vlastní autosave proces",
        purpose="Ověří vlastnictví procesu a obnoví jej s aktuálním kódem, bez mazání historie.",
        aliases=("obnov autosave",),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/start_autosave.py"), "--restart"),
        cwd=SAMANTHA_DIR, risk="local_process_write", writes="pouze vlastní autosave proces a nové kopie",
        requires_confirmation=True,
    ),
    WorkflowCommand(
        command_id="start_session_autosave",
        title="Zapnout průběžné autosave",
        purpose="Spustí jeden nezávislý autosave proces a zachová všechny starší kopie.",
        aliases=("zapni autosave", "spusť autosave"),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/start_autosave.py")),
        cwd=SAMANTHA_DIR,
        risk="local_process_write",
        writes="aktuální autosave a nové historické kopie; nic nemaže, nemění systém ani Camino",
        requires_confirmation=True,
        intent_keywords=("zapni", "spusť", "autosave"),
        required_keyword_groups=(("zapni", "spusť"), ("autosave",)),
    ),
    WorkflowCommand(
        command_id="vocabularyfr_jana_bundle",
        title="Sestavit VocabularyFR pro Janu",
        purpose="Vytvori novy privatni Mac balicek z overene pracovni kopie Janinych dat.",
        aliases=("sestav vocabularyfr pro janu", "zabal vocabularyfr pro janu"),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/build_jana_vocabularyfr_bundle.py"), "--execute"),
        cwd=SAMANTHA_DIR,
        risk="local_build_write",
        writes="Novy adresar urceny privatnim vocabularyfr_jana_release/request.json; zadna ziva instalace.",
        requires_confirmation=True,
    ),
    WorkflowCommand(
        command_id="validate_project",
        title="Ověřit projekt společnou validační politikou",
        purpose="Program vybere povinné kontroly nebo ověří účtenku přesně stejných vstupů; nic nepublikuje.",
        aliases=("ověř projekt", "spusť validační bránu"),
        argv=(str(PYTHON_BIN), str(SAMANTHA_DIR / "scripts/validation_gate.py")),
        cwd=SAMANTHA_DIR,
        risk="local_validation_write",
        writes="soukromý log a podepsané účtenky v metadatech Gitu, dočasné syntetické testovací soubory",
        requires_confirmation=False,
        intent_keywords=("ověř", "validace", "validační", "projekt", "brána"),
        required_keyword_groups=(("ověř", "spusť"), ("projekt", "validační")),
    ),
    WorkflowCommand(
        command_id="backup_project_recovery",
        title="Ostra recovery zaloha PythonMF/Samantha",
        purpose="Vytvoří recovery snapshot projektu a konzistentní doplněk nakonfigurovaného Camina; krátce pozastaví a vrátí vlastní službu.",
        aliases=(
            "uloz aktualni stav na externi disk",
            "zalohuj nas projekt na externi disk",
            "zálohuj náš projekt na externí disk",
            "zalohuj data projektu",
            "zálohuj data projektu",
            "zalohuj projekt",
            "zálohuj projekt",
            "spust zalohu projektu",
            "spusť zálohu projektu",
            "zalohuj samanthu",
            "zálohuj samanthu",
            "udelej recovery zalohu",
            "udělej recovery zálohu",
        ),
        argv=(
            str(PYTHON_BIN),
            str(BACKUP_SCRIPT),
            "--execute",
            "--profile",
            "recovery",
            "--target",
            str(SECURE_BACKUP_ROOT),
        ),
        cwd=SAMANTHA_DIR,
        risk="external_backup_write",
        writes=str(SECURE_BACKUP_ROOT),
        requires_confirmation=True,
        intent_keywords=(
            "zaloha",
            "zalohuj",
            "zazalohuj",
            "zazalohovat",
            "backup",
            "snapshot",
            "uloz",
            "ulozit",
            "ukladat",
            "stav",
            "projekt",
            "data",
            "prace",
            "samantha",
            "pythonmf",
            "externi disk",
            "externi",
            "disk",
            "sifrovany kontejner",
            "recovery",
        ),
        required_keyword_groups=(
            ("zaloha", "zalohuj", "zazalohuj", "zazalohovat", "backup", "snapshot", "uloz", "ulozit", "ukladat"),
            ("projekt", "data", "prace", "samantha", "pythonmf", "stav", "externi disk", "externi", "disk"),
        ),
        preflight=lambda command: _preflight_secure_backup(command),
    ),
    WorkflowCommand(
        command_id="backup_project_dry_run",
        title="Nahled recovery zalohy PythonMF/Samantha",
        purpose="Spusti kontrolni dry-run zalohy bez kopirovani souboru.",
        aliases=(
            "zkontroluj zalohu",
            "zkontroluj zálohu",
            "nahled zalohy",
            "náhled zálohy",
            "dry run zalohy",
            "dry-run zálohy",
        ),
        argv=(
            str(PYTHON_BIN),
            str(BACKUP_SCRIPT),
            "--dry-run",
            "--profile",
            "recovery",
            "--target",
            str(SECURE_BACKUP_ROOT),
        ),
        cwd=SAMANTHA_DIR,
        risk="read_only_preview",
        writes="nic, dry-run",
        requires_confirmation=False,
        intent_keywords=(
            "zkontroluj",
            "kontrola",
            "nahled",
            "over",
            "overit",
            "dry run",
            "dry-run",
            "zaloha",
            "backup",
            "projekt",
            "samantha",
            "pythonmf",
        ),
        required_keyword_groups=(
            ("zkontroluj", "kontrola", "nahled", "over", "overit", "dry run", "dry-run"),
            ("zaloha", "backup", "projekt", "samantha", "pythonmf"),
        ),
        preflight=lambda command: _preflight_secure_backup(command, dry_run=True),
    ),
    WorkflowCommand(
        command_id="development_branch_lifecycle_audit",
        title="Read-only audit životního cyklu vývojových větví",
        purpose="Bez změn klasifikuje dočasné větve a připojené worktrees vůči main.",
        aliases=(
            "audit wip větví",
            "audit wip vetvi",
            "zkontroluj vývojové větve",
            "zkontroluj vyvojove vetve",
            "prověř životní cyklus větví",
            "prover zivotni cyklus vetvi",
        ),
        argv=(str(PYTHON_BIN), str(DEVELOPMENT_BRANCH_AUDIT_SCRIPT)),
        cwd=SAMANTHA_DIR,
        risk="read_only_preview",
        writes="nic, pouze čte Git reference a stav worktrees",
        requires_confirmation=False,
        intent_keywords=(
            "audit",
            "zkontroluj",
            "prover",
            "wip",
            "vyvojove vetve",
            "zivotni cyklus vetvi",
            "worktree",
        ),
        required_keyword_groups=(
            ("audit", "zkontroluj", "prover", "kontrola"),
            ("wip", "vyvojove vetve", "vetve", "zivotni cyklus vetvi", "worktree"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_c02b_t043_start",
        title="Připravit privátní fyzický test Camino T043",
        purpose=(
            "Spustí syntetický loopback receiver, přidá jedinou privátní Serve cestu "
            "a vloží její URL do schránky; Funnel nezapíná."
        ),
        aliases=(
            "připrav camino t043",
            "priprav camino t043",
            "spusť camino t043",
            "spust camino t043",
        ),
        argv=(str(PYTHON_BIN), str(CAMINO_C02B_T043_CONTROL_SCRIPT), "start"),
        cwd=SAMANTHA_DIR,
        risk="private_network_test_write",
        writes=(
            "soukromý běhový stav a token v data/private, jeden loopback proces, "
            "Tailscale Serve cestu /camino-c02b a Mac schránku s privátní URL; "
            "nemění Funnel ani kořen Cockpitu"
        ),
        requires_confirmation=True,
        intent_keywords=("připrav", "priprav", "spusť", "spust", "camino", "c02b", "t043"),
        required_keyword_groups=(
            ("připrav", "priprav", "spusť", "spust"),
            ("camino", "c02b", "t043"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_c02b_t043_copy_token",
        title="Vložit testovací token Camino T043 do schránky",
        purpose=(
            "Po živé kontrole privátní trasy nahradí URL ve schránce pouze dočasným "
            "bearer tokenem aktuálního syntetického testu."
        ),
        aliases=(
            "zkopíruj token camino t043",
            "zkopiruj token camino t043",
            "vlož token camino t043",
            "vloz token camino t043",
        ),
        argv=(str(PYTHON_BIN), str(CAMINO_C02B_T043_CONTROL_SCRIPT), "copy-token"),
        cwd=SAMANTHA_DIR,
        risk="private_clipboard_write",
        writes="Mac schránku s dočasným tokenem; nemění síť, Git ani projektová data",
        requires_confirmation=True,
        intent_keywords=("zkopíruj", "zkopiruj", "vlož", "vloz", "token", "camino", "t043"),
        required_keyword_groups=(
            ("zkopíruj", "zkopiruj", "vlož", "vloz"),
            ("token",),
            ("camino", "t043"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_c02b_t043_status",
        title="Ověřit stav a důkaz fyzického testu Camino T043",
        purpose=(
            "Read-only ověří vlastněný receiver, přesnou privátní trasu, Funnel a "
            "počet finálních syntetických objektů a účtenek."
        ),
        aliases=(
            "stav camino t043",
            "ověř camino t043",
            "over camino t043",
        ),
        argv=(str(PYTHON_BIN), str(CAMINO_C02B_T043_CONTROL_SCRIPT), "status"),
        cwd=SAMANTHA_DIR,
        risk="read_only_preview",
        writes="nic; pouze čte privátní běhový stav, proces, Serve/Funnel a syntetické důkazy",
        requires_confirmation=False,
        intent_keywords=("stav", "ověř", "over", "camino", "c02b", "t043"),
        required_keyword_groups=(
            ("stav", "ověř", "over", "zkontroluj"),
            ("camino", "c02b", "t043"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_c02b_t043_stop",
        title="Ukončit privátní fyzický test Camino T043",
        purpose=(
            "Odebere jen vlastněnou Serve cestu, zastaví jen vlastněný receiver a "
            "porovná konfiguraci s přesným stavem před testem."
        ),
        aliases=(
            "ukonči camino t043",
            "ukonci camino t043",
            "zastav camino t043",
        ),
        argv=(str(PYTHON_BIN), str(CAMINO_C02B_T043_CONTROL_SCRIPT), "stop"),
        cwd=SAMANTHA_DIR,
        risk="private_network_test_write",
        writes=(
            "odebere pouze Serve cestu /camino-c02b, ukončí pouze vlastněný receiver "
            "a zapíše soukromý závěrečný stav; syntetický důkaz nemaže"
        ),
        requires_confirmation=True,
        intent_keywords=("ukonči", "ukonci", "zastav", "camino", "c02b", "t043"),
        required_keyword_groups=(
            ("ukonči", "ukonci", "zastav"),
            ("camino", "c02b", "t043"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_c02b_t047_start",
        title="Připravit privátní fyzický test Camino T047",
        purpose=(
            "Spustí nový prázdný syntetický receiver pro oddělené zkoušky zámku "
            "a force quit, přidá jedinou privátní Serve cestu a vloží URL do schránky."
        ),
        aliases=(
            "připrav camino t047",
            "priprav camino t047",
            "spusť camino t047",
            "spust camino t047",
        ),
        argv=(str(PYTHON_BIN), str(CAMINO_C02B_T047_CONTROL_SCRIPT), "start"),
        cwd=SAMANTHA_DIR,
        risk="private_network_test_write",
        writes=(
            "soukromý běhový stav a token v data/private, jeden loopback proces, "
            "Tailscale Serve cestu /camino-c02b a Mac schránku s privátní URL; "
            "nemění Funnel ani kořen Cockpitu"
        ),
        requires_confirmation=True,
        intent_keywords=("připrav", "priprav", "spusť", "spust", "camino", "c02b", "t047"),
        required_keyword_groups=(
            ("připrav", "priprav", "spusť", "spust"),
            ("camino", "c02b", "t047"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_c02b_t047_copy_token",
        title="Vložit testovací token Camino T047 do schránky",
        purpose=(
            "Po živé kontrole privátní trasy nahradí URL ve schránce pouze dočasným "
            "bearer tokenem aktuálního T047 běhu."
        ),
        aliases=(
            "zkopíruj token camino t047",
            "zkopiruj token camino t047",
            "vlož token camino t047",
            "vloz token camino t047",
        ),
        argv=(str(PYTHON_BIN), str(CAMINO_C02B_T047_CONTROL_SCRIPT), "copy-token"),
        cwd=SAMANTHA_DIR,
        risk="private_clipboard_write",
        writes="Mac schránku s dočasným tokenem; nemění síť, Git ani projektová data",
        requires_confirmation=True,
        intent_keywords=("zkopíruj", "zkopiruj", "vlož", "vloz", "token", "camino", "t047"),
        required_keyword_groups=(
            ("zkopíruj", "zkopiruj", "vlož", "vloz"),
            ("token",),
            ("camino", "t047"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_c02b_t047_status",
        title="Ověřit stav a důkaz fyzického testu Camino T047",
        purpose=(
            "Read-only ověří receiver, privátní trasu, Funnel, všechny relace, "
            "přijaté části a finální syntetické objekty."
        ),
        aliases=(
            "stav camino t047",
            "ověř camino t047",
            "over camino t047",
        ),
        argv=(str(PYTHON_BIN), str(CAMINO_C02B_T047_CONTROL_SCRIPT), "status"),
        cwd=SAMANTHA_DIR,
        risk="read_only_preview",
        writes=(
            "nic; pouze čte privátní běhový stav, proces, Serve/Funnel, relace, "
            "části a syntetické důkazy"
        ),
        requires_confirmation=False,
        intent_keywords=("stav", "ověř", "over", "camino", "c02b", "t047"),
        required_keyword_groups=(
            ("stav", "ověř", "over", "zkontroluj"),
            ("camino", "c02b", "t047"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_c02b_t047_stop",
        title="Ukončit privátní fyzický test Camino T047",
        purpose=(
            "Odebere jen vlastněnou Serve cestu, zastaví jen vlastněný receiver a "
            "porovná konfiguraci s přesným stavem před testem."
        ),
        aliases=(
            "ukonči camino t047",
            "ukonci camino t047",
            "zastav camino t047",
        ),
        argv=(str(PYTHON_BIN), str(CAMINO_C02B_T047_CONTROL_SCRIPT), "stop"),
        cwd=SAMANTHA_DIR,
        risk="private_network_test_write",
        writes=(
            "odebere pouze Serve cestu /camino-c02b, ukončí pouze vlastněný receiver "
            "a zapíše soukromý závěrečný stav; syntetický důkaz nemaže"
        ),
        requires_confirmation=True,
        intent_keywords=("ukonči", "ukonci", "zastav", "camino", "c02b", "t047"),
        required_keyword_groups=(
            ("ukonči", "ukonci", "zastav"),
            ("camino", "c02b", "t047"),
        ),
    ),
    WorkflowCommand(
        command_id="camino_p2a_synthetic_film",
        title="Ověřit syntetický film Camino P2-A",
        purpose="Vytvoří nový syntetický projekt, náhled 720p, export 1080p a změří čas i pracovní prostor.",
        aliases=("spusť camino p2a", "spust camino p2a", "ověř camino p2a"),
        argv=(str(PYTHON_BIN), "-m", "scripts.camino_p2a_film", "--execute"),
        cwd=SAMANTHA_DIR,
        risk="private_local_test_write",
        writes="nový zachovaný syntetický běh v data/private/camino/p2a; bez reálných médií, sítě, mazání a nasazení",
        requires_confirmation=True,
        intent_keywords=("spust", "over", "camino", "p2a"),
        required_keyword_groups=(("spust", "over"), ("camino",), ("p2a",)),
    ),
    WorkflowCommand(
        command_id="camino_c05a_loopback_smoke",
        title="Provést syntetický loopback smoke Camino C05a",
        purpose=(
            "Jednorázově spustí vlastněný C05a proces pouze na 127.0.0.1, přes HTTP "
            "ověří metadata, vícedílný upload, retry, finalizaci, odvolání tokenů a restart."
        ),
        aliases=(
            "spusť camino c05a loopback smoke",
            "spust camino c05a loopback smoke",
            "proveď camino c05a smoke",
            "proved camino c05a smoke",
        ),
        argv=(
            str(CAMINO_C05A_SMOKE_PYTHON),
            "-m",
            "scripts.camino_c05a_loopback_smoke",
            "--execute",
        ),
        cwd=SAMANTHA_DIR,
        risk="private_local_test_write",
        writes=(
            "nový zachovaný syntetický běh v /private/tmp/camino-c05a-smoke-*, "
            "redigovanou účtenku v ignorovaném data/private a dva dočasné hashované "
            "smoke tokeny, které odvolá; spustí a ukončí pouze vlastní loopback proces; "
            "nemění Serve, Funnel, iPhone, Git, push ani deployment"
        ),
        requires_confirmation=True,
        intent_keywords=("spusť", "spust", "proveď", "proved", "camino", "c05a", "loopback", "smoke"),
        required_keyword_groups=(
            ("spusť", "spust", "proveď", "proved"),
            ("camino",),
            ("c05a",),
            ("smoke", "loopback"),
        ),
        preflight=lambda command: _preflight_camino_c05a_loopback_smoke(command),
    ),
    WorkflowCommand(
        command_id="human_adam_takeover_audit",
        title="Kontrola Human–Adam WIP checkpointu",
        purpose="Read-only ověří, zda lze jeden izolovaný WIP převzít přesným fast-forwardem.",
        aliases=(
            "zkontroluj human adam checkpoint",
            "zkontroluj vzdaleny wip",
            "nahled prevzeti vzdalenych zmen",
            "audit remote checkpointu",
        ),
        argv=(str(PYTHON_BIN), str(HUMAN_ADAM_TAKEOVER_SCRIPT), "audit"),
        cwd=SAMANTHA_DIR,
        risk="read_only_preview",
        writes="nic, pouze Git metadata a cesty změn",
        requires_confirmation=False,
        intent_keywords=("kontrola", "zkontroluj", "audit", "nahled", "prevzeti", "human adam", "wip", "checkpoint"),
        required_keyword_groups=(
            ("kontrola", "zkontroluj", "audit", "nahled"),
            ("human adam", "wip", "checkpoint", "vzdaleny"),
        ),
    ),
    WorkflowCommand(
        command_id="human_adam_takeover_apply",
        title="Převzetí Human–Adam WIP do main a push",
        purpose="Po potvrzení převezme přesně jeden ověřený WIP fast-forwardem a pushne main bez přepisu historie.",
        aliases=(
            "prevezmi human adam checkpoint do main",
            "prevezmi vzdaleny wip do main",
            "aplikuj remote checkpoint",
            "pushni overeny human adam wip",
        ),
        argv=(
            str(PYTHON_BIN),
            str(HUMAN_ADAM_TAKEOVER_SCRIPT),
            "apply",
            "--push",
            "--confirm",
            HUMAN_ADAM_TAKEOVER_CONFIRMATION,
        ),
        cwd=SAMANTHA_DIR,
        risk="git_fast_forward_push",
        writes="lokální main, origin/main a base metadata izolovaného workspace",
        requires_confirmation=True,
        intent_keywords=("prevezmi", "aplikuj", "pushni", "main", "human adam", "wip", "checkpoint", "vzdaleny"),
        required_keyword_groups=(
            ("prevezmi", "aplikuj", "pushni"),
            ("human adam", "wip", "checkpoint", "vzdaleny"),
        ),
        preflight=lambda command: _preflight_human_adam_takeover(command),
    ),
) + _camino_network_test_commands("T048") + _camino_network_test_commands("T049") + _camino_network_test_commands("T050") + _camino_c05b_private_commands() + _camino_service_commands() + _camino_mac_film_commands()


@function_tool
def list_workflow_commands() -> str:
    """List known exact workflow commands that Samantha may run."""
    return list_workflow_commands_text()


@function_tool
def preview_workflow_command(request: str = "", command_id: str = "") -> str:
    """Preview the exact shell command matched to a human workflow request."""
    return preview_workflow_command_text(request=request, command_id=command_id)


@function_tool
def run_workflow_command(
    request: str = "",
    command_id: str = "",
    user_confirmed: bool = False,
    confirmation_text: str = "",
) -> str:
    """Run one known workflow command from the approved local registry."""
    return run_workflow_command_text(
        request=request,
        command_id=command_id,
        user_confirmed=user_confirmed,
        confirmation_text=confirmation_text,
    )


def list_workflow_commands_text() -> str:
    lines = ["Zname workflow prikazy:"]
    for command in WORKFLOW_COMMANDS:
        lines.extend(
            [
                f"- id: {command.command_id}",
                f"  nazev: {command.title}",
                f"  zamer: {command.purpose}",
                f"  vyznamove pojmy: {', '.join(command.intent_keywords) or 'neuvedeno'}",
                f"  zapisuje: {command.writes}",
                f"  presny prikaz: {command.exact_shell()}",
            ]
        )
    lines.append("Poznamka: Samantha smi spoustet jen prikazy z tohoto registru.")
    return "\n".join(lines)


def preview_workflow_command_text(
    request: str = "",
    command_id: str = "",
    pending_path: Path = DEFAULT_PENDING_COMMAND_PATH,
) -> str:
    resolved = _resolve_command(request=request, command_id=command_id)
    if isinstance(resolved, str):
        return resolved

    preflight_error = resolved.preflight(resolved) if resolved.preflight is not None else ""
    lines = [
        "Nahled workflow prikazu:",
        f"- id: {resolved.command_id}",
        f"- nazev: {resolved.title}",
        f"- ucel: {resolved.purpose}",
        f"- cwd: {resolved.cwd}",
        f"- riziko: {resolved.risk}",
        f"- zapisuje: {resolved.writes}",
        f"- vyzaduje potvrzeni: {_yes_no(resolved.requires_confirmation)}",
        "",
        "Presny shell prikaz:",
        resolved.exact_shell(),
        "",
        "Stav:",
    ]
    if preflight_error:
        lines.append(f"- nelze spustit: {preflight_error}")
    else:
        lines.append("- pripraveno ke spusteni")
        if resolved.requires_confirmation and resolved.confirmation_phrase:
            _save_pending_command(resolved, pending_path=pending_path)
            lines.extend(["", "Potvrzeni:", resolved.confirmation_phrase])
        elif resolved.requires_confirmation:
            _save_pending_command(resolved, pending_path=pending_path)
            lines.extend(
                [
                    "",
                    "Potvrzeni:",
                    "- Pro spusteni napis `ano` nebo `potvrzuji` v dalsi zprave.",
                    "- Samantha potom spusti prave tento ulozeny prikaz, ne novy shell.",
                ]
            )
    lines.append("Nahled nic nespustil ani nekopiroval.")
    return "\n".join(lines)


def run_workflow_command_text(
    request: str = "",
    command_id: str = "",
    user_confirmed: bool = False,
    confirmation_text: str = "",
    runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
    pending_path: Path = DEFAULT_PENDING_COMMAND_PATH,
) -> str:
    resolved = _resolve_command(
        request=request,
        command_id=command_id,
        pending_path=pending_path,
        allow_pending_confirmation=True,
    )
    if isinstance(resolved, str):
        return resolved

    preflight_error = resolved.preflight(resolved) if resolved.preflight is not None else ""
    if preflight_error:
        return f"Workflow prikaz nespusten: {preflight_error}"

    if resolved.requires_confirmation and not _has_command_confirmation(
        command=resolved,
        confirmation_text=confirmation_text,
        user_confirmed=user_confirmed,
        pending_path=pending_path,
    ):
        if resolved.confirmation_phrase:
            return "Workflow prikaz nespusten: vyzaduje presnou potvrzovaci vetu.\n" + resolved.confirmation_phrase
        return (
            "Workflow prikaz nespusten: chybi samostatne potvrzeni.\n"
            f"Nejdrive si nech zobrazit nahled prikazu a potom napis `ano`, "
            f"nebo napis: Potvrzuji spusteni workflow prikazu {resolved.command_id}."
        )

    result = runner(
        list(resolved.argv),
        cwd=str(resolved.cwd),
        text=True,
        capture_output=True,
        check=False,
    )
    output = "\n".join(part for part in (result.stdout.strip(), result.stderr.strip()) if part)
    output = _tail_lines(output, max_lines=80)

    if result.returncode != 0:
        return (
            "Workflow prikaz nedobehl uspesne.\n"
            f"- id: {resolved.command_id}\n"
            f"- exit code: {result.returncode}\n"
            f"- presny prikaz: {resolved.exact_shell()}\n\n"
            f"{output}"
        ).strip()

    _clear_pending_command(resolved.command_id, pending_path=pending_path)
    return (
        "Workflow prikaz dokoncen.\n"
        f"- id: {resolved.command_id}\n"
        f"- nazev: {resolved.title}\n"
        f"- presny prikaz: {resolved.exact_shell()}\n\n"
        f"{output}"
    ).strip()


def _resolve_command(
    request: str = "",
    command_id: str = "",
    pending_path: Path = DEFAULT_PENDING_COMMAND_PATH,
    allow_pending_confirmation: bool = False,
) -> WorkflowCommand | str:
    command_id = (command_id or "").strip()
    if command_id:
        for command in WORKFLOW_COMMANDS:
            if command.command_id == command_id:
                return command
        return f"Neznamy workflow command_id: {command_id}."

    query = _normalize(request)
    if not query:
        return "Chybi lidsky pokyn nebo command_id workflow prikazu."
    if allow_pending_confirmation and _is_simple_confirmation(query):
        pending = _load_pending_command(pending_path)
        if pending is not None:
            for command in WORKFLOW_COMMANDS:
                if (
                    command.command_id == pending.get("command_id")
                    and command.exact_shell() == pending.get("exact_shell")
                ):
                    return command
        return "Neni ulozeny workflow prikaz cekajici na potvrzeni. Nejdrive si nech zobrazit nahled."

    scored: list[tuple[int, WorkflowCommand]] = []
    query_terms = set(query.split())
    for command in WORKFLOW_COMMANDS:
        if not _matches_required_keyword_groups(command, query, query_terms):
            continue
        best = _score_command_intent(command, query, query_terms)
        if best >= 20:
            scored.append((best, command))

    if not scored:
        return (
            "Nenasla jsem odpovidajici workflow prikaz. "
            "Pouzij list_workflow_commands nebo pridej novy prikaz do registru."
        )
    scored.sort(key=lambda item: item[0], reverse=True)
    if len(scored) > 1 and scored[0][0] == scored[1][0]:
        top_score = scored[0][0]
        ids = ", ".join(command.command_id for score, command in scored if score == top_score)
        return f"Pokyn je nejednoznacny. Kandidati: {ids}."
    return scored[0][1]


def _score_command_intent(command: WorkflowCommand, query: str, query_terms: set[str]) -> int:
    best = 0
    for alias in command.aliases:
        normalized_alias = _normalize(alias)
        if normalized_alias and normalized_alias in query:
            best = max(best, 120 + len(normalized_alias.split()))
            continue
        alias_terms = set(normalized_alias.split())
        overlap = query_terms & alias_terms
        if alias_terms and overlap:
            best = max(best, len(overlap) * 8 - (len(alias_terms - overlap) * 2))

    keyword_score = 0
    for keyword in command.intent_keywords:
        normalized_keyword = _normalize(keyword)
        if not normalized_keyword:
            continue
        if " " in normalized_keyword and normalized_keyword in query:
            keyword_score += 25 + len(normalized_keyword.split())
        elif normalized_keyword in query_terms:
            keyword_score += 10

    descriptor_terms = set(
        _normalize(f"{command.title} {command.purpose} {command.command_id}").split()
    )
    descriptor_overlap = query_terms & descriptor_terms
    descriptor_score = min(len(descriptor_overlap) * 3, 15)
    return max(best, keyword_score + descriptor_score)


def _matches_required_keyword_groups(
    command: WorkflowCommand,
    query: str,
    query_terms: set[str],
) -> bool:
    for group in command.required_keyword_groups:
        if not any(_keyword_matches(keyword, query, query_terms) for keyword in group):
            return False
    return True


def _keyword_matches(keyword: str, query: str, query_terms: set[str]) -> bool:
    normalized = _normalize(keyword)
    if not normalized:
        return False
    if " " in normalized:
        return normalized in query
    return normalized in query_terms


def _preflight_secure_backup(command: WorkflowCommand, dry_run: bool = False) -> str:
    if not BACKUP_SCRIPT.is_file():
        return f"chybi backup skript {BACKUP_SCRIPT}"
    if not SECURE_BACKUP_ROOT.parent.exists():
        return (
            f"neni pripojeny sifrovany kontejner {SECURE_BACKUP_ROOT.parent}. "
            "Pripoj externi disk a kontejner SamanthaSecureBackup"
        )
    if not str(Path(command.writes if not dry_run else SECURE_BACKUP_ROOT)).startswith(
        str(SECURE_BACKUP_ROOT.parent)
    ):
        return "recovery zaloha nema bezpecny cil SamanthaSecureBackup"
    return ""


def _preflight_human_adam_takeover(_command: WorkflowCommand) -> str:
    if not HUMAN_ADAM_TAKEOVER_SCRIPT.is_file():
        return f"chybi takeover skript {HUMAN_ADAM_TAKEOVER_SCRIPT}"
    completed = subprocess.run(
        [str(PYTHON_BIN), str(HUMAN_ADAM_TAKEOVER_SCRIPT), "audit"],
        cwd=str(SAMANTHA_DIR),
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if completed.returncode == 0:
        return ""
    detail = (completed.stderr or completed.stdout).strip().splitlines()
    return detail[-1] if detail else "Human–Adam WIP audit není připravený"


def _preflight_camino_c05a_loopback_smoke(_command: WorkflowCommand) -> str:
    if not CAMINO_C05A_LOOPBACK_SMOKE_SCRIPT.is_file():
        return f"chybi smoke skript {CAMINO_C05A_LOOPBACK_SMOKE_SCRIPT}"
    if not CAMINO_C05A_SMOKE_PYTHON.is_file():
        return (
            f"chybi oddelene Camino prostredi {CAMINO_C05A_SMOKE_PYTHON}; "
            "nejdrive ho priprav podle camino/server/README.md"
        )
    if not (SAMANTHA_DIR / "camino" / "server" / "requirements.txt").is_file():
        return "chybi pripnute C05a server requirements"
    return ""


def _preflight_camino_c05b_private(_command: WorkflowCommand) -> str:
    if not CAMINO_C05B_PRIVATE_CONTROL_SCRIPT.is_file():
        return f"chybi control skript {CAMINO_C05B_PRIVATE_CONTROL_SCRIPT}"
    if not CAMINO_C05A_SMOKE_PYTHON.is_file():
        return (
            f"chybi oddelene Camino prostredi {CAMINO_C05A_SMOKE_PYTHON}; "
            "nejdrive ho priprav podle camino/server/README.md"
        )
    if not Path("/Applications/Tailscale.app/Contents/MacOS/Tailscale").is_file():
        return "chybi Tailscale CLI"
    return ""


def _has_command_confirmation(
    command: WorkflowCommand,
    confirmation_text: str,
    user_confirmed: bool,
    pending_path: Path = DEFAULT_PENDING_COMMAND_PATH,
) -> bool:
    if not user_confirmed:
        return False
    if command.confirmation_phrase:
        return confirmation_text.strip() == command.confirmation_phrase
    normalized = _normalize(confirmation_text)
    explicit = (
        _normalize(command.command_id) in normalized
        and "potvrzuji" in normalized
        and any(word in normalized for word in ("spusteni", "spustit", "provedeni", "provest"))
    )
    if explicit:
        return True
    pending = _load_pending_command(pending_path)
    return (
        pending is not None
        and pending.get("command_id") == command.command_id
        and pending.get("exact_shell") == command.exact_shell()
        and _is_simple_confirmation(normalized)
    )


def _save_pending_command(command: WorkflowCommand, pending_path: Path) -> None:
    pending_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "command_id": command.command_id,
        "title": command.title,
        "exact_shell": command.exact_shell(),
        "cwd": str(command.cwd),
        "writes": command.writes,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    pending_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _load_pending_command(pending_path: Path) -> dict[str, str] | None:
    try:
        data = json.loads(pending_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return None
    if not isinstance(data, dict):
        return None
    return {str(key): str(value) for key, value in data.items()}


def _clear_pending_command(command_id: str, pending_path: Path) -> None:
    pending = _load_pending_command(pending_path)
    if pending is None or pending.get("command_id") != command_id:
        return
    try:
        pending_path.unlink()
    except FileNotFoundError:
        return


def _is_simple_confirmation(normalized_text: str) -> bool:
    return normalized_text in {
        "ano",
        "jo",
        "potvrzuji",
        "souhlasim",
        "souhlasim spustit",
        "spustit",
        "spust",
        "proved",
        "proved to",
    }


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    ascii_text = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(ascii_text.replace("-", " ").replace("_", " ").split())


def _tail_lines(text: str, max_lines: int) -> str:
    lines = text.splitlines()
    if len(lines) <= max_lines:
        return text
    omitted = len(lines) - max_lines
    return "\n".join([f"... zkraceno, vynechano {omitted} radku ...", *lines[-max_lines:]])


def _yes_no(value: bool) -> str:
    return "ano" if value else "ne"
