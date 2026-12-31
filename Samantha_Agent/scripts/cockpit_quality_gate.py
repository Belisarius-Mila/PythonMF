#!/usr/bin/env python3
"""Canonical local/CI quality gate for Samantha Cockpit changes."""

from __future__ import annotations

import argparse
import ast
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOADED_SOURCE_HASH = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
NODE_FALLBACK_PATHS = (
    Path("/opt/homebrew/bin/node"),
    Path("/usr/local/bin/node"),
)

COMPILE_PATHS = (
    "app/samantha_mail/__init__.py",
    "app/samantha_mail/__main__.py",
    "app/samantha_mail/demo.py",
    "app/samantha_mail/document_task.py",
    "app/samantha_mail/documents.py",
    "app/samantha_mail/office.py",
    "app/samantha_mail/scan_pdf.py",
    "app/samantha_mail/word_design.py",
    "app/samantha_mail/gmail.py",
    "app/samantha_mail/http.py",
    "app/samantha_mail/illustration.py",
    "app/samantha_mail/local.py",
    "app/samantha_mail/message.py",
    "app/samantha_mail/oauth.py",
    "app/samantha_mail/pictures.py",
    "app/samantha_mail/service.py",
    "app/samantha_mail/sync.py",
    "app/worktree_cleanup.py",
    "scripts/workspace_housekeeping.py",
    "app/communication/validation_domains.py",
    "scripts/validation_ci.py",
    "app/calendar_event_time.py",
    "app/vocabulary_authoring.py",
    "app/book_legacy_cleanup.py",
    "app/book_taxonomy.py",

    "../VocabularyEN/sync_vocabulary_en_to_docs.py",
    "app/book_thumbnail.py",
    "app/book_inventory.py",
    "app/cockpit_book_inventory.py",
    "app/agent_supervisor.py",
    "app/agent_supervisor_probes.py",
    "app/agent_supervisor_service.py",
    "app/cockpit_agent_supervisor.py",
    "scripts/agent_supervisor.py",
    "app/cockpit_pwa.py",
    "app/cockpit_https_entry.py",
    "app/calendar_edit.py",
    "app/calendar_edit_helper.py",
    "app/calendar_mutation_guard.py",
    "app/cockpit_calendar_edit.py",
    "app/calendar_delete.py",
    "app/cockpit_calendar_delete.py",
    "app/email/calendar_proposal.py",
    "app/email/calendar_draft.py",
    "app/email/calendar_assessment.py",
    "app/email/calendar_review.py",
    "app/email/calendar_write.py",
    "app/calendar_writer.py",
    "app/cockpit_email_calendar.py",
    "app/calendar_access_pilot.py",
    "app/calendar_overview.py",
    "app/calendar_agenda.py",
    "app/calendar_tasks.py",
    "app/cockpit_calendar_tasks.py",
    "app/cockpit_calendar_agenda.py",
    "app/cockpit_calendar.py",
    "scripts/calendar_overview.py",
    "scripts/calendar_access_pilot.py",
    "app/interior_atelier.py",
    "app/interior_ai.py",
    "app/interior_brief.py",
    "app/interior_titles.py",
    "app/interior_room_basis.py",
    "app/interior_cleanup.py",
    "app/interior_ai_activation.py",
    "app/cockpit_interior.py",
    "app/codex_sdk_pilot.py",
    "scripts/codex_sdk_synthetic_peer.py",
    "app/email/service_control.py",
    "scripts/continuous_email_agent_service.py",
    "app/email/pushcut.py",
    "app/email/service.py",
    "app/science_news.py",
    "app/science_news_sources.py",
    "app/science_news_runner.py",
    "app/science_news_model.py",
    "app/science_news_trial.py",
    "app/science_news_cached_translation.py",
    "app/science_news_activation.py",
    "app/cockpit_science_news.py",
    "app/science_news_translation_page.py",
    "scripts/science_news.py",
    "app/recovery_guide_sources.py",
    "app/recovery_guide_maintainer.py",
    "app/recovery_guide_preflight.py",
    "app/recovery_guide_trial.py",
    "app/recovery_guide_revision.py",
    "app/recovery_guide_incremental.py",
    "app/recovery_guide_costing.py",
    "app/recovery_guide_full_pilot.py",
    "app/recovery_guide_receipt_recovery.py",
    "app/recovery_guide_anchors.py",
    "app/recovery_guide_anchor_protocol.py",
    "app/recovery_guide_anchor_audit.py",
    "app/recovery_guide_anchor_costing.py",
    "app/recovery_guide_anchor_transport.py",
    "app/recovery_guide_anchor_trial.py",
    "app/recovery_guide_anchor_full_plan.py",
    "app/recovery_guide_anchor_full_pilot.py",
    "app/recovery_guide_anchor_full_worker.py",
    "app/recovery_guide_anchor_exact_schema.py",
    "app/recovery_guide_anchor_exact_plan.py",
    "app/recovery_guide_anchor_exact_pilot.py",
    "app/recovery_guide_anchor_exact_worker.py",
    "app/recovery_guide_quality.py",
    "app/recovery_guide_consolidation.py",
    "app/recovery_guide_runtime.py",
    "app/recovery_guide_revalidation.py",
    "app/recovery_guide_inspection.py",
    "app/recovery_guide_known_result.py",
    "app/recovery_guide_service_archive.py",
    "scripts/recovery_guide_revalidate.py",
    "app/recovery_guide_activation.py",
    "app/recovery_guide_runtime_config.py",
    "app/recovery_guide_runtime_live.py",
    "app/recovery_guide_publication.py",
    "app/recovery_guide_scheduler.py",
    "app/recovery_guide_publish.py",
    "scripts/recovery_guide.py",
    "scripts/recovery_guide_launchd.py",
    "app/email/agent_reply.py",
    "app/cockpit_email_agent.py",
    "app/cockpit_email_followups.py",
    "app/email/followups.py",
    "app/email/followup_matching.py",
    "app/email/followup_monitor.py",
    "app/email/followup_assessment.py",
    "app/email/followup_review.py",
    "app/email/hourly_agent.py",
    "app/email/codex_proposer.py",
    "app/email/continuous_source.py",
    "app/email/continuous_agent.py",
    "app/email/visibility_preferences.py",
    "scripts/continuous_email_agent.py",
    "app/speech/azure_tts_mp3.py",
    "app/backup/camino.py",
    "scripts/backup_camino.py",
    "app/codex_sessions.py",
    "app/screen_sessions.py",
    "app/screen_recovery.py",
    "scripts/build_screen_recovery_extension.py",
    "scripts/work_context_guard.py",
    "scripts/cockpit_test_timing.py",
    "app/cockpit.py",
    "app/cockpit_awake_mode.py",
    "app/cockpit_frontend.py",
    "app/library_images.py",
    "app/library_reader.py",
    "app/library_safari.py",
    "app/library_photo_compaction.py",
    "app/article_archive.py",
    "app/cockpit_readonly_routes.py",
    "app/cockpit_document_routes.py",
    "app/cockpit_health_records.py",
    "app/health_records.py",
    "app/cockpit_email_archive_routes.py",
    "app/email/archive_browser.py",
    "app/command_cheatsheet.py",
    "app/workflows/commands.py",
    "app/cockpit_code_stamp.py",
    "app/cockpit_status_service.py",
    "app/camino_receiver.py",
    "app/camino_chunk_receiver.py",
    "camino/domain/__init__.py",
    "camino/domain/model.py",
    "camino/domain/codec.py",
    "camino/domain/audio_layout.py",
    "camino/domain/revision_store.py",
    "camino/api/__init__.py",
    "camino/api/v1.py",
    "camino/server/__init__.py",
    "camino/server/admin.py",
    "camino/server/application.py",
    "camino/server/metadata_diagnostics.py",
    "camino/server/client_update.py",
    "camino/server/auth.py",
    "camino/server/main.py",
    "camino/server/service_safety.py",
    "camino/server/recovery.py",
    "camino/server/media_store.py",
    "camino/server/viewer.py",
    "camino/server/viewer_map.py",
    "camino/server/viewer_media.py",
    "camino/server/viewer_worker.py",
    "app/camino_viewer_link.py",
    "app/camino_film_workshop.py",
    "app/camino_film_editor.py",
    "app/camino_film_cleanup.py",
    "app/camino_film_render.py",
    "app/camino_film_layers.py",
    "app/camino_film_narration.py",
    "app/camino_film_orus.py",
    "app/camino_project_trash.py",
    "camino/domain/project_trash.py",
    "camino/domain/project_removal.py",
    "camino/domain/project_lifecycle.py",
    "camino/server/project_trash.py",
    "app/camino_film_photo.py",
    "scripts/camino_film_editor.py",
    "scripts/camino_mac_film_project.py",
    "scripts/camino_c02b_t043_control.py",
    "scripts/camino_c02b_t047_control.py",
    "scripts/camino_c02b_network_control.py",
    "scripts/camino_c05a_loopback_smoke.py",
    "camino/film/project.py",
    "camino/film/closed_day.py",
    "camino/film/media.py",
    "camino/film/render.py",
    "camino/film/synthetic.py",
    "scripts/camino_p2a_film.py",
    "scripts/camino_c05b_private_control.py",
    "scripts/camino_service_control.py",
    "scripts/camino_service_prepare.py",
    "scripts/camino_service_network.py",
    "app/decision_cockpit.py",
    "app/codex_approval_state.py",
    "app/autosave_service.py",
    "app/codex_appserver.py",
    "app/codex_appserver_inputs.py",
    "app/codex_appserver_dispatch.py",
    "app/release_usage.py",
    "app/codex_usage.py",
    "app/communication/human_adam_usage.py",
    "app/routine_tasks.py",
    "app/simple_development.py",
    "app/luna_development.py",
    "app/simple_development_policy.py",
    "app/simple_development_activation.py",
    "app/simple_development_portal.py",
    "scripts/routine_task.py",
    "app/communication/codex_delivery_recovery.py",
    "app/development_branch_lifecycle.py",
    "app/project_continuity.py",
    "app/capabilities/models.py",
    "app/capabilities/registry.py",
    "app/capabilities/runtime_policy.py",
    "app/communication/human_adam_profiles.py",
    "app/communication/development_semaphore.py",
    "app/communication/deferred_integration.py",
    "app/communication/checkpoint_quality_gate.py",
    "app/communication/validation_policy.py",
    "scripts/validation_gate.py",
    "app/communication/human_adam_completion_status.py",
    "app/communication/human_adam_completion_job.py",
    "app/communication/luna_release.py",
    "app/communication/agent_roles.py",
    "scripts/luna_release_worker.py",
    "app/communication/human_adam_service.py",
    "app/communication/human_adam_images.py",
    "app/communication/trusted_external_generation.py",
    "app/communication/human_adam_ui.py",
    "app/communication/human_adam_live_ui.py",
    "app/communication/human_adam_steer_ui.py",
    "app/communication/human_adam_work_commands.py",
    "app/communication/human_adam_public_progress.py",
    "app/communication/human_adam_workspace.py",
    "app/communication/git_runtime.py",
    "app/communication/human_adam_workstream_backends.py",
    "app/communication/human_adam_workstream_binding.py",
    "app/communication/human_adam_workstream_catalog.py",
    "app/communication/human_adam_workstream_memory.py",
    "app/communication/human_adam_workstream_selection.py",
    "app/communication/human_adam_workstream_threads.py",
    "app/communication/janicka_r2_backend.py",
    "app/communication/janicka_r2_chat.py",
    "app/communication/janicka_r2_cockpit.py",
    "app/communication/janicka_r2_compiler.py",
    "app/communication/janicka_r2_document_selection.py",
    "app/communication/janicka_r2_documents.py",
    "app/communication/legacy_tvbcp_migration.py",
    "app/communication/human_adam_turn_completion.py",
    "app/communication/human_adam_operations.py",
    "app/communication/mmtx_pages_deploy.py",
    "app/communication/github_batch.py",
    "app/communication/main_remote_sync.py",
    "app/communication/simple_main_checkpoint.py",
    "app/communication/simple_main_deploy.py",
    "app/communication/workstream_live_status.py",
    "app/communication/human_adam_work_state.py",
    "app/communication/human_adam_work.py",
    "app/communication/human_adam_work_observer.py",
    "app/communication/human_adam_work_routes.py",
    "app/communication/local_runtime.py",
    "app/communication/session_hub.py",
    "app/file_persistence.py",
    "app/family_calendar.py",
    "app/family_calendar_sms.py",
    "app/family_calendar_sms_transport.py",
    "app/family_calendar_icloud_smtp_client.py",
    "app/family_calendar_delivery.py",
    "app/family_calendar_delivery_automatic.py",
    "app/family_calendar_delivery_automation_activation.py",
    "app/family_calendar_delivery_automation_preview.py",
    "app/family_calendar_delivery_config.py",
    "app/family_calendar_delivery_config_initializer.py",
    "app/family_calendar_delivery_config_migration.py",
    "app/family_calendar_delivery_config_migration_runner.py",
    "app/family_calendar_delivery_config_transition.py",
    "app/family_calendar_delivery_coordinator.py",
    "app/family_calendar_delivery_dry_run.py",
    "app/family_calendar_delivery_keychain_setup.py",
    "app/family_calendar_delivery_keychain.py",
    "app/family_calendar_delivery_launchctl_load.py",
    "app/family_calendar_delivery_launchctl_preview.py",
    "app/family_calendar_delivery_message.py",
    "app/family_calendar_delivery_planner_install.py",
    "app/family_calendar_delivery_planner_preview.py",
    "app/family_calendar_delivery_readiness.py",
    "app/family_calendar_delivery_runner.py",
    "app/family_calendar_delivery_store.py",
    "app/family_calendar_delivery_test_email.py",
    "app/family_calendar_smtp_adapter.py",
    "app/work_repository.py",
    "app/email/work_outbox.py",
    "app/email/work_repository.py",
    "app/email/work_models.py",
    "app/backup/activity_state.py",
    "app/documents/scandocu.py",
    "app/documents/archive_browser.py",
    "app/documents/ai_metadata.py",
    "app/documents/case_service.py",
    "app/documents/due_date_service.py",
    "app/documents/intake_service.py",
    "app/documents/scan_inbox.py",
    "app/documents/intake_models.py",
    "app/documents/review_service.py",
    "app/documents/search_service.py",
    "app/documents/vault.py",
    "app/documents/transactions.py",
    "app/quick_notes.py",
    "app/github_quick_notes.py",
    "app/github_urgent_reminders.py",
    "app/urgent_reminders.py",
    "app/reminders/store.py",
    "app/reminders/query_tools.py",
    "scripts/cockpit_server.py",
    "scripts/cockpit_fast_feedback.py",
    "scripts/codex_approval_notice.py",
    "scripts/open_cockpit.py",
    "scripts/cockpit_launchd_runner.py",
    "scripts/restart_cockpit.py",
    "scripts/cockpit_smoke_check.py",
    "scripts/build_urgent_reminder_shortcut.py",
    "scripts/build_quick_note_github_shortcut.py",
    "scripts/email_work_outbox_pilot.py",
    "scripts/autosave_status.py",
    "scripts/start_autosave.py",
    "scripts/autosave_snapshot.py",
    "scripts/autosave_launchd.py",
    "scripts/migrate_cockpit_single_instance.py",
    "scripts/codex_appserver_shared_thread_probe.py",
    "scripts/migrate_legacy_tvbcp_to_brainstorm.py",
    "scripts/human_adam_takeover.py",
    "scripts/development_branch_audit.py",
    "scripts/family_calendar_delivery_automation_activate.py",
    "scripts/family_calendar_delivery_automation_preview.py",
    "scripts/family_calendar_delivery_automatic.py",
    "scripts/family_calendar_delivery_config_initialize.py",
    "scripts/family_calendar_delivery_config_enable_dry_run.py",
    "scripts/family_calendar_delivery_config_migrate.py",
    "scripts/family_calendar_delivery_dry_run.py",
    "scripts/family_calendar_delivery_keychain_setup.py",
    "scripts/family_calendar_delivery_launchctl_load.py",
    "scripts/family_calendar_delivery_launchctl_preview.py",
    "scripts/family_calendar_delivery_planner_install.py",
    "scripts/family_calendar_delivery_planner_preview.py",
    "scripts/family_calendar_delivery_run.py",
    "scripts/family_calendar_sms.py",
    "scripts/family_calendar_delivery_readiness.py",
    "scripts/family_calendar_delivery_smtp_envelope_diagnose.py",
    "scripts/family_calendar_delivery_smtp_diagnose.py",
    "scripts/family_calendar_delivery_test_email.py",
)

SHELL_PATHS = (
    "scripts/autosave_codex_session.sh",
    "scripts/samantha_screen_entry.sh",
)

TEST_MODULES = (
    "tests.test_samantha_mail",
    "tests.test_samantha_mail_http",
    "tests.test_samantha_mail_pictures",
    "tests.test_samantha_mail_documents",
    "tests.test_personal_connector_whatsapp",
    "tests.test_personal_connector_receipts",
    "tests.test_personal_connector_import",
    "tests.test_personal_connector",
    "tests.test_personal_connector_http",
    "tests.test_french_tutor",
    "tests.test_french_tutor_http",
    "tests.test_french_tutor_frontend",
    "tests.test_shared_chat",
    "tests.test_shared_chat_runtime",
    "tests.test_shared_chat_library",
    "tests.test_shared_chat_http",
    "tests.test_vocabulary_authoring",
    "tests.test_vocabularyfr_content",
    "tests.test_book_legacy_cleanup",
    "tests.test_vocabularyen_gallery",
    "tests.test_vocabularyit_catalog",
    "tests.test_vocabularyit_export",
    "tests.test_vocabularyit_gallery",
    "tests.test_vocabularyit_eclair",
    "tests.test_vocabularyit_tailnet",
    "tests.test_vocabularyfr_web_gallery",
    "tests.test_vocabularyfr_multiplayer",
    "tests.test_vocabularyfr_hosting",
    "tests.test_vocabularyfr_cloud",
    "tests.test_vocabularyfr_tailnet",
    "tests.test_vocabularyit_audio",
    "tests.test_vocabularyen_audio_library",
    "tests.test_cockpit_pwa",
    "tests.test_cockpit_https_entry",
    "tests.test_calendar_edit",
    "tests.test_cockpit_calendar_edit",
    "tests.test_calendar_delete",
    "tests.test_cockpit_calendar_delete",
    "tests.test_interior_masks",
    "tests.test_interior_atelier",
    "tests.test_interior_ai",
    "tests.test_interior_brief",
    "tests.test_interior_titles",
    "tests.test_interior_room_basis",
    "tests.test_interior_ai_activation",
    "tests.test_cockpit_interior",
    "tests.test_science_news",
    "tests.test_science_news_model",
    "tests.test_science_news_recovery",
    "tests.test_science_news_manual",
    "tests.test_science_news_translation",
    "tests.test_science_news_trial",
    "tests.test_science_news_cached_translation",
    "tests.test_science_news_activation",
    "tests.test_science_news_frontend",
    "tests.test_science_news_http",
    "tests.test_recovery_guide",
    "tests.test_recovery_guide_preflight",
    "tests.test_recovery_guide_trial",
    "tests.test_recovery_guide_revision",
    "tests.test_recovery_guide_incremental",
    "tests.test_recovery_guide_full_pilot",
    "tests.test_recovery_guide_receipt_recovery",
    "tests.test_recovery_guide_anchors",
    "tests.test_recovery_guide_anchor_audit",
    "tests.test_recovery_guide_anchor_trial",
    "tests.test_recovery_guide_anchor_full_plan",
    "tests.test_recovery_guide_anchor_full_pilot",
    "tests.test_recovery_guide_anchor_full_worker",
    "tests.test_recovery_guide_anchor_exact_schema",
    "tests.test_recovery_guide_anchor_exact_pilot",
    "tests.test_recovery_guide_anchor_exact_worker",
    "tests.test_recovery_guide_quality",
    "tests.test_recovery_guide_consolidation",
    "tests.test_recovery_guide_runtime",
    "tests.test_recovery_guide_revalidation",
    "tests.test_recovery_guide_known_result",
    "tests.test_recovery_guide_service_archive",
    "tests.test_recovery_guide_manual_baseline",
    "tests.test_recovery_guide_activation",
    "tests.test_recovery_guide_publication",
    "tests.test_recovery_guide_scheduler",
    "tests.test_speech_azure_tts_mp3",
    "tests.test_backup_camino",
    "tests.test_backup_run_tools",
    "tests.test_backup_restore_tools",
    "tests.test_cockpit_quality_gate",
    "tests.test_validation_policy",
    "tests.test_validation_domains",
    "tests.test_memory_truth_audit",
    "tests.test_book_cover",
    "tests.test_codex_sessions",
    "tests.test_screen_sessions",
    "tests.test_screen_recovery",
    "tests.test_codex_session_report",
    "tests.test_cockpit_awake_mode",
    "tests.test_cockpit_fast_feedback",
    "tests.test_cockpit_frontend",
    "tests.test_library_photos",
    "tests.test_library_reader",
    "tests.test_library_photo_compaction",
    "tests.test_article_archive",
    "tests.test_cockpit_book_search",
    "tests.test_cockpit_readonly_routes",
    "tests.test_cockpit_document_routes",
    "tests.test_cockpit_health_records",
    "tests.test_cockpit_family_history",
    "tests.test_cockpit_email_archive_routes",
    "tests.test_cockpit_server",
    "tests.test_cockpit_status_service",
    "tests.test_camino_receiver",
    "tests.test_camino_recorder",
    "tests.test_camino_chunk_receiver",
    "tests.test_camino_domain",
    "tests.test_camino_viewer",
    "tests.test_camino_viewer_runtime",
    "tests.test_camino_audio_layout",
    "tests.test_camino_film",
    "tests.test_camino_mac_film",
    "tests.test_camino_film_editor",
    "tests.test_camino_film_photo_layers",
    "tests.test_camino_film_orus",
    "tests.test_camino_film_photo_contract",
    "tests.test_camino_film_photo_http",
    "camino.server.tests.test_application",
    "tests.test_camino_metadata_diagnostics",
    "tests.test_camino_deleted_title_repair",
    "tests.test_camino_deleted_audio_layout_repair",
    "tests.test_camino_client_update",
    "tests.test_camino_service_control",
    "tests.test_camino_service_network",
    "tests.test_camino_recovery",
    "tests.test_camino_c03b_contract",
    "tests.test_camino_projects",
    "tests.test_camino_project_trash",
    "tests.test_camino_c05a_media_store",
    "tests.test_camino_c05a_loopback_smoke",
    "tests.test_camino_c02b_t043_control",
    "tests.test_camino_c05b_private_control",
    "tests.test_decision_cockpit",
    "tests.test_capability_audit",
    "tests.test_capability_models",
    "tests.test_capability_registry",
    "tests.test_capability_runtime_policy",
    "tests.test_command_cheatsheet",
    "tests.test_workflow_commands",
    "tests.test_codex_appserver",
    "tests.test_codex_appserver_dispatch",
    "tests.test_codex_sdk_pilot",
    "tests.test_codex_sdk_socket_pilot",
    "tests.test_release_usage",
    "tests.test_human_adam_usage",
    "tests.test_routine_tasks",
    "tests.test_simple_development",
    "tests.test_luna_development",
    "tests.test_simple_development_policy",
    "tests.test_simple_development_activation",
    "tests.test_simple_development_portal",
    "tests.test_codex_appserver_shared_thread_probe",
    "tests.test_codex_delivery_recovery",
    "tests.test_communication_session_hub",
    "tests.test_human_adam_completion_status",
    "tests.test_human_adam_completion_job",
    "tests.test_human_adam_profiles",
    "tests.test_trusted_external_generation",
    "tests.test_deferred_integration",
    "tests.test_human_adam_workstream_catalog",
    "tests.test_human_adam_workstream_backends",
    "tests.test_human_adam_workstream_binding",
    "tests.test_human_adam_workstream_memory",
    "tests.test_human_adam_workstream_selection",
    "tests.test_human_adam_workstream_threads",
    "tests.test_janicka_r2_chat",
    "tests.test_janicka_r2_cockpit",
    "tests.test_janicka_r2_complete_selection",
    "tests.test_janicka_r2_documents",
    "tests.test_legacy_tvbcp_migration",
    "tests.test_human_adam_turn_completion",
    "tests.test_human_adam_operations",
    "tests.test_mmtx_pages_deploy",
    "tests.test_mmtx_scene06_opening",
    "tests.test_mmtx_scene06_opening_link",
    "tests.test_mmtx_friends_controls",
    "tests.test_development_semaphore",
    "tests.test_development_branch_lifecycle",
    "tests.test_project_continuity",
    "tests.test_human_adam_file_access",
    "tests.test_human_adam_project_workspaces",
    "tests.test_project_integration",
    "tests.test_human_adam_service",
    "tests.test_human_adam_images",
    "tests.test_human_adam_ui",
    "tests.test_human_adam_public_progress",
    "tests.test_human_adam_workspace",
    "tests.test_github_batch",
    "tests.test_luna_release",
    "tests.test_luna_release_submission",
    "tests.test_agent_roles",
    "tests.test_main_remote_sync",
    "tests.test_simple_main_checkpoint",
    "tests.test_simple_main_deploy",
    "tests.test_workstream_live_status",
    "tests.test_human_adam_work_state",
    "tests.test_human_adam_work",
    "tests.test_human_adam_work_http",
    "tests.test_human_adam_steer",
    "tests.test_human_adam_steer_http",
    "tests.test_human_adam_interrupt",
    "tests.test_human_adam_interrupt_http",
    "tests.test_human_adam_takeover",
    "tests.test_local_appserver_runtime",
    "tests.test_file_persistence",
    "tests.test_family_calendar",
    "tests.test_family_calendar_icloud_smtp_client",
    "tests.test_family_calendar_delivery",
    "tests.test_family_calendar_delivery_automatic",
    "tests.test_family_calendar_hourly",
    "tests.test_family_calendar_sms_review",
    "tests.test_messages_outbound_tools",
    "tests.test_family_calendar_delivery_automation_activation",
    "tests.test_family_calendar_delivery_automation_preview",
    "tests.test_family_calendar_delivery_config",
    "tests.test_family_calendar_delivery_config_initializer",
    "tests.test_family_calendar_delivery_config_migration",
    "tests.test_family_calendar_delivery_config_migration_runner",
    "tests.test_family_calendar_delivery_config_transition",
    "tests.test_family_calendar_delivery_coordinator",
    "tests.test_family_calendar_delivery_dry_run",
    "tests.test_family_calendar_delivery_integration",
    "tests.test_family_calendar_delivery_keychain_setup",
    "tests.test_family_calendar_delivery_keychain",
    "tests.test_family_calendar_delivery_launchctl_load",
    "tests.test_family_calendar_delivery_launchctl_preview",
    "tests.test_family_calendar_delivery_message",
    "tests.test_family_calendar_delivery_planner_install",
    "tests.test_family_calendar_delivery_planner_preview",
    "tests.test_family_calendar_delivery_readiness",
    "tests.test_family_calendar_delivery_runner",
    "tests.test_family_calendar_delivery_store",
    "tests.test_family_calendar_delivery_smtp_envelope_diagnostic",
    "tests.test_family_calendar_delivery_smtp_diagnostic",
    "tests.test_family_calendar_delivery_test_email",
    "tests.test_family_calendar_smtp_adapter",
    "tests.test_family_calendar_cockpit",
    "tests.test_backup_activity_state",
    "tests.test_backup_incremental",
    "tests.test_backup_retention",
    "tests.test_project_audit_report",
    "tests.test_open_cockpit",
    "tests.test_restart_cockpit",
    "tests.test_quick_notes",
    "tests.test_github_quick_notes",
    "tests.test_quick_note_github_shortcut",
    "tests.test_github_urgent_reminders",
    "tests.test_urgent_reminder_shortcut",
    "tests.test_urgent_reminders",
    "tests.test_reminders_store",
    "tests.test_reminders_query_tools",
    "tests.test_cockpit",
    "tests.test_email_archive_browser",
    "tests.test_codex_approval_cockpit_contract",
    "tests.test_codex_approval_state",
    "tests.test_cockpit_voice_frontend_retirement",
    "tests.test_cockpit_http_security",
    "tests.test_cockpit_scandocu_proxy",
    "tests.test_safety_quick_checks",
    "tests.test_autosave_continuity",
    "tests.test_worktree_cleanup",
    "tests.test_book_inventory",
    "tests.test_book_thumbnail",
    "tests.test_book_isbn_lookup",
    "tests.test_agent_supervisor",
    "tests.test_agent_supervisor_sleep",
    "tests.test_speech_transcribe",
    "tests.test_email_outbound_tools",
    "tests.test_email_work_outbox",
    "tests.test_work_repository",
    "tests.test_email_work_repository",
    "tests.test_calendar_access_pilot",
    "tests.test_photo_search_pilot",
    "tests.test_photo_library",
    "tests.test_cockpit_photo_library",
    "tests.test_calendar_overview",
    "tests.test_email_calendar_draft",
    "tests.test_email_calendar_assessment",
    "tests.test_email_calendar_review",
    "tests.test_email_calendar_write",
    "tests.test_calendar_writer",
    "tests.test_cockpit_email_calendar",
    "tests.test_cockpit_calendar",
    "tests.test_calendar_agenda",
    "tests.test_calendar_tasks",
    "tests.test_cockpit_calendar_tasks",
    "tests.test_cockpit_calendar_agenda",
    "tests.test_continuous_email_agent",
    "tests.test_email_followups",
    "tests.test_email_followup_monitor",
    "tests.test_email_followup_assessment",
    "tests.test_cockpit_email_followups",
    "tests.test_email_followups_frontend",
    "tests.test_email_visibility_preferences",
    "tests.test_email_proposal_policy",
    "tests.test_email_agent_service",
    "tests.test_email_service_control",
    "tests.test_email_pushcut",
    "tests.test_hourly_email_agent",
    "tests.test_cockpit_email_agent",
    "tests.test_agent_reply",
    "tests.test_email_work_models",
    "tests.test_email_vault_r2_flow",
    "tests.test_document_persistence",
    "tests.test_document_archive_browser",
    "tests.test_document_ai_metadata",
    "tests.test_document_case_service",
    "tests.test_document_due_date_service",
    "tests.test_document_intake_service",
    "tests.test_document_scan_inbox",
    "tests.test_document_lifecycle",
    "tests.test_document_intake_models",
    "tests.test_document_review_service",
    "tests.test_document_search_service",
    "tests.test_document_transactions",
    "tests.test_document_vault_tools",
    "tests.test_document_consistency_audit",
    "tests.test_migrate_cockpit_single_instance",
)


@dataclass(frozen=True)
class SourceMetrics:
    lines: int
    functions: int
    classes: int


ARCHITECTURE_BASELINES = {
    "app/cockpit.py": SourceMetrics(lines=22_465, functions=332, classes=2),
}


def source_metrics(path: Path) -> SourceMetrics:
    source = path.read_text(encoding="utf-8")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(source, filename=str(path))
    functions = sum(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) for node in tree.body)
    classes = sum(isinstance(node, ast.ClassDef) for node in tree.body)
    return SourceMetrics(lines=len(source.splitlines()), functions=functions, classes=classes)


def architecture_messages() -> list[str]:
    messages: list[str] = []
    for relative_path, baseline in ARCHITECTURE_BASELINES.items():
        current = source_metrics(PROJECT_ROOT / relative_path)
        delta = current.lines - baseline.lines
        delta_text = f"{delta:+d} vs baseline"
        messages.append(
            f"- {relative_path}: {current.lines} lines, "
            f"{current.functions} functions, {current.classes} classes ({delta_text})"
        )
        if delta > 0:
            messages.append(
                "  WARNING: monolith grew; prefer a new/extracted module for additional domain logic."
            )
    return messages


def node_binary(*, environment: Mapping[str, str] | None = None) -> str:
    """Find Node even when launchd supplies only the system PATH."""
    environment = os.environ if environment is None else environment
    candidates: list[str] = []
    configured = str(environment.get("NODE_BINARY") or "").strip()
    if configured:
        candidates.append(configured)
    discovered = shutil.which("node", path=environment.get('PATH', os.defpath))
    if discovered:
        candidates.append(discovered)
    candidates.extend(str(path) for path in NODE_FALLBACK_PATHS)
    for candidate in candidates:
        path = Path(candidate).expanduser()
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    raise SystemExit(
        "javascript syntax failed: Node.js nebyl nalezen; nastav NODE_BINARY "
        "nebo nainstaluj node do /opt/homebrew/bin ci /usr/local/bin"
    )


def run_checked(label: str, command: Sequence[str], *, input_text: str | None = None) -> None:
    print(f"\n[{label}] {' '.join(command)}", flush=True)
    started = time.monotonic()
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=False,
        capture_output=True,
        text=True,
        input=input_text,
    )
    elapsed = time.monotonic() - started
    if completed.stdout:
        print(completed.stdout, end="" if completed.stdout.endswith("\n") else "\n", flush=True)
    if completed.stderr:
        print(completed.stderr, end="" if completed.stderr.endswith("\n") else "\n", file=sys.stderr, flush=True)
    if completed.returncode != 0:
        if os.environ.get("GITHUB_ACTIONS", "").lower() == "true":
            detail = (completed.stderr or completed.stdout or "No subprocess output.")[-6_000:]
            escaped = detail.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
            print(f"::error title={label} failed::{escaped}", flush=True)
        raise SystemExit(f"{label} failed with exit code {completed.returncode} after {elapsed:.1f}s")
    print(f"{label}: OK ({elapsed:.1f}s)", flush=True)


def cockpit_javascript_source() -> str:
    project_root = str(PROJECT_ROOT)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from app.cockpit import COCKPIT_HTML

    scripts = re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>", COCKPIT_HTML, flags=re.DOTALL)
    if not scripts:
        raise SystemExit("javascript syntax failed: Cockpit HTML neobsahuje script blok")
    return "\n".join(scripts)


def scandocu_javascript_source() -> str:
    project_root = str(PROJECT_ROOT)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from app.documents.scandocu import SCANDOCU_ARCHIVE_HTML, SCANDOCU_HTML

    scripts = re.findall(
        r"<script(?:\s[^>]*)?>(.*?)</script>",
        SCANDOCU_HTML + SCANDOCU_ARCHIVE_HTML,
        flags=re.DOTALL,
    )
    if not scripts:
        raise SystemExit(
            "ScanDocu javascript syntax failed: stránky neobsahují script blok"
        )
    return "\n".join(scripts)


def human_adam_javascript_source() -> str:
    project_root = str(PROJECT_ROOT)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from app.communication.human_adam_ui import HUMAN_ADAM_HTML

    scripts = re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>", HUMAN_ADAM_HTML, flags=re.DOTALL)
    if not scripts:
        raise SystemExit("Human–Adam javascript syntax failed: stránka neobsahuje script blok")
    return "\n".join(scripts)


def janicka_r2_javascript_source() -> str:
    project_root = str(PROJECT_ROOT)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from app.communication.janicka_r2_cockpit import JANICKA_R2_DOCUMENTS_HTML

    scripts = re.findall(
        r"<script(?:\s[^>]*)?>(.*?)</script>",
        JANICKA_R2_DOCUMENTS_HTML,
        flags=re.DOTALL,
    )
    if not scripts:
        raise SystemExit(
            "Janička R2 javascript syntax failed: stránka neobsahuje script blok"
        )
    return "\n".join(scripts)


def r2_adam_chat_javascript_source() -> str:
    project_root = str(PROJECT_ROOT)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from app.communication.janicka_r2_chat import (
        R2_ADAM_CHAT_HTML,
        R2_ADAM_DOCUMENT_READER_HTML,
    )

    scripts = re.findall(
        r"<script(?:\s[^>]*)?>(.*?)</script>",
        R2_ADAM_CHAT_HTML + R2_ADAM_DOCUMENT_READER_HTML,
        flags=re.DOTALL,
    )
    if not scripts:
        raise SystemExit(
            "R2-Adam chat javascript syntax failed: stránka neobsahuje script blok"
        )
    return "\n".join(scripts)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the canonical Samantha Cockpit quality gate.")
    parser.add_argument(
        "--skip-unit-tests",
        action="store_true",
        help="Run only whitespace, metrics and syntax checks.",
    )
    parser.add_argument(
        "--test-modules", nargs="+", choices=TEST_MODULES,
        help="Run the server-selected targeted modules after all static checks.",
    )
    parser.add_argument(
        "--unit-test-timings",
        type=Path,
        help="Optionally write aggregate module/test timings to JSON; preserves the full suite.",
    )
    parser.add_argument(
        "--skip-git-diff-check",
        action="store_true",
        help="Skip git diff --check (useful outside a Git worktree).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.skip_unit_tests and args.unit_test_timings is not None:
        parser.error("--unit-test-timings requires unit tests")
    if args.skip_unit_tests and args.test_modules:
        parser.error("--test-modules cannot be combined with --skip-unit-tests")
    print("Samantha Cockpit quality gate")
    print("Architecture metrics (informational, never a hard failure):")
    for message in architecture_messages():
        print(message)

    if not args.skip_git_diff_check:
        run_checked("whitespace", ["git", "diff", "--check"])
    run_checked(
        "syntax",
        [sys.executable, "-W", "error::SyntaxWarning", "-m", "py_compile", *COMPILE_PATHS],
    )
    run_checked(
        "javascript syntax",
        [node_binary(), "--check", "-"],
        input_text=cockpit_javascript_source(),
    )
    run_checked(
        "ScanDocu javascript syntax",
        [node_binary(), "--check", "-"],
        input_text=scandocu_javascript_source(),
    )
    run_checked(
        "Library photo worker javascript syntax",
        [node_binary(), "--check", "app/frontend/cockpit/library_image_worker.js"],
    )
    run_checked(
        "Interior mask editor javascript syntax",
        [node_binary(), "--check", "app/frontend/interior_masks/app.js"],
    )
    run_checked(
        "Interior atelier javascript syntax",
        [node_binary(), "--check", "app/frontend/interior/app.js"],
    )
    run_checked("Calendar overview javascript syntax", [node_binary(), "--check", "app/frontend/calendar_overview/app.js"])
    run_checked(
        "Human–Adam javascript syntax",
        [node_binary(), "--check", "-"],
        input_text=human_adam_javascript_source(),
    )
    run_checked(
        "Janička R2 javascript syntax",
        [node_binary(), "--check", "-"],
        input_text=janicka_r2_javascript_source(),
    )
    run_checked(
        "R2-Adam chat javascript syntax",
        [node_binary(), "--check", "-"],
        input_text=r2_adam_chat_javascript_source(),
    )
    run_checked("shell syntax", ["/bin/zsh", "-n", *SHELL_PATHS])
    if not args.skip_unit_tests:
        modules = tuple(args.test_modules) if args.test_modules else TEST_MODULES
        command = [sys.executable, "-m", "unittest", *modules]
        if args.unit_test_timings is not None:
            command = [sys.executable, "-m", "scripts.cockpit_test_timing",
                       "--output", str(args.unit_test_timings), *modules]
        run_checked("unit tests", command)

    print("\nCockpit quality gate: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
