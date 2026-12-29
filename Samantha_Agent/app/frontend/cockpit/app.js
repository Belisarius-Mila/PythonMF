    const statusLine = document.getElementById("statusLine");
    const downloadsBody = document.getElementById("downloadsBody");
    const downloadPills = document.getElementById("downloadPills");
    const backupText = document.getElementById("backupText");
    const vaultText = document.getElementById("vaultText");
    const scanDocuState = document.getElementById("scanDocuState");
    const actionMessage = document.getElementById("actionMessage");
    const refreshBtn = document.getElementById("refreshBtn");
    const scanDocuBtn = document.getElementById("scanDocuBtn");
    const scanDocuReviewBtn = document.getElementById("scanDocuReviewBtn");
    const processNextBtn = document.getElementById("processNextBtn");
    const webAppsBtn = document.getElementById("webAppsBtn");
    const libraryBtn = document.getElementById("libraryBtn");
    const familyCalendarBtn = document.getElementById("familyCalendarBtn");
    const caminoFilmBtn = document.getElementById("caminoFilmBtn");
    const caminoFilmModal = document.getElementById("caminoFilmModal");
    const caminoFilmCloseBtn = document.getElementById("caminoFilmCloseBtn");
    const caminoFilmWindow = window.SamanthaFilmEditor.createWindow(caminoFilmModal, {onResize: () => caminoFilmEditor.resize()});
    const caminoFilmStatus = document.getElementById("caminoFilmStatus");
    const caminoFilmSummary = document.getElementById("caminoFilmSummary");
    const caminoFilmShots = document.getElementById("caminoFilmShots");
    const caminoFilmCreateBtn = document.getElementById("caminoFilmCreateBtn");
    const caminoFilmRefreshBtn = document.getElementById("caminoFilmRefreshBtn");
    const caminoFilmFeedback = window.SamanthaFilmFeedback.create(document.getElementById("caminoFilmFeedback"));
    const caminoFilmEditor = window.SamanthaFilmEditor.create(document.getElementById("caminoFilmEditor"), {feedback: caminoFilmFeedback.report, toolbar: document.getElementById("caminoFilmToolbar")});
    const caminoFilmLibrary = window.SamanthaFilmLibrary.create(caminoFilmModal, {editor: caminoFilmEditor, feedback: caminoFilmFeedback.report, clearFeedback: caminoFilmFeedback.clear});
    const projectsBtn = document.getElementById("projectsBtn");
    const remindersBtn = document.getElementById("remindersBtn");
    const emailProcessingBtn = document.getElementById("emailProcessingBtn");
    const documentsBtn = document.getElementById("documentsBtn");
    const serviceBtn = document.getElementById("serviceBtn");
    const documentsPanel = document.getElementById("documentsPanel");
    const overviewPanel = document.getElementById("overviewPanel");
    const emailHubModal = document.getElementById("emailHubModal");
    const emailHubCloseBtn = document.getElementById("emailHubCloseBtn");
    const emailWorkBtn = document.getElementById("emailWorkBtn");
    const emailArchiveBtn = document.getElementById("emailArchiveBtn");
    const servicePanel = document.getElementById("servicePanel");
    const janickaBtn = document.getElementById("janickaBtn");
    const janickaModal = document.getElementById("janickaModal");
    const janickaCloseBtn = document.getElementById("janickaCloseBtn");
    const janickaFindDocumentBtn = document.getElementById("janickaFindDocumentBtn");
    const janickaR2ChatBtn = document.getElementById("janickaR2ChatBtn");
    const janickaPrintDocumentBtn = document.getElementById("janickaPrintDocumentBtn");
    const janickaEmailBtn = document.getElementById("janickaEmailBtn");
    const janickaLekarnaBtn = document.getElementById("janickaLekarnaBtn");
    const janickaFamilyBtn = document.getElementById("janickaFamilyBtn");
    const janickaRemindersBtn = document.getElementById("janickaRemindersBtn");
    const janickaRecoveryBtn = document.getElementById("janickaRecoveryBtn");
    const janickaWebAppsBtn = document.getElementById("janickaWebAppsBtn");
    const janickaProjectsBtn = document.getElementById("janickaProjectsBtn");
    const janickaCookbookBtn = document.getElementById("janickaCookbookBtn");
    const janickaReturnBtn = document.getElementById("janickaReturnBtn");
    const janickaFamilyModal = document.getElementById("janickaFamilyModal");
    const janickaFamilyCloseBtn = document.getElementById("janickaFamilyCloseBtn");
    const janickaFamilyOrganizerBtn = document.getElementById("janickaFamilyOrganizerBtn");
    const janickaFamilyProjectsBtn = document.getElementById("janickaFamilyProjectsBtn");
    const janickaFamilyStatus = document.getElementById("janickaFamilyStatus");
    const remindersModal = document.getElementById("remindersModal");
    const remindersCloseBtn = document.getElementById("remindersCloseBtn");
    const remindersStatus = document.getElementById("remindersStatus");
    const remindersList = document.getElementById("remindersList");
    const webAppsModal = document.getElementById("webAppsModal");
    const webAppsCloseBtn = document.getElementById("webAppsCloseBtn");
    const webAppsStatus = document.getElementById("webAppsStatus");
    const webAppsList = document.getElementById("webAppsList");
    const libraryModal = document.getElementById("libraryModal");
    const libraryCloseBtn = document.getElementById("libraryCloseBtn");
    const libraryStatus = document.getElementById("libraryStatus");
    const libraryAddUrlBtn = document.getElementById("libraryAddUrlBtn");
    const libraryAddTextBtn = document.getElementById("libraryAddTextBtn");
    const libraryAddBookBtn = document.getElementById("libraryAddBookBtn");
    const libraryArchivePanel = document.getElementById("libraryArchivePanel");
    const libraryTextPanel = document.getElementById("libraryTextPanel");
    const libraryBookPanel = document.getElementById("libraryBookPanel");
    const libraryArchiveUrlInput = document.getElementById("libraryArchiveUrlInput");
    const libraryArchiveCategory = document.getElementById("libraryArchiveCategory");
    const libraryArchiveTagsInput = document.getElementById("libraryArchiveTagsInput");
    const libraryArchiveBtn = document.getElementById("libraryArchiveBtn");
    const libraryArchiveStatus = document.getElementById("libraryArchiveStatus");
    const libraryTextTitleInput = document.getElementById("libraryTextTitleInput");
    const libraryTextCategory = document.getElementById("libraryTextCategory");
    const libraryTextSourceInput = document.getElementById("libraryTextSourceInput");
    const libraryTextSourceNoteInput = document.getElementById("libraryTextSourceNoteInput");
    const libraryTextSaveBtn = document.getElementById("libraryTextSaveBtn");
    const libraryTextTagsInput = document.getElementById("libraryTextTagsInput");
    const libraryTextBodyInput = document.getElementById("libraryTextBodyInput");
    const libraryTextStatus = document.getElementById("libraryTextStatus");
    const libraryTextPhotosInput = document.getElementById("libraryTextPhotosInput");
    const libraryArchivePhotosInput = document.getElementById("libraryArchivePhotosInput");
    const libraryPhotoQueue = document.getElementById("libraryPhotoQueue");
    const libraryPhotoQueueList = document.getElementById("libraryPhotoQueueList");
    const libraryPhotoQueueStatus = document.getElementById("libraryPhotoQueueStatus");
    const libraryBookTitleInput = document.getElementById("libraryBookTitleInput");
    const libraryBookAuthorInput = document.getElementById("libraryBookAuthorInput");
    const libraryBookPublicationYearInput = document.getElementById("libraryBookPublicationYearInput");
    const libraryBookIsbnInput = document.getElementById("libraryBookIsbnInput");
    const libraryBookIsbnPhotoInput = document.getElementById("libraryBookIsbnPhotoInput");
    const libraryBookIsbnPhotoReadBtn = document.getElementById("libraryBookIsbnPhotoReadBtn");
    const libraryBookIsbnPhotoStatus = document.getElementById("libraryBookIsbnPhotoStatus");
    const libraryBookIsbnLookupBtn = document.getElementById("libraryBookIsbnLookupBtn");
    const libraryBookIsbnLookupStatus = document.getElementById("libraryBookIsbnLookupStatus");
    const libraryBookIsbnSourceLink = document.getElementById("libraryBookIsbnSourceLink");
    const libraryBookCatalogComparison = document.getElementById("libraryBookCatalogComparison");
    const libraryBookCatalogDifferences = document.getElementById("libraryBookCatalogDifferences");
    const libraryBookCatalogKeepBtn = document.getElementById("libraryBookCatalogKeepBtn");
    const libraryBookCatalogReplaceBtn = document.getElementById("libraryBookCatalogReplaceBtn");
    const libraryBookLocationInput = document.getElementById("libraryBookLocationInput");
    const libraryBookNewLocationInput = document.getElementById("libraryBookNewLocationInput");
    const libraryBookAddLocationBtn = document.getElementById("libraryBookAddLocationBtn");
    const libraryBookOptionsStatus = document.getElementById("libraryBookOptionsStatus");
    const libraryBookCoverInput = document.getElementById("libraryBookCoverInput");
    const libraryBookCoverPreviewWrap = document.getElementById("libraryBookCoverPreviewWrap");
    const libraryBookCoverPreview = document.getElementById("libraryBookCoverPreview");
    const libraryBookCoverDraftBtn = document.getElementById("libraryBookCoverDraftBtn");
    const libraryBookCoverClearBtn = document.getElementById("libraryBookCoverClearBtn");
    const libraryBookCoverStatus = document.getElementById("libraryBookCoverStatus");
    const libraryBookOcrPhotoInput = document.getElementById("libraryBookOcrPhotoInput");
    const libraryBookOcrReadBtn = document.getElementById("libraryBookOcrReadBtn");
    const libraryBookOcrClearBtn = document.getElementById("libraryBookOcrClearBtn");
    const libraryBookOcrStatus = document.getElementById("libraryBookOcrStatus");
    const libraryBookOcrPreview = document.getElementById("libraryBookOcrPreview");
    const libraryBookOcrTextPreview = document.getElementById("libraryBookOcrTextPreview");
    const libraryBookOcrReplaceBtn = document.getElementById("libraryBookOcrReplaceBtn");
    const libraryBookOcrAppendBtn = document.getElementById("libraryBookOcrAppendBtn");
    const libraryBookOcrDiscardBtn = document.getElementById("libraryBookOcrDiscardBtn");
    const libraryBookSourceInput = document.getElementById("libraryBookSourceInput");
    const libraryBookSummaryInput = document.getElementById("libraryBookSummaryInput");
    const libraryBookSummaryDraftBtn = document.getElementById("libraryBookSummaryDraftBtn");
    const libraryBookSaveBtn = document.getElementById("libraryBookSaveBtn");
    const libraryBookStatus = document.getElementById("libraryBookStatus");
    const libraryAttachmentFileInput = document.getElementById("libraryAttachmentFileInput");
    const libraryAttachmentLabelInput = document.getElementById("libraryAttachmentLabelInput");
    const libraryAttachmentTagsInput = document.getElementById("libraryAttachmentTagsInput");
    const libraryAttachmentNoteInput = document.getElementById("libraryAttachmentNoteInput");
    const libraryAttachmentSaveBtn = document.getElementById("libraryAttachmentSaveBtn");
    const libraryAttachmentStatus = document.getElementById("libraryAttachmentStatus");
    const librarySearchInput = document.getElementById("librarySearchInput");
    const libraryBookFulltext = document.getElementById("libraryBookFulltext");
    const libraryBookFulltextLabel = document.getElementById("libraryBookFulltextLabel");
    const librarySearchBtn = document.getElementById("librarySearchBtn");
    const libraryBookOverview = document.getElementById("libraryBookOverview");
    const libraryBookOverviewCount = document.getElementById("libraryBookOverviewCount");
    const bookFacetSelects = {subjects: document.getElementById("libraryBookSubjectFilter"), groups: document.getElementById("libraryBookGroupFilter"), genres: document.getElementById("libraryBookGenreFilter"), topics: document.getElementById("libraryBookTopicFilter"), languages: document.getElementById("libraryBookLanguageFilter"), author: document.getElementById("libraryBookAuthorFilter"), location: document.getElementById("libraryBookLocationFilter")};
    const libraryBookAuthorFilter = document.getElementById("libraryBookAuthorFilter");
    const libraryBookLocationFilter = document.getElementById("libraryBookLocationFilter");
    const libraryBookClearFiltersBtn = document.getElementById("libraryBookClearFiltersBtn");
    const libraryList = document.getElementById("libraryList");
    const libraryReader = document.getElementById("libraryReader");
    const libraryReaderTitle = document.getElementById("libraryReaderTitle");
    const libraryReaderMeta = document.getElementById("libraryReaderMeta");
    const libraryFullTextNotice = document.getElementById("libraryFullTextNotice");
    const libraryFullTextMessage = document.getElementById("libraryFullTextMessage");
    const libraryShowFullTextBtn = document.getElementById("libraryShowFullTextBtn");
    const libraryReaderText = document.getElementById("libraryReaderText");
    const libraryAttachmentSection = document.getElementById("libraryAttachmentSection");
    const libraryReaderAttachments = document.getElementById("libraryReaderAttachments");
    const libraryAttachmentViewerModal = document.getElementById("libraryAttachmentViewerModal");
    const libraryAttachmentViewerTitle = document.getElementById("libraryAttachmentViewerTitle");
    const libraryAttachmentViewerImage = document.getElementById("libraryAttachmentViewerImage");
    const libraryAttachmentViewerCloseBtn = document.getElementById("libraryAttachmentViewerCloseBtn");
    const libraryEditBtn = document.getElementById("libraryEditBtn");
    const libraryEditPanel = document.getElementById("libraryEditPanel");
    const libraryEditTitleInput = document.getElementById("libraryEditTitleInput");
    const libraryEditCategoryInput = document.getElementById("libraryEditCategoryInput");
    const libraryEditBookFields = document.getElementById("libraryEditBookFields");
    const libraryEditBookAuthorInput = document.getElementById("libraryEditBookAuthorInput");
    const libraryEditBookPublicationYearInput = document.getElementById("libraryEditBookPublicationYearInput");
    const libraryEditBookLocationInput = document.getElementById("libraryEditBookLocationInput");
    const libraryEditBookIsbnInput = document.getElementById("libraryEditBookIsbnInput");
    const libraryEditBookIsbnPhotoInput = document.getElementById("libraryEditBookIsbnPhotoInput");
    const libraryEditBookIsbnPhotoReadBtn = document.getElementById("libraryEditBookIsbnPhotoReadBtn");
    const libraryEditBookIsbnPhotoStatus = document.getElementById("libraryEditBookIsbnPhotoStatus");
    const libraryEditBookIsbnLookupBtn = document.getElementById("libraryEditBookIsbnLookupBtn");
    const libraryEditBookIsbnLookupStatus = document.getElementById("libraryEditBookIsbnLookupStatus");
    const libraryEditBookIsbnSourceLink = document.getElementById("libraryEditBookIsbnSourceLink");
    const libraryEditBookCatalogComparison = document.getElementById("libraryEditBookCatalogComparison");
    const libraryEditBookCatalogDifferences = document.getElementById("libraryEditBookCatalogDifferences");
    const libraryEditBookCatalogKeepBtn = document.getElementById("libraryEditBookCatalogKeepBtn");
    const libraryEditBookCatalogReplaceBtn = document.getElementById("libraryEditBookCatalogReplaceBtn");
    const libraryEditTagsInput = document.getElementById("libraryEditTagsInput");
    const libraryEditSourceInput = document.getElementById("libraryEditSourceInput");
    const libraryEditSourceNoteInput = document.getElementById("libraryEditSourceNoteInput");
    const libraryEditTextInput = document.getElementById("libraryEditTextInput");
    const libraryEditSaveBtn = document.getElementById("libraryEditSaveBtn");
    const libraryEditCancelBtn = document.getElementById("libraryEditCancelBtn");
    const libraryEditStatus = document.getElementById("libraryEditStatus");
    const libraryOpenSourceBtn = document.getElementById("libraryOpenSourceBtn");
    const libraryExportPrepareBtn = document.getElementById("libraryExportPrepareBtn");
    const libraryExportSendBtn = document.getElementById("libraryExportSendBtn");
    const libraryExportStatus = document.getElementById("libraryExportStatus");
    const libraryToReadBtn = document.getElementById("libraryToReadBtn");
    const libraryDoneBtn = document.getElementById("libraryDoneBtn");
    const libraryClearReadStateBtn = document.getElementById("libraryClearReadStateBtn");
    const libraryDeleteBtn = document.getElementById("libraryDeleteBtn");
    const familyCalendarModal = document.getElementById("familyCalendarModal");
    const familyCalendarCloseBtn = document.getElementById("familyCalendarCloseBtn");
    const familyCalendarUpcoming = document.getElementById("familyCalendarUpcoming");
    const familyCalendarDeliveryStatus = document.getElementById("familyCalendarDeliveryStatus");
    const scheduledTaskAlert = document.getElementById("scheduledTaskAlert");
    const scheduledTaskAlertTitle = document.getElementById("scheduledTaskAlertTitle");
    const scheduledTaskStatus = document.getElementById("scheduledTaskStatus");
    const scheduledTaskResults = document.getElementById("scheduledTaskResults");
    const scheduledTaskArchiveCount = document.getElementById("scheduledTaskArchiveCount");
    const scheduledTaskArchiveResults = document.getElementById("scheduledTaskArchiveResults");
    const scheduledTaskActionStatus = document.getElementById("scheduledTaskActionStatus");
    let scheduledTaskActionBusy = false;
    let scheduledTaskObservedAt = 0;
    let familyCalendarDeliveryRequest = 0;
    const familyCalendarPreviewForm = document.getElementById("familyCalendarPreviewForm");
    const familyCalendarRecipientOne = document.getElementById("familyCalendarRecipientOne");
    const familyCalendarRecipientTwo = document.getElementById("familyCalendarRecipientTwo");
    const familyCalendarPreviewBtn = document.getElementById("familyCalendarPreviewBtn");
    const familyCalendarPreviewStatus = document.getElementById("familyCalendarPreviewStatus");
    const familyCalendarPreviewResults = document.getElementById("familyCalendarPreviewResults");
    const familyCalendarForm = document.getElementById("familyCalendarForm");
    const familyCalendarFormTitle = document.getElementById("familyCalendarFormTitle");
    const familyCalendarPersonId = document.getElementById("familyCalendarPersonId");
    const familyCalendarNameInput = document.getElementById("familyCalendarNameInput");
    const familyCalendarRelationInput = document.getElementById("familyCalendarRelationInput");
    const familyCalendarBirthDateInput = document.getElementById("familyCalendarBirthDateInput");
    const familyCalendarNameDayDayInput = document.getElementById("familyCalendarNameDayDayInput");
    const familyCalendarNameDayMonthInput = document.getElementById("familyCalendarNameDayMonthInput");
    const familyCalendarRemindersInput = document.getElementById("familyCalendarRemindersInput");
    const familyCalendarActiveInput = document.getElementById("familyCalendarActiveInput");
    const familyCalendarSaveBtn = document.getElementById("familyCalendarSaveBtn");
    const familyCalendarResetBtn = document.getElementById("familyCalendarResetBtn");
    const familyCalendarFormStatus = document.getElementById("familyCalendarFormStatus");
    const familyCalendarStatus = document.getElementById("familyCalendarStatus");
    const familyCalendarTableBody = document.getElementById("familyCalendarTableBody");
    const projectsModal = document.getElementById("projectsModal");
    const projectsCloseBtn = document.getElementById("projectsCloseBtn");
    const projectsStatus = document.getElementById("projectsStatus");
    const projectsList = document.getElementById("projectsList");
    const quickNotesModal = document.getElementById("quickNotesModal");
	    const quickNotesCloseBtn = document.getElementById("quickNotesCloseBtn");
	    const quickNotesStatus = document.getElementById("quickNotesStatus");
	    const quickNotesList = document.getElementById("quickNotesList");
    const urgentRemindersModal = document.getElementById("urgentRemindersModal");
    const urgentRemindersCloseBtn = document.getElementById("urgentRemindersCloseBtn");
    const urgentRemindersStatus = document.getElementById("urgentRemindersStatus");
    const urgentRemindersList = document.getElementById("urgentRemindersList");
	    const recoveryModal = document.getElementById("recoveryModal");
	    const recoveryCloseBtn = document.getElementById("recoveryCloseBtn");
	    const recoveryStatus = document.getElementById("recoveryStatus");
	    const recoveryAutosave = document.getElementById("recoveryAutosave");
	    const recoveryGit = document.getElementById("recoveryGit");
		    const recoveryProject = document.getElementById("recoveryProject");
		    const recoveryHandoffs = document.getElementById("recoveryHandoffs");
		    const recoveryCommands = document.getElementById("recoveryCommands");
    const commandCheatsheetModal = document.getElementById("commandCheatsheetModal");
    const commandCheatsheetCloseBtn = document.getElementById("commandCheatsheetCloseBtn");
    const commandCheatsheetStatus = document.getElementById("commandCheatsheetStatus");
    const commandCheatsheetList = document.getElementById("commandCheatsheetList");
    const recoveryCommandCheatsheetBtn = document.getElementById("recoveryCommandCheatsheetBtn");
    const diagnosticsModal = document.getElementById("diagnosticsModal");
    const diagnosticsCloseBtn = document.getElementById("diagnosticsCloseBtn");
    const diagnosticsStatus = document.getElementById("diagnosticsStatus");
    const diagnosticsStatusSignals = document.getElementById("diagnosticsStatusSignals");
    const diagnosticsFrontend = document.getElementById("diagnosticsFrontend");
    const diagnosticsEndpointList = document.getElementById("diagnosticsEndpointList");
    const diagnosticsErrorList = document.getElementById("diagnosticsErrorList");
		    const quantitativeModal = document.getElementById("quantitativeModal");
    const quantitativeCloseBtn = document.getElementById("quantitativeCloseBtn");
    const quantitativeStatus = document.getElementById("quantitativeStatus");
    const quantitativeCurrent = document.getElementById("quantitativeCurrent");
    const quantitativePrevious = document.getElementById("quantitativePrevious");
    const quantitativeDiffTotals = document.getElementById("quantitativeDiffTotals");
    const quantitativeDiffList = document.getElementById("quantitativeDiffList");
    const projectAuditModal = document.getElementById("projectAuditModal");
    const projectAuditCloseBtn = document.getElementById("projectAuditCloseBtn");
    const projectAuditSaveBtn = document.getElementById("projectAuditSaveBtn");
    const projectAuditStatus = document.getElementById("projectAuditStatus");
    const projectAuditRecentList = document.getElementById("projectAuditRecentList");
    const projectAuditText = document.getElementById("projectAuditText");
    const humanAdamOpenBtn = document.getElementById("humanAdamOpenBtn");
    const dashboardDocuments = document.getElementById("dashboardDocuments");
    const dashboardScanDocu = document.getElementById("dashboardScanDocu");
    const dashboardReminders = document.getElementById("dashboardReminders");
    const dashboardProjects = document.getElementById("dashboardProjects");
    const dashboardQuantitative = document.getElementById("dashboardQuantitative");
    const dashboardConsistency = document.getElementById("dashboardConsistency");
    const dashboardQuickNotes = document.getElementById("dashboardQuickNotes");
    const dashboardBackup = document.getElementById("dashboardBackup");
    const dashboardGit = document.getElementById("dashboardGit");
    const dashboardOverall = document.getElementById("dashboardOverall");
    const dashboardOverallLabel = document.getElementById("dashboardOverallLabel");
    const dashboardOverallReason = document.getElementById("dashboardOverallReason");
    const dashboardTerminalBtn = document.getElementById("dashboardTerminalBtn");
		    const dashboardQuantitativeBtn = document.getElementById("dashboardQuantitativeBtn");
    const dashboardProjectAuditBtn = document.getElementById("dashboardProjectAuditBtn");
		    const dashboardQuickNotesBtn = document.getElementById("dashboardQuickNotesBtn");
    const dashboardRecoveryBtn = document.getElementById("dashboardRecoveryBtn");
    const dashboardCommandCheatsheetBtn = document.getElementById("dashboardCommandCheatsheetBtn");
    const autosaveCleanupPreviewBtn = document.getElementById("autosaveCleanupPreviewBtn");
    const autosaveCleanupApplyBtn = document.getElementById("autosaveCleanupApplyBtn");
    const autosaveCleanupStatus = document.getElementById("autosaveCleanupStatus");
    const autosaveCleanupOutput = document.getElementById("autosaveCleanupOutput");
    const autosaveState = document.getElementById("autosaveState");
    const autosaveDetail = document.getElementById("autosaveDetail");
    const autosaveRetention = document.getElementById("autosaveRetention");
    const dashboardDiagnosticsBtn = document.getElementById("dashboardDiagnosticsBtn");
    const dashboardRestartBtn = document.getElementById("dashboardRestartBtn");
			const awakeModeCard = document.getElementById("awakeModeCard");
			const awakeModeStatus = document.getElementById("awakeModeStatus");
			const awakeModeCountdown = document.getElementById("awakeModeCountdown");
			const awakeModeActions = document.getElementById("awakeModeActions");
			const awakeModeStopBtn = document.getElementById("awakeModeStopBtn");
			const awakeModeDurationButtons = Array.from(document.querySelectorAll("[data-awake-mode-hours]"));
			    const dashboardSpeakBtn = document.getElementById("dashboardSpeakBtn");
			    const dashboardSpeakSelectionBtn = document.getElementById("dashboardSpeakSelectionBtn");
    const codexApprovalCard = document.getElementById("codexApprovalCard");
    const codexApprovalReason = document.getElementById("codexApprovalReason");
    const codexApprovalCommand = document.getElementById("codexApprovalCommand");
    const codexApprovalRisk = document.getElementById("codexApprovalRisk");
    const codexApprovalNextStep = document.getElementById("codexApprovalNextStep");
    const codexApprovalConfirmationBlock = document.getElementById("codexApprovalConfirmationBlock");
    const codexApprovalConfirmationText = document.getElementById("codexApprovalConfirmationText");
    const codexApprovalConfirmationInput = document.getElementById("codexApprovalConfirmationInput");
    const codexApprovalCopyConfirmationBtn = document.getElementById("codexApprovalCopyConfirmationBtn");
    const codexApprovalOpenHumanAdamBtn = document.getElementById("codexApprovalOpenHumanAdamBtn");
    const codexApprovalClearBtn = document.getElementById("codexApprovalClearBtn");
    const urgentReminderAlert = document.getElementById("urgentReminderAlert");
    const urgentReminderAlertTitle = document.getElementById("urgentReminderAlertTitle");
    const urgentReminderAlertList = document.getElementById("urgentReminderAlertList");
    const urgentReminderAlertBtn = document.getElementById("urgentReminderAlertBtn");
    const newPdfCount = document.getElementById("newPdfCount");
    const problemCount = document.getElementById("problemCount");
    const newPdfList = document.getElementById("newPdfList");
    const problemList = document.getElementById("problemList");
    const documentIntakeCount = document.getElementById("documentIntakeCount");
    const documentIntakeSummary = document.getElementById("documentIntakeSummary");
    const documentIntakeList = document.getElementById("documentIntakeList");
    const documentIntakeSourceList = document.getElementById("documentIntakeSourceList");
    const documentIntakeSources = document.getElementById("documentIntakeSources");
    const documentCasesCount = document.getElementById("documentCasesCount");
    const documentCasesStatus = document.getElementById("documentCasesStatus");
    const documentCasesList = document.getElementById("documentCasesList");
    const documentDueCount = document.getElementById("documentDueCount");
    const documentDueStatus = document.getElementById("documentDueStatus");
    const documentDueList = document.getElementById("documentDueList");
    const reviewReportCount = document.getElementById("reviewReportCount");
    const reviewReportBtn = document.getElementById("reviewReportBtn");
    const reviewReportStatus = document.getElementById("reviewReportStatus");
    const reviewReportList = document.getElementById("reviewReportList");
    const documentSearchInput = document.getElementById("documentSearchInput");
    const documentSearchBtn = document.getElementById("documentSearchBtn");
    const documentSearchStatus = document.getElementById("documentSearchStatus");
    const documentSearchResults = document.getElementById("documentSearchResults");
    const frontendHealthJs = document.getElementById("frontendHealthJs");
    const frontendHealthButtons = document.getElementById("frontendHealthButtons");
    const frontendHealthApi = document.getElementById("frontendHealthApi");
    const frontendHealthError = document.getElementById("frontendHealthError");
    const actionQueueStatus = document.getElementById("actionQueueStatus");
    const actionQueueList = document.getElementById("actionQueueList");
    const decisionCockpitStatus = document.getElementById("decisionCockpitStatus");
    const decisionCockpitList = document.getElementById("decisionCockpitList");
    const decisionCockpitSuggestionCount = document.getElementById("decisionCockpitSuggestionCount");
    const decisionCockpitSuggestionStatus = document.getElementById("decisionCockpitSuggestionStatus");
    const decisionCockpitSuggestionList = document.getElementById("decisionCockpitSuggestionList");
    const readingStatusOptions = [
      ["ok", "OK"],
      ["needs_review", "k revizi"],
      ["unreadable", "nečitelné"],
      ["superseded", "nahrazeno lepší kopií"]
    ];
    let currentProjects = [];
    let currentProjectFilter = "all";
    let currentLibraryCategory = "recipes";
    let currentLibraryReadStateFilter = "";
    let currentLibraryItems = [];
    let currentLibraryBookOverviewItems = [];
    let currentLibraryBookView = "all";
    let currentLibrarySelectedId = "";
    let currentLibrarySelectedItem = null;
    let currentLibrarySelectedText = "";
    let currentLibrarySourceUrl = "";
    let libraryAttachmentViewerReturnFocus = null;
    let currentLibraryExport = null;
    let currentFamilyCalendarPeople = [];
    let familyCalendarEditorDirty = false;
    let libraryEditorDirty = false;
    let libraryItemRequest = 0;
    let libraryListRequest = 0;
    const libraryTravel = LibraryTravel.create({document, modal: libraryModal, list: libraryList,
      readerTitle: libraryReaderTitle, attachmentUrl: libraryAttachmentUrl, openImage: openLibraryAttachmentViewer,
      beforeBack: () => closeLibraryEditor(),
      onBack: () => { libraryItemRequest++; currentLibrarySelectedId = ""; updateLibraryReadStateButtons(null); },
      add: mode => toggleLibraryAddMode(mode),
      selectCategory: (category, readState) => loadLibraryCategory(category, readState),
    });
    let libraryBookCoverObjectUrl = "";
    let libraryBookOcrFiles = [];
    let libraryBookOcrDraftText = "";
    const bookClassifications = {create: null, edit: null};
    const bookSubjectInputs = {create: document.getElementById("libraryBookSubjectInput"), edit: document.getElementById("libraryEditBookSubjectInput")};
    const bookSubjectManual = {create: false, edit: false};
    const bookGroupInputs = {create: document.getElementById("libraryBookGroupInput"), edit: document.getElementById("libraryEditBookGroupInput")};
    const bookGroupManual = {create: false, edit: false};
    Object.values(bookSubjectInputs).forEach(input => LibraryBookFacets.fillSubjects(input, [], document));
    function showBookClassification(target, value, item = null) {
      bookClassifications[target] = value || null;
      if (item) bookSubjectManual[target] = item.book_subjects_origin === "manual";
      if (item) bookGroupManual[target] = item.book_groups_origin === "manual";
      if (item || !bookSubjectManual[target]) LibraryBookFacets.fillSubjects(bookSubjectInputs[target], item ? item.book_subjects : value && value.subjects || [], document);
      const selected = item ? (item.book_groups || []).map(group => group.code) : bookGroupManual[target]
        ? LibraryBookFacets.selectedGroups(bookGroupInputs[target]) : (value && value.groups || []).map(group => group.code);
      LibraryBookFacets.fillGroups(bookGroupInputs[target], LibraryBookFacets.selectedSubjects(bookSubjectInputs[target]), selected, value && value.groups, document);
      document.getElementById(target === "edit" ? "libraryEditBookClassification" : "libraryBookClassification").textContent = LibraryBookFacets.describe(value,
        bookSubjectManual[target] ? LibraryBookFacets.selectedSubjects(bookSubjectInputs[target]) : null,
        bookGroupManual[target] ? LibraryBookFacets.manualGroupEntries(LibraryBookFacets.selectedGroups(bookGroupInputs[target])) : null);
    }
    function bookClassificationPayload(target, isbn) {
      const value = bookClassifications[target];
      const payload = bookSubjectManual[target] ? {book_subjects_manual: LibraryBookFacets.selectedSubjects(bookSubjectInputs[target])} : {};
      if (bookGroupManual[target]) payload.book_groups_manual = LibraryBookFacets.selectedGroups(bookGroupInputs[target]);
      try { if (value && SamanthaBookQuick.normalizeISBN(value.isbn) === SamanthaBookQuick.normalizeISBN(isbn)) payload.book_classification = value; }
      catch (_err) { /* A manual subject also works for a book without an ISBN. */ }
      return payload;
    }
    let pendingLibraryBookCatalogComparison = null;
    let pendingLibraryEditBookCatalogComparison = null;
    let libraryBookOptions = {
      locations: ["obývák", "jídelna", "půda"],
    };
    let currentQuantitative = null;
    let frontendLastError = "";
    let frontendErrorHistory = [];
    let dashboardStatusSignals = {};
    const maxLibraryImageBytes = LibraryPhotos.MAX_INPUT;
    let libraryBookCoverTask = null;
    const libraryPhotos = new LibraryPhotos.Queue({
      upload: async (task) => {
        const target = task.target;
        const imageDataUrl = await blobToDataUrl(task.prepared.blob);
        return postJson("/api/library/attachment/add", {
          article_id: target.id, request_id: task.id, image_data_url: imageDataUrl,
          filename: task.prepared.filename, category: target.category,
          label: target.label || defaultLibraryPhotoLabel(target.category),
          role: target.role || (target.category === "recipes" ? "handwritten_recipe_scan" : "supporting_image"),
          tags: target.tags || "", note: target.note || "",
        });
      },
      changed: renderLibraryPhotoQueue,
      attached: (data, target) => refreshLibraryItemAfterAttachment(data.item || {}, target.id),
    });

    function defaultLibraryPhotoLabel(category) {
      return category === "travel_places" ? "Ilustrační foto" : (category === "recipes" ? "Ručně psaný recept" : "Doprovodná fotografie");
    }

    function renderLibraryPhotoQueue() {
      libraryPhotoQueue.classList.toggle("hidden", libraryPhotos.tasks.length === 0);
      const unfinished = libraryPhotos.tasks.filter((task) => task.state !== "attached").length;
      document.getElementById("libraryPhotosClearDoneBtn").disabled = !libraryPhotos.tasks.some((task) => task.state === "attached");
      libraryPhotoQueueStatus.textContent = unfinished
        ? `Zbývá ${unfinished} fotografií. Můžeš dál psát; tuto stránku nech otevřenou do dokončení přenosu.`
        : "Všechny fotografie byly připojené.";
      libraryPhotoQueueList.replaceChildren();
      for (const task of libraryPhotos.tasks) {
        const row = document.createElement("div");
        row.className = "library-photo-row";
        row.dataset.photoId = task.id;
        if (task.preview) {
          const preview = document.createElement("img");
          preview.src = task.preview;
          preview.alt = "Náhled připravené fotografie";
          row.appendChild(preview);
        }
        const text = document.createElement("div");
        text.className = "library-photo-row-text";
        text.textContent = task.name;
        const detail = document.createElement("small");
        const destination = task.target || task.hint;
        const targetName = destination ? destination.title || "Vybraná karta" : ({text: "Nový text", url: "Nový příspěvek z webu", cover: "Nová kniha"}[task.group] || "Vybraná karta");
        const states = {preparing: "Připravuji", ready: "Připraveno", queued: "Čeká na přenos", uploading: "Připojuji", attached: "Připojeno", error: "Nepodařilo se"};
        const size = task.prepared ? ` · ${Math.ceil(task.prepared.blob.size / 1024)} KiB` : "";
        detail.textContent = `${targetName} · ${states[task.state] || task.state}${size}${task.error ? ": " + task.error : ""}${!task.target && task.state === "ready" ? " · čeká na potvrzení uložení" : ""}`;
        text.appendChild(detail);
        row.appendChild(text);
        const button = (label, action) => {
          const node = document.createElement("button");
          node.type = "button"; node.className = "secondary"; node.textContent = label;
          node.addEventListener("click", action); row.appendChild(node);
        };
        if (task.state === "error") button("Zkusit znovu", () => libraryPhotos.retry(task));
        if (task.hint && !task.target && task.hint.id !== currentLibrarySelectedId) {
          button("Zobrazit kartu", () => loadLibraryItem(task.hint.id));
        }
        if (!task.sending) button(task.state === "attached" ? "Skrýt" : (task.target ? "Ukončit připojování" : "Odebrat z výběru"), () => {
          if (task === libraryBookCoverTask) clearLibraryBookCover();
          else libraryPhotos.remove(task);
        });
        libraryPhotoQueueList.appendChild(row);
      }
    }

    function selectLibraryPhotos(input, group) {
      const hint = group === "attachment" && currentLibrarySelectedItem
        ? {id: currentLibrarySelectedId, title: currentLibrarySelectedItem.title, category: currentLibrarySelectedItem.category}
        : null;
      if (group === "attachment" && !hint) return;
      for (const file of Array.from(input.files || [])) libraryPhotos.add(file, group, hint);
      input.value = "";
    }

    function bindLibraryPhotos(tasks, item, extra = {}) {
      libraryPhotos.bind(tasks, {id: item.id, title: item.title, category: item.category || "other", ...extra});
    }

    async function preparedLibraryPhotoDataUrl(file) {
      const prepared = await LibraryPhotos.prepare(file, "recognition");
      return blobToDataUrl(prepared.blob);
    }

    function escapeHtml(value) {
      return String(value || "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
    }

    function blobToDataUrl(blob) {
      return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.addEventListener("load", () => resolve(String(reader.result || "")), {once: true});
        reader.addEventListener("error", () => reject(reader.error || new Error("Soubor se nepodařilo přečíst.")), {once: true});
        reader.readAsDataURL(blob);
      });
    }

    function setHealthValue(node, text, className) {
      if (!node) return;
      node.textContent = text;
      node.className = `health-value ${className || ""}`.trim();
    }

    function recordFrontendError(error) {
      const text = String(error && (error.message || error.reason || error) || "neznámá chyba");
      frontendLastError = text;
      frontendErrorHistory = [
        {createdAt: new Date().toISOString(), text},
        ...frontendErrorHistory
      ].slice(0, 8);
      setHealthValue(frontendHealthError, text.slice(0, 220), "bad");
    }

    function clearFrontendErrorsMatching(matchText) {
      if (!matchText) return;
      frontendErrorHistory = frontendErrorHistory.filter((item) => !String(item.text || "").includes(matchText));
      if (frontendLastError.includes(matchText)) {
        frontendLastError = "";
      }
      if (!frontendLastError) {
        setHealthValue(frontendHealthError, "žádná", "ok");
      }
    }

    function frontendErrorLooksRecoverableNetwork(text) {
      const value = String(text || "").toLowerCase();
      return value.includes("load failed")
        || value.includes("failed to fetch")
        || value.includes("networkerror")
        || value.includes("network error")
        || value.includes("api health selhal:");
    }

    function clearRecoverableFrontendNetworkErrors() {
      frontendErrorHistory = frontendErrorHistory.filter((item) => !frontendErrorLooksRecoverableNetwork(item.text));
      if (frontendErrorLooksRecoverableNetwork(frontendLastError)) {
        frontendLastError = "";
      }
      if (!frontendLastError) {
        setHealthValue(frontendHealthError, "žádná", "ok");
      }
    }

    window.addEventListener("error", (event) => {
      recordFrontendError(event.error || event.message || "frontend error");
      setHealthValue(frontendHealthJs, "chyba ve frontendu", "bad");
    });
    window.addEventListener("unhandledrejection", (event) => {
      recordFrontendError(event.reason || "unhandled promise rejection");
      setHealthValue(frontendHealthJs, "chyba ve frontendu", "bad");
    });

    let lastSelectedSpeechText = "";
    function captureSelectedSpeechText() {
      const selected = (window.getSelection ? window.getSelection().toString() : "").trim();
      if (selected) {
        lastSelectedSpeechText = selected;
      }
      return selected;
    }
    document.addEventListener("selectionchange", captureSelectedSpeechText);
    document.addEventListener("mouseup", captureSelectedSpeechText);
    document.addEventListener("keyup", captureSelectedSpeechText);

    function verifyUiElementsPresent() {
      const requiredIds = [
        "refreshBtn",
        "serviceBtn",
        "servicePanel",
        "janickaBtn",
        "janickaCloseBtn",
        "janickaFindDocumentBtn",
        "janickaR2ChatBtn",
        "janickaPrintDocumentBtn",
        "janickaEmailBtn",
        "janickaLekarnaBtn",
        "janickaFamilyBtn",
        "janickaRemindersBtn",
        "janickaRecoveryBtn",
        "janickaWebAppsBtn",
        "janickaProjectsBtn",
        "janickaCookbookBtn",
        "janickaReturnBtn",
        "janickaFamilyCloseBtn",
        "janickaFamilyOrganizerBtn",
        "janickaFamilyProjectsBtn",
        "webAppsBtn",
        "libraryBtn",
        "libraryCloseBtn",
        "libraryArchiveUrlInput",
        "libraryArchiveCategory",
        "libraryArchiveTagsInput",
        "libraryArchiveBtn",
        "libraryTextTitleInput",
        "libraryTextCategory",
        "libraryTextSourceInput",
        "libraryTextSaveBtn",
        "libraryTextTagsInput",
        "libraryTextBodyInput",
        "libraryAddBookBtn",
        "libraryBookPanel",
        "libraryBookTitleInput",
        "libraryBookAuthorInput",
        "libraryBookIsbnInput",
        "libraryBookIsbnPhotoInput",
        "libraryBookIsbnPhotoReadBtn",
        "libraryBookIsbnPhotoStatus",
        "libraryBookIsbnLookupBtn",
        "libraryBookIsbnLookupStatus",
        "libraryBookIsbnSourceLink",
        "libraryBookLocationInput",
        "libraryBookNewLocationInput",
        "libraryBookAddLocationBtn",
        "libraryBookOptionsStatus",
        "libraryBookCoverInput",
        "libraryBookCoverPreviewWrap",
        "libraryBookCoverPreview",
        "libraryBookCoverDraftBtn",
        "libraryBookCoverClearBtn",
        "libraryBookCoverStatus",
        "libraryBookOcrPhotoInput",
        "libraryBookOcrReadBtn",
        "libraryBookOcrClearBtn",
        "libraryBookOcrStatus",
        "libraryBookOcrPreview",
        "libraryBookOcrTextPreview",
        "libraryBookOcrReplaceBtn",
        "libraryBookOcrAppendBtn",
        "libraryBookOcrDiscardBtn",
        "libraryBookSourceInput",
        "libraryBookSummaryInput",
        "libraryBookSummaryDraftBtn",
        "libraryBookSaveBtn",
        "libraryBookStatus",
        "libraryAttachmentFileInput",
        "libraryAttachmentLabelInput",
        "libraryAttachmentTagsInput",
        "libraryAttachmentNoteInput",
        "libraryAttachmentSaveBtn",
        "libraryAttachmentStatus",
        "librarySearchInput",
        "libraryBookFulltext",
        "libraryBookFulltextLabel",
        "librarySearchBtn",
        "libraryBookOverview",
        "libraryBookOverviewCount",
        "libraryBookAuthorFilter",
        "libraryBookLocationFilter",
        "libraryBookClearFiltersBtn",
        "libraryReader",
        "libraryReaderAttachments",
        "libraryEditBtn",
        "libraryEditPanel",
        "libraryEditTitleInput",
        "libraryEditCategoryInput",
        "libraryEditBookFields",
        "libraryEditBookAuthorInput",
        "libraryEditBookLocationInput",
        "libraryEditBookIsbnInput",
        "libraryEditBookIsbnPhotoInput",
        "libraryEditBookIsbnPhotoReadBtn",
        "libraryEditBookIsbnPhotoStatus",
        "libraryEditBookIsbnLookupBtn",
        "libraryEditBookIsbnLookupStatus",
        "libraryEditBookIsbnSourceLink",
        "libraryEditTagsInput",
        "libraryEditSourceInput",
        "libraryEditSourceNoteInput",
        "libraryEditTextInput",
        "libraryEditSaveBtn",
        "libraryEditCancelBtn",
        "libraryEditStatus",
        "libraryExportPrepareBtn",
        "libraryExportSendBtn",
        "libraryExportStatus",
        "libraryToReadBtn",
        "libraryDoneBtn",
        "libraryClearReadStateBtn",
        "libraryDeleteBtn",
        "projectsBtn",
        "remindersBtn",
        "emailProcessingBtn",
        "documentsBtn",
        "documentsPanel",
        "emailHubModal",
        "emailHubCloseBtn",
        "emailWorkBtn",
        "emailArchiveBtn",
        "scanDocuBtn",
        "scanDocuReviewBtn",
        "dashboardDocuments",
        "dashboardTerminalBtn",
        "dashboardQuantitativeBtn",
        "dashboardQuickNotesBtn",
        "dashboardRecoveryBtn",
        "dashboardCommandCheatsheetBtn",
        "recoveryCommandCheatsheetBtn",
        "commandCheatsheetModal",
        "commandCheatsheetCloseBtn",
        "commandCheatsheetStatus",
        "commandCheatsheetList",
        "autosaveCleanupPreviewBtn",
        "autosaveCleanupApplyBtn",
        "autosaveCleanupStatus",
        "autosaveCleanupOutput",
        "dashboardRestartBtn",
        "awakeModeCard",
        "awakeModeStatus",
        "awakeModeCountdown",
        "awakeModeActions",
        "awakeModeStopBtn",
        "dashboardSpeakBtn",
        "dashboardSpeakSelectionBtn",
        "codexApprovalCard",
        "codexApprovalReason",
        "codexApprovalCommand",
        "codexApprovalRisk",
        "codexApprovalNextStep",
        "codexApprovalCopyConfirmationBtn",
        "codexApprovalOpenHumanAdamBtn",
        "codexApprovalClearBtn",
        "urgentReminderAlertBtn",
        "reviewReportBtn",
        "documentSearchBtn",
        "processNextBtn"
      ];
      const missing = requiredIds.filter((id) => !document.getElementById(id));
      if (missing.length) {
        setHealthValue(frontendHealthButtons, `chybí ${missing.length}: ${missing.slice(0, 3).join(", ")}`, "bad");
        recordFrontendError(`Chybí prvky UI: ${missing.join(", ")}`);
        return false;
      }
      setHealthValue(frontendHealthButtons, "přítomné", "ok");
      return true;
    }

    const healthRecoveryAutosave = window.SamanthaHealthRecoveryAutosave.create({
      elements: {
        autosaveCleanupApplyBtn,
        autosaveState,
        autosaveDetail,
        autosaveRetention,
        autosaveCleanupOutput,
        autosaveCleanupPreviewBtn,
        autosaveCleanupStatus,
        diagnosticsEndpointList,
        diagnosticsErrorList,
        diagnosticsFrontend,
        diagnosticsModal,
        diagnosticsStatus,
        diagnosticsStatusSignals,
        frontendHealthApi,
        frontendHealthError,
        frontendHealthJs,
        recoveryAutosave,
        recoveryCommands,
        recoveryGit,
        recoveryHandoffs,
        recoveryModal,
        recoveryProject,
        recoveryStatus,
        servicePanel,
      },
      clearRecoverableFrontendNetworkErrors,
      dashboardStatusPriority,
      dashboardStatusRank,
      fetchJson,
      getDashboardStatusSignals: () => dashboardStatusSignals,
      getFrontendErrorState: () => ({
        history: frontendErrorHistory,
        lastError: frontendLastError,
      }),
      maybeReturnToJanicka,
      postJson,
      recordFrontendError,
      refresh,
      setHealthValue,
      setDashboardStatusSignal,
      showMessage,
      verifyUiElementsPresent,
    });
    const {
      applyAutosaveCleanup,
      closeDiagnosticsModal,
      closeRecoveryModal,
      openDiagnosticsModal,
      openRecoveryModal,
      previewAutosaveCleanup,
      refreshAutosaveStatus,
      runFrontendHealthCheck,
    } = healthRecoveryAutosave;

    function statusClass(value) {
      if (value === "new") return "ok";
      if (value === "already_in_vault" || value === "imported" || value === "skipped") return "warn";
      if (value === "invalid") return "bad";
      return "";
    }

    const actionFeedback = document.getElementById("actionFeedback");
    const actionMessageCloseBtn = document.getElementById("actionMessageCloseBtn");
    const actionMessageLink = document.getElementById("actionMessageLink");
    let actionMessageReturnFocus = null;

    function placeActionFeedback() {
      // Keep the live region inside the active dialog's accessibility scope.
      const visibleDialogs = Array.from(document.querySelectorAll('.modal-backdrop:not(.hidden)'));
      const topDialog = visibleDialogs.reduce((top, dialog) => (
        !top || Number(getComputedStyle(dialog).zIndex) >= Number(getComputedStyle(top).zIndex)
          ? dialog : top
      ), null);
      const host = topDialog || document.body;
      if (actionFeedback.parentElement !== host) host.appendChild(actionFeedback);
    }

    const actionFeedbackObserver = new MutationObserver(placeActionFeedback);
    document.querySelectorAll('.modal-backdrop').forEach(dialog => {
      actionFeedbackObserver.observe(dialog, {attributes: true, attributeFilter: ["class"]});
    });
    actionMessageCloseBtn.addEventListener("click", () => {
      const restoreFocus = actionFeedback.contains(document.activeElement);
      showMessage("");
      if (restoreFocus && actionMessageReturnFocus?.isConnected
          && actionMessageReturnFocus.getClientRects().length && !actionMessageReturnFocus.disabled) {
        actionMessageReturnFocus.focus({preventScroll: true});
      }
    });

    function showMessage(text, targetUrl = "") {
      if (text && !actionFeedback.contains(document.activeElement)) {
        actionMessageReturnFocus = document.activeElement;
      }
      placeActionFeedback();
      actionFeedback.classList.toggle("hidden", !text);
      actionMessage.textContent = text || "";
      actionMessageLink.classList.add("hidden");
      actionMessageLink.removeAttribute("href");
      if (text && targetUrl) {
        try {
          const target = new URL(targetUrl, window.location.href);
          if (["http:", "https:"].includes(target.protocol)) {
            actionMessageLink.href = target.href;
            actionMessageLink.classList.remove("hidden");
          }
        } catch (_) { /* Keep the message visible even when the URL is invalid. */ }
      }
    }

    const FULL_STATUS_MONITOR_MS = 5 * 60 * 1000;
    const INTAKE_EMAIL_MONITOR_MS = 30 * 60 * 1000;
    const QUICK_NOTES_MONITOR_MS = 30 * 1000;
    const URGENT_REMINDERS_MONITOR_MS = 30 * 1000;
    const AWAKE_MODE_MONITOR_MS = 60 * 1000;
    let refreshInFlight = false;
    let liveStatusRefreshInFlight = false;
    let quickNotesRefreshInFlight = false;
    let urgentRemindersRefreshInFlight = false;
    let decisionCockpitRefreshInFlight = false;
    let decisionCockpitRefreshQueued = false;
    let emailIntakeMonitorInFlight = false;
    let lastMainRefreshStartedAt = 0;
    let lastCodexApprovalActive = false;
    let awakeModeRefreshInFlight = false;
    let awakeModeBusy = false;
    let awakeModeRemainingSeconds = 0;
    let awakeModeActive = false;
    let latestMainStatusData = null;
    let latestDocumentIntakeData = null;
    let lastEmailIntakeMonitor = {
      generated_at: "",
      count: 0,
      raw_count: 0,
      filtered_out_count: 0,
      items: [],
      message: "E-mailové hlavičky zatím nebyly automaticky zkontrolované.",
      unavailable: []
    };

    async function refresh(options = {}) {
      if (refreshInFlight) return;
      refreshInFlight = true;
      lastMainRefreshStartedAt = Date.now();
      const silent = options.silent === true;
      const includeSecondary = options.includeSecondary !== false;
      refreshBtn.disabled = true;
      if (!silent) {
        statusLine.textContent = "Načítám stav...";
      }
      try {
        const data = await fetchJsonWithTimeout("/api/status", 15000);
        if (!data || data.ok === false) throw new Error("Hlavní stav není dostupný");
        latestMainStatusData = data;
        statusLine.textContent = `Aktualizováno: ${data.generated_at || ""}`;
        scanDocuState.innerHTML = data.scandocu && data.scandocu.running
          ? `<span class="ok">ScanDocu běží</span> | ${data.scandocu.url}`
          : `<span class="warn">ScanDocu neběží</span> | ${data.scandocu ? data.scandocu.url : ""}`;
	        backupText.textContent = data.backup || "";
	        renderVaultSummary(data.vault || "", data.document_work || {});
	        renderDashboard(data);
        renderUrgentReminderAlert(data.urgent_reminders || {});
	        renderActionQueue(data.action_queue || {});
        renderScheduledTasks((data.action_queue || {}).scheduled_tasks);
        if (!includeSecondary) refreshDecisionCockpit();
        renderDocumentWork(data.document_work || {});
        latestDocumentIntakeData = data.document_intake || {};
        renderDocumentIntake(latestDocumentIntakeData);
        renderDocumentCases(data.document_cases || {});
        renderDocumentDueCandidates(data.document_due_candidates || {});
        renderDownloads(data.downloads || {});
        if (includeSecondary) {
          refreshSecondaryStatus();
        }
        if (!silent) {
          runEmailIntakeMonitor();
        }
      } catch (err) {
        recordFrontendError(err);
        statusLine.textContent = `Chyba načtení: ${err}`;
        renderScheduledTasks(null);
        setDashboardStatusSignal("main", "bad", `Hlavní status: ${err}`);
      } finally {
        refreshBtn.disabled = false;
        refreshInFlight = false;
      }
    }

    async function refreshLiveStatus() {
      if (liveStatusRefreshInFlight) return;
      liveStatusRefreshInFlight = true;
      try {
        const res = await fetch("/api/live-status", {cache: "no-store"});
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        if (!latestMainStatusData) return;
        latestMainStatusData = {
          ...latestMainStatusData,
          codex_approval: data.codex_approval || {}
        };
        renderCodexApproval(latestMainStatusData.codex_approval);
      } catch (err) {
        recordFrontendError(err);
      } finally {
        liveStatusRefreshInFlight = false;
      }
    }

    function refreshMainStatusOnReturn(minAgeMs = FULL_STATUS_MONITOR_MS) {
      if (document.hidden) return;
      const now = Date.now();
      if (now - lastMainRefreshStartedAt < minAgeMs) return;
      refresh({silent: true, includeSecondary: false});
    }

    function refreshSecondaryStatus() {
      window.SamanthaAgentSupervisor.refresh();
      refreshAutosaveStatus();
      refreshDecisionCockpit();
      refreshProjectsSummary();
      refreshQuantitativeSummary();
      refreshConsistencySummary();
      refreshQuickNotesSummary();
      refreshUrgentRemindersSummary();
    }

    async function refreshDecisionCockpit() {
      if (decisionCockpitRefreshInFlight) {
        decisionCockpitRefreshQueued = true;
        return;
      }
      decisionCockpitRefreshInFlight = true;
      if (!dashboardStatusSignals.decision) setDashboardStatusSignal("decision", "loading", "Co teď: načítám priority");
      try {
        const data = await fetchJsonWithTimeout("/api/decision-status", 15000);
        if (!data || data.ok !== true || !Array.isArray(data.items)) throw new Error("Neplatná odpověď přehledu");
        renderDecisionCockpit(data);
        setDashboardStatusSignal("decision", data.source_status === "partial" ? "unknown" : "ok",
          data.source_status === "partial" ? "Co teď: část podkladů není dostupná" : "Co teď: prioritní fronta načtená");
      } catch (err) {
        recordFrontendError(err);
        decisionCockpitList.innerHTML = "";
        decisionCockpitSuggestionList.innerHTML = "";
        decisionCockpitSuggestionCount.textContent = "";
        setDashboardStatusSignal("decision", "unknown", "Co teď: prioritní frontu nelze ověřit");
        decisionCockpitStatus.textContent = `Přehled „Co teď?“ se nepodařilo načíst: ${err}`;
        decisionCockpitSuggestionStatus.textContent = "Návrhy z paměti nyní nejsou ověřené.";
      } finally {
        decisionCockpitRefreshInFlight = false;
        if (decisionCockpitRefreshQueued) {
          decisionCockpitRefreshQueued = false;
          refreshDecisionCockpit();
        }
      }
    }

    async function refreshUrgentRemindersSummary() {
      if (urgentRemindersRefreshInFlight) return;
      urgentRemindersRefreshInFlight = true;
      try {
        const data = await fetchJson("/api/urgent-reminders/status");
        renderUrgentReminderAlert(data || {});
        if (!urgentRemindersModal.classList.contains("hidden")) {
          renderUrgentReminders(data || {});
        }
      } catch (err) {
        recordFrontendError(err);
      } finally {
        urgentRemindersRefreshInFlight = false;
      }
    }

    async function runEmailIntakeMonitor() {
      if (emailIntakeMonitorInFlight) return;
      emailIntakeMonitorInFlight = true;
      try {
        const payload = lastEmailIntakeMonitor.generated_at
          ? {limit_per_source: 10, since: lastEmailIntakeMonitor.generated_at, known_ids: emailIntakeKnownIds()}
          : {limit_per_source: 10, days: 1, known_ids: emailIntakeKnownIds()};
        const data = await fetchJsonWithTimeout("/api/documents/intake-email-scan", 30000, {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify(payload)
        });
        const suppressed = new Set(data.suppressed_known_ids || []);
        const keptItems = (lastEmailIntakeMonitor.items || []).filter((item) => {
          const id = item.id || "";
          const legacyId = item.legacy_id || "";
          const sourceKey = emailIntakeSourceKey(item);
          return !suppressed.has(id) && !suppressed.has(legacyId) && !suppressed.has(sourceKey);
        });
        const mergedItems = mergeEmailIntakeItems(keptItems, data.items || []);
        lastEmailIntakeMonitor = {
          generated_at: data.generated_at || new Date().toISOString(),
          count: mergedItems.length,
          raw_count: Number(data.raw_count || 0),
          filtered_out_count: Number(data.filtered_out_count || 0),
          items: mergedItems,
          message: data.message || "E-mailové hlavičky zkontrolované read-only.",
          unavailable: data.unavailable || [],
          failed: data.ok === false
        };
        renderDocumentIntake(latestDocumentIntakeData || {});
      } catch (err) {
        recordFrontendError(err);
        lastEmailIntakeMonitor = {
          ...lastEmailIntakeMonitor,
          message: `Chyba e-mail intake monitoru: ${err}`,
          failed: true,
          unavailable: []
        };
        renderDocumentIntake(latestDocumentIntakeData || {});
      } finally {
        emailIntakeMonitorInFlight = false;
      }
    }

    function emailIntakeKnownIds() {
      const ids = [];
      (lastEmailIntakeMonitor.items || []).forEach((item) => {
        if (item && item.id) ids.push(item.id);
        if (item && item.legacy_id) ids.push(item.legacy_id);
        const sourceKey = emailIntakeSourceKey(item);
        if (sourceKey) ids.push(sourceKey);
      });
      return ids;
    }

    function emailIntakeSourceKey(item) {
      if (!item) return "";
      if (item.source_key) return String(item.source_key);
      const provider = String(item.provider || "").trim().toLowerCase().replace(/\s+/g, " ");
      const folder = String(item.folder || "INBOX").trim().toLowerCase().replace(/\s+/g, " ");
      const uid = String(item.uid || "").trim();
      if (!provider || !uid) return "";
      return `${provider}|${folder || "inbox"}|${uid}`;
    }

    function emailIntakeDateValue(item) {
      const parsed = Date.parse(item.date || "");
      return Number.isFinite(parsed) ? parsed : 0;
    }

    function mergeEmailIntakeItems(existing, incoming) {
      const byId = new Map();
      (existing || []).forEach((item) => {
        if (!item || !item.id) return;
        byId.set(item.id, item);
        if (item.legacy_id) byId.set(item.legacy_id, item);
        const sourceKey = emailIntakeSourceKey(item);
        if (sourceKey) byId.set(sourceKey, item);
      });
      (incoming || []).forEach((item) => {
        if (!item || !item.id || byId.has(item.id)) return;
        if (item.legacy_id && byId.has(item.legacy_id)) return;
        const sourceKey = emailIntakeSourceKey(item);
        if (sourceKey && byId.has(sourceKey)) return;
        byId.set(item.id, item);
        if (item.legacy_id) byId.set(item.legacy_id, item);
        if (sourceKey) byId.set(sourceKey, item);
      });
      return Array.from(new Set(byId.values())).sort((a, b) => emailIntakeDateValue(b) - emailIntakeDateValue(a));
    }

    async function hideEmailIntakeCandidate(item, button) {
      const itemId = item.id || "";
      if (!itemId) return;
      if (button) button.disabled = true;
      try {
        const res = await fetch("/api/email-processing/decision", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({item_id: itemId, action: "ignore", item})
        });
        const data = await res.json();
        if (!data.ok) throw new Error(data.message || "Nepodařilo se uložit ignorování.");
        const itemSourceKey = emailIntakeSourceKey(item);
        lastEmailIntakeMonitor.items = (lastEmailIntakeMonitor.items || []).filter((candidate) => {
          if (candidate.id === itemId || candidate.legacy_id === itemId) return false;
          if (itemSourceKey && emailIntakeSourceKey(candidate) === itemSourceKey) return false;
          return true;
        });
        lastEmailIntakeMonitor.count = lastEmailIntakeMonitor.items.length;
        lastEmailIntakeMonitor.message = "E-mail skrytý z Cockpitu. V dalších scanech se nebude zobrazovat.";
        renderDocumentIntake(latestDocumentIntakeData || {});
      } catch (err) {
        recordFrontendError(err);
        if (button) button.disabled = false;
        showMessage(`Chyba při skrývání e-mailu: ${err}`);
      }
    }

    function setDocumentCardState(countNode, hasItems, unavailable = false) {
      const card = countNode.closest(".work-card");
      const state = unavailable ? "error" : hasItems ? "active" : "empty";
      if (card.dataset.state !== state) card.open = state !== "empty";
      card.dataset.state = state;
      if (unavailable) countNode.textContent = "?";
    }

    function renderDocumentWork(work) {
      const summary = work.summary || {};
      const unavailable = !work.summary || work.ok === false;
      const newItems = work.new_pdfs || [];
      const problemItems = work.problems || [];
      newPdfCount.textContent = String(summary.new_pdf_count || 0);
      problemCount.textContent = String(summary.problem_count || 0);
      setDocumentCardState(newPdfCount, newItems.length > 0 || Number(summary.new_pdf_count) > 0, unavailable);
      setDocumentCardState(problemCount, problemItems.length > 0 || Number(summary.problem_count) > 0, unavailable);
      processNextBtn.disabled = newItems.length === 0;
      renderWorkList(newPdfList, newItems, (item) => ({
        title: item.name || "",
        meta: `${item.status || ""} | ${item.modified_at || ""}`
      }), unavailable ? "Seznam PDF nelze ověřit." : "Žádné nové PDF.");
      renderWorkList(problemList, problemItems, (item) => ({
        title: item.name || "",
        meta: `${item.problem_label || item.status || ""} | ${item.modified_at || ""}`
      }), unavailable ? "Stav fronty nelze ověřit." : "Žádné zjevné problémy ve frontě.");
    }

    function renderDocumentIntake(data) {
      const sources = data.sources || [];
      const unifiedItems = data.unified_items || [];
      const sourceCount = (sourceId) => {
        const source = sources.find((item) => item.id === sourceId) || {};
        return Number(source.count || 0);
      };
      const downloadsCount = sourceCount("downloads");
      const queuedEmailCount = sourceCount("email");
      const mobileCount = sourceCount("mobile");
      const localInboxCount = sourceCount("local_inbox");
      const emailCandidateCount = Number(lastEmailIntakeMonitor.count || 0);
      const filteredEmailCount = Number(lastEmailIntakeMonitor.filtered_out_count || 0);
      documentIntakeCount.textContent = String(Number(data.count || 0) + emailCandidateCount);
      const unavailableSource = sources.some(source => ["unavailable", "missing", "problem"].includes(source.status) || source.ok === false);
      const unavailableIntake = data.ok === false || !sources.length || unavailableSource
        || lastEmailIntakeMonitor.failed || lastEmailIntakeMonitor.unavailable.length > 0;
      setDocumentCardState(documentIntakeCount, unifiedItems.length > 0 || Number(data.count) > 0 || emailCandidateCount > 0, unavailableIntake);
      if (unavailableIntake) documentIntakeSources.open = true;
      if (documentIntakeSummary) {
        documentIntakeSummary.textContent = `Downloads: ${downloadsCount} | E-mail kandidáti: ${emailCandidateCount} | E-mail work queue: ${queuedEmailCount} | Mobilní: ${mobileCount} | Lokální: ${localInboxCount} | Potlačeno e-mail filtrem: ${filteredEmailCount}`;
      }
      documentIntakeList.innerHTML = "";
      documentIntakeSourceList.innerHTML = "";
      if (!sources.length && !unifiedItems.length) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = data.message || "Vstupy dokumentů nejdou načíst.";
        documentIntakeList.appendChild(empty);
        return;
      }
      const monitor = document.createElement("div");
      monitor.className = "work-meta";
      monitor.textContent = `Monitor: lokální zdroje každých ${FULL_STATUS_MONITOR_MS / 60000} min; e-mailové hlavičky read-only každých ${INTAKE_EMAIL_MONITOR_MS / 60000} min.`;
      documentIntakeSourceList.appendChild(monitor);
      if (unifiedItems.length) {
        unifiedItems.forEach((item) => {
          const row = document.createElement("div");
          row.className = "work-item";
          const title = document.createElement("div");
          title.textContent = `${item.source_label || "Zdroj"}: ${item.title || "Dokumentový vstup"}`;
          const meta = document.createElement("div");
          meta.className = "work-meta";
          meta.textContent = `${item.source_status_label || item.source_status || ""}${item.meta ? " | " + item.meta : ""}`;
          const action = document.createElement("div");
          action.className = "work-meta";
          action.textContent = item.next_action || "";
          row.appendChild(title);
          row.appendChild(meta);
          row.appendChild(action);
          if (item.action_kind === "open_scandocu") {
            const button = document.createElement("button");
            button.className = "secondary";
            button.type = "button";
            button.textContent = item.action_label || "ScanDocu";
            button.addEventListener("click", openScanDocu);
            row.appendChild(button);
          } else if (item.action_kind === "open_email_processing") {
            const button = document.createElement("button");
            button.className = "secondary";
            button.type = "button";
            button.textContent = item.action_label || "E-maily";
            button.addEventListener("click", openEmailProcessing);
            row.appendChild(button);
          }
          documentIntakeList.appendChild(row);
        });
      } else {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = data.message || "Žádný nový dokumentový vstup nečeká.";
        documentIntakeList.appendChild(empty);
      }
      if (lastEmailIntakeMonitor.count > 0) {
        lastEmailIntakeMonitor.items.slice(0, 5).forEach((item) => {
          const row = document.createElement("div");
          row.className = "work-item";
          const title = document.createElement("div");
          title.textContent = `E-mail kandidát: ${item.subject || "E-mail bez předmětu"}`;
          const meta = document.createElement("div");
          meta.className = "work-meta";
          meta.textContent = `${item.provider || "e-mail"} / ${item.folder || "INBOX"} | ${item.date || ""} | ${item.sender || ""}`;
          const action = document.createElement("div");
          action.className = "work-meta";
          const filterReasons = (item.filter_reasons || []).join("; ");
          const attachmentMeta = item.pdf_attachment_count
            ? ` PDF: ${item.pdf_attachment_count}${item.large_pdf_attachment_count ? ", velké PDF: " + item.large_pdf_attachment_count : ""}.`
            : (item.attachment_count ? ` Přílohy: ${item.attachment_count}.` : "");
          action.textContent = `${item.filter_label || "Dokumentový kandidát"}${filterReasons ? " | " + filterReasons : ""}.${attachmentMeta} Read-only: tělo e-mailu není načtené, přílohy nejsou stažené.`;
          const button = document.createElement("button");
          button.className = "secondary";
          button.type = "button";
          button.textContent = "E-maily";
          button.addEventListener("click", openEmailProcessing);
          const hideButton = document.createElement("button");
          hideButton.className = "secondary";
          hideButton.type = "button";
          hideButton.textContent = "Neukazovat";
          hideButton.addEventListener("click", () => hideEmailIntakeCandidate(item, hideButton));
          row.appendChild(title);
          row.appendChild(meta);
          row.appendChild(action);
          row.appendChild(button);
          row.appendChild(hideButton);
          documentIntakeList.appendChild(row);
        });
      }
      const emailMonitor = document.createElement("div");
      emailMonitor.className = "work-meta";
      const unavailable = lastEmailIntakeMonitor.unavailable.length
        ? ` Nedostupné: ${lastEmailIntakeMonitor.unavailable.join("; ")}`
        : "";
      const filteredOut = lastEmailIntakeMonitor.filtered_out_count
        ? ` Potlačeno filtrem: ${lastEmailIntakeMonitor.filtered_out_count}.`
        : "";
      emailMonitor.textContent = `E-mail monitor: ${lastEmailIntakeMonitor.message}${filteredOut}${unavailable}`;
      documentIntakeSourceList.appendChild(emailMonitor);
      if (sources.length) {
        const summaryTitle = document.createElement("div");
        summaryTitle.className = "case-section-title";
        summaryTitle.textContent = "Souhrn zdrojů";
        documentIntakeSourceList.appendChild(summaryTitle);
      }
      sources.forEach((source) => {
        const row = document.createElement("div");
        row.className = "work-item";
        const title = document.createElement("div");
        title.textContent = `${source.label || source.id || "Zdroj"}: ${source.count || 0}`;
        const meta = document.createElement("div");
        meta.className = "work-meta";
        meta.textContent = source.next_action || source.status || "";
        row.appendChild(title);
        row.appendChild(meta);
        (source.items || []).slice(0, 2).forEach((item) => {
          const detail = document.createElement("div");
          detail.className = "work-meta";
          detail.textContent = `${item.title || ""}${item.meta ? " | " + item.meta : ""}`;
          row.appendChild(detail);
        });
        documentIntakeSourceList.appendChild(row);
      });
    }

    function renderDocumentCases(data) {
      const cases = data.cases || [];
      documentCasesCount.textContent = String(data.case_count || 0);
      setDocumentCardState(documentCasesCount, cases.length > 0 || Number(data.case_count) > 0, data.ok === false || !Array.isArray(data.cases));
      documentCasesStatus.textContent = data.message || "Vazby dokumentů nejsou načtené.";
      documentCasesList.innerHTML = "";
      if (!cases.length) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = data.ok === false || !Array.isArray(data.cases)
          ? "Vazby dokumentů nelze ověřit."
          : "Žádné skutečné vazby se dvěma a více dokumenty nejsou zjištěné.";
        documentCasesList.appendChild(empty);
        return;
      }
      cases.slice(0, 6).forEach((item) => {
        const row = document.createElement("div");
        row.className = "work-item";
        const title = document.createElement("div");
        title.textContent = `${item.label || "Case"}: ${item.document_count || 0}`;
        const meta = document.createElement("div");
        meta.className = "work-meta";
        meta.textContent = item.summary || item.group_type_label || "";
        row.appendChild(title);
        row.appendChild(meta);
        (item.documents || []).slice(0, 2).forEach((doc) => {
          const detail = document.createElement("div");
          detail.className = "work-meta";
          detail.textContent = `${doc.title || ""} | ${doc.domain_label || doc.domain || "oblast nezjištěna"} / ${doc.document_type_label || doc.document_type || "typ nezjištěn"}`;
          row.appendChild(detail);
        });
        const detailNode = document.createElement("div");
        detailNode.className = "case-detail hidden";
        const actions = document.createElement("div");
        actions.className = "actions";
        const detailBtn = document.createElement("button");
        detailBtn.className = "secondary";
        detailBtn.type = "button";
        detailBtn.textContent = "Detail case";
        detailBtn.addEventListener("click", () => loadDocumentCaseDetail(item.case_ref, detailNode, detailBtn));
        actions.appendChild(detailBtn);
        row.appendChild(actions);
        row.appendChild(detailNode);
        documentCasesList.appendChild(row);
      });
      if (data.truncated) {
        const note = document.createElement("div");
        note.className = "status-line";
        note.textContent = "Seznam vazeb je zkrácený.";
        documentCasesList.appendChild(note);
      }
    }

    async function loadDocumentCaseDetail(caseRef, detailNode, button) {
      if (!caseRef) return;
      if (!detailNode.classList.contains("hidden") && detailNode.dataset.loaded === "true") {
        detailNode.classList.add("hidden");
        button.textContent = "Detail case";
        return;
      }
      button.disabled = true;
      button.textContent = "Načítám...";
      documentCasesStatus.textContent = "Načítám detail case...";
      try {
        const res = await fetch(`/api/documents/case-detail?case_ref=${encodeURIComponent(caseRef)}`);
        const data = await res.json();
        renderDocumentCaseDetail(data, detailNode);
        detailNode.classList.remove("hidden");
        detailNode.dataset.loaded = "true";
        button.textContent = "Skrýt detail";
        documentCasesStatus.textContent = data.message || "Detail case načten.";
      } catch (err) {
        recordFrontendError(err);
        documentCasesStatus.textContent = `Chyba detailu case: ${err}`;
      } finally {
        button.disabled = false;
      }
    }

    function appendDocumentCaseSection(target, titleText, items, emptyText, renderItem) {
      const title = document.createElement("div");
      title.className = "case-section-title";
      title.textContent = titleText;
      target.appendChild(title);
      if (!items || !items.length) {
        const empty = document.createElement("div");
        empty.className = "work-meta";
        empty.textContent = emptyText;
        target.appendChild(empty);
        return;
      }
      items.forEach((item) => target.appendChild(renderItem(item)));
    }

    function renderDocumentCaseStatusRow(titleText, metaText, detailText) {
      const row = document.createElement("div");
      row.className = "case-status-row";
      const title = document.createElement("div");
      title.className = "search-title";
      title.textContent = titleText;
      row.appendChild(title);
      if (metaText) {
        const meta = document.createElement("div");
        meta.className = "work-meta";
        meta.textContent = metaText;
        row.appendChild(meta);
      }
      if (detailText) {
        const detail = document.createElement("div");
        detail.className = "work-meta";
        detail.textContent = detailText;
        row.appendChild(detail);
      }
      return row;
    }

    function renderDocumentCaseDetail(data, target) {
      target.innerHTML = "";
      if (!data.ok) {
        const error = document.createElement("div");
        error.className = "work-meta";
        error.textContent = data.message || "Case detail se nepodařilo načíst.";
        target.appendChild(error);
        return;
      }
      const summary = document.createElement("div");
      summary.className = "work-meta";
      summary.textContent = data.summary || "";
      target.appendChild(summary);
      if (data.case_health && data.case_health.summary) {
        const health = document.createElement("div");
        health.className = "case-status-row";
        health.textContent = data.case_health.summary;
        target.appendChild(health);
        appendDocumentCaseHealthSignals(target, data.case_health.signals || []);
      }
      appendDocumentCaseSection(
        target,
        "Připomínky",
        data.reminders || [],
        "Žádná otevřená připomínka k této case.",
        (item) => renderDocumentCaseStatusRow(
          item.title || "Připomínka",
          `${item.due_date || "bez data"} | ${item.priority || "priorita neurčena"} | ${item.related_asset || "bez vazby"}`,
          item.amount_due || item.amount_note || ""
        )
      );
      appendDocumentCaseSection(
        target,
        "Termíny case",
        data.due_candidates || [],
        "Žádný termín z dokumentů k této case.",
        (item) => renderDocumentCaseStatusRow(
          item.suggested_title || item.title || "Termín",
          `${item.date || "bez data"} | ${item.status_label || item.status || "stav neurčen"} | ${item.type_label || item.type || "typ neurčen"}`,
          item.context || ""
        )
      );
      appendDocumentCaseSection(
        target,
        "Konflikty",
        data.conflicts || [],
        "Žádný konflikt k této case.",
        (item) => renderDocumentCaseStatusRow(
          item.message || "Konflikt",
          `${item.asset || "věc neurčena"} | začátek krytí ${item.coverage_start || "neurčen"}`,
          `${(item.items || []).length} konfliktních připomínek`
        )
      );
      const documentsTitle = document.createElement("div");
      documentsTitle.className = "case-section-title";
      documentsTitle.textContent = "Dokumenty v case";
      target.appendChild(documentsTitle);
      (data.documents || []).forEach((doc) => {
        const row = document.createElement("div");
        row.className = "case-document-row";
        const text = document.createElement("div");
        const title = document.createElement("div");
        title.className = "search-title";
        title.textContent = doc.title || "Dokument";
        const meta = document.createElement("div");
        meta.className = "work-meta";
        meta.textContent = `${doc.domain_label || doc.domain || "oblast nezjištěna"} / ${doc.document_type_label || doc.document_type || "typ nezjištěn"} | ${doc.counterparty || "protistrana nezjištěna"} | ${doc.reading_status_label || ""}`;
        text.appendChild(title);
        text.appendChild(meta);
        row.appendChild(text);
        if (doc.can_open_pdf && doc.document_ref) {
          const openBtn = document.createElement("button");
          openBtn.className = "secondary";
          openBtn.type = "button";
          openBtn.textContent = "Otevřít PDF";
          openBtn.addEventListener("click", () => openCaseDocument(doc.document_ref, openBtn));
          row.appendChild(openBtn);
        }
        target.appendChild(row);
      });
      if (data.truncated) {
        const note = document.createElement("div");
        note.className = "status-line";
        note.textContent = "Detail case je zkrácený.";
        target.appendChild(note);
      }
    }

    function appendDocumentCaseHealthSignals(target, signals) {
      if (!signals.length) return;
      const title = document.createElement("div");
      title.className = "case-section-title";
      title.textContent = "Proč tento stav";
      target.appendChild(title);
      signals.forEach((signal) => {
        const row = document.createElement("div");
        row.className = "case-status-row";
        const heading = document.createElement("div");
        heading.className = `search-title ${signal.level === "bad" ? "bad" : signal.level === "warn" ? "warn" : "ok"}`;
        heading.textContent = signal.label || "Signál";
        const detail = document.createElement("div");
        detail.className = "work-meta";
        detail.textContent = signal.detail || "";
        const action = document.createElement("div");
        action.className = "work-meta";
        action.textContent = signal.next_action ? `Co teď: ${signal.next_action}` : "";
        row.appendChild(heading);
        if (detail.textContent) row.appendChild(detail);
        if (action.textContent) row.appendChild(action);
        target.appendChild(row);
      });
    }

    function openCaseDocument(documentRef, button) {
      openDocumentReaderWindow(documentRef, documentCasesStatus, button);
    }

    function renderDocumentDueCandidates(data) {
      const items = data.items || [];
      documentDueCount.textContent = String(data.actionable_count || 0);
      setDocumentCardState(documentDueCount, items.length > 0 || Number(data.actionable_count) > 0, data.ok === false || !Array.isArray(data.items));
      documentDueStatus.textContent = data.message || "Termíny nejsou načtené.";
      documentDueList.innerHTML = "";
      if (!items.length) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = data.ok === false || !Array.isArray(data.items)
          ? "Termíny v dokumentech nelze ověřit."
          : "Žádné termínové kandidáty vhodné k připomínce nejsou v indexu.";
        documentDueList.appendChild(empty);
        return;
      }
      items.slice(0, 8).forEach((item) => {
        const row = document.createElement("div");
        row.className = "work-item";
        const title = document.createElement("div");
        title.textContent = `${item.date || "bez data"} | ${item.type_label || item.type || "termín"} | ${item.status_label || ""}`;
        const meta = document.createElement("div");
        meta.className = "work-meta";
        const amount = item.amount_due ? ` | částka ${item.amount_due}` : "";
        const sourceLabel = item.source_kind === "email_archive" ? "E-mail" : "Dokument";
        const sourceSummary = item.source_summary ? ` | ${item.source_summary}` : "";
        meta.textContent = `${sourceLabel}: ${item.title || "bez názvu"}${amount}${sourceSummary}`;
        const context = document.createElement("div");
        context.className = "work-meta";
        context.textContent = item.context || "";
        row.appendChild(title);
        row.appendChild(meta);
        if (item.duplicate_note) {
          const duplicate = document.createElement("div");
          duplicate.className = "work-meta warning";
          duplicate.textContent = item.duplicate_note;
          row.appendChild(duplicate);
        }
        if (item.related_source_note) {
          const relatedSource = document.createElement("div");
          relatedSource.className = "work-meta";
          relatedSource.textContent = item.related_source_note;
          row.appendChild(relatedSource);
        }
        row.appendChild(context);
        if (item.status === "ready") {
          const actions = document.createElement("div");
          actions.className = "actions";
          const btn = document.createElement("button");
          btn.className = "secondary";
          btn.type = "button";
          btn.textContent = "Vytvořit připomínku";
          btn.addEventListener("click", () => createDocumentDueReminder(item, btn));
          actions.appendChild(btn);
          row.appendChild(actions);
        }
        documentDueList.appendChild(row);
      });
      if (data.truncated) {
        const note = document.createElement("div");
        note.className = "status-line";
        note.textContent = "Seznam termínů je zkrácený.";
        documentDueList.appendChild(note);
      }
    }

    async function createDocumentDueReminder(item, button) {
      const candidateRef = item.candidate_ref || "";
      if (!candidateRef) return;
      const defaultTitle = item.suggested_title || `Zkontrolovat termín ${item.date || ""}`;
      const title = window.prompt("Název připomínky", defaultTitle);
      if (title === null) return;
      const defaultNotes = item.suggested_notes || item.context || "";
      const notes = window.prompt("Poznámka k připomínce", defaultNotes);
      if (notes === null) return;
      const summary = [
        `Datum: ${item.date || ""}`,
        `Typ: ${item.type_label || item.type || ""}`,
        `${item.source_kind === "email_archive" ? "E-mail" : "Dokument"}: ${item.title || ""}`,
        `Název: ${title.trim() || defaultTitle}`
      ].join("\n");
      const ok = window.confirm(`Vytvořit připomínku z ${item.source_kind === "email_archive" ? "uloženého e-mailu" : "dokumentu"}?\n\n${summary}`);
      if (!ok) return;
      const originalText = button.textContent;
      button.disabled = true;
      button.textContent = "Ukládám...";
      documentDueStatus.textContent = "Ukládám připomínku...";
      try {
        const result = await postJson("/api/documents/due-reminder", {
          candidate_ref: candidateRef,
          title: title.trim(),
          notes: notes.trim(),
          priority: item.priority || "high",
          confirmed: true
        });
        documentDueStatus.textContent = result.message || "Hotovo.";
        if (result.document_due_candidates) {
          renderDocumentDueCandidates(result.document_due_candidates);
        }
        if (result.ok) {
          await refresh({silent: true});
        }
      } catch (err) {
        recordFrontendError(err);
        documentDueStatus.textContent = `Chyba vytvoření připomínky: ${err}`;
      } finally {
        button.disabled = false;
        button.textContent = originalText || "Vytvořit připomínku";
      }
    }

    const {loadDocumentReviewReport, openDocumentReviewPanel} = window.SamanthaDocumentReview.create({
      elements: {documentsPanel, reviewReportBtn, reviewReportStatus, reviewReportList, reviewReportCount},
      fetch: (...args) => fetch(...args),
      recordFrontendError,
      showMessage,
      openScanDocuReview,
      setDocumentCardState,
      revealReviewCard: () => { reviewReportCount.closest(".work-card").open = true; },
    });

    function renderCaminoViewerLink(data) {
      const link = document.getElementById("caminoViewerLink");
      const status = document.getElementById("dashboardCamino");
      if (!link || !status) return;
      const value = data || {};
      const url = typeof value.url === "string" ? value.url : "";
      const valid = value.configured === true && url === url.trim() && /^https:\/\/[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.ts\.net\/(?:camino-api\/)?viewer\/$/.test(url);
      link.classList.toggle("hidden", !valid);
      if (valid) link.setAttribute("href", url);
      else link.removeAttribute("href");
      status.textContent = valid
        ? "Soukromý odkaz nastavený; dostupnost ověří otevření a přihlášení Jany."
        : "Soukromý odkaz není nastavený nebo má neplatné nastavení.";
    }

	    function renderDashboard(data) {
      renderCaminoViewerLink(data.camino_viewer);
      setDashboardStatusSignal("main", "ok", "Hlavní status načten");
      const work = data.document_work || {};
      const summary = work.summary || {};
      const review = work.review || {};
      const classification = data.document_classification || {};
      const newCount = summary.new_pdf_count || 0;
      const reviewPending = summary.review_pending_count || review.pending_count || 0;
      const unresolvedCount = Math.max(reviewPending, Number(classification.issue_count || 0));
      const problemTotal = summary.problem_count || 0;
      const documentSignal = work.ok === false || !work.summary
        ? {level: "unknown", reason: "Dokumenty: frontu nelze ověřit"}
        : problemTotal > 0
        ? {level: "warn", reason: `Dokumenty: ${problemTotal} problémů k ruční kontrole`}
        : newCount > 0
          ? {level: "work", reason: `Dokumenty: ${newCount} nových PDF čeká na zpracování`}
          : unresolvedCount > 0
            ? {level: "work", reason: `Dokumenty: ${unresolvedCount} uložených dokumentů čeká na vyřešení`}
            : {level: "ok", reason: "Dokumentová fronta je klidná"};
      if (dashboardDocuments) {
        const documentClass = documentSignal.level;
        setDashboardValue(dashboardDocuments, `<span class="${documentClass}">${documentSignal.reason}</span>`);
      }
      setDashboardStatusSignal("documents", documentSignal.level, documentSignal.reason);
      const scandocu = data.scandocu || {};
      setDashboardValue(dashboardScanDocu, scandocu.running
        ? `<span class="ok">běží</span>`
        : `<span class="work">spustí se při práci s PDF</span>`);
      setDashboardStatusSignal(
        "scandocu",
        "ok",
        scandocu.running ? "ScanDocu běží" : "ScanDocu neběží; spustí se až při práci s PDF"
      );

      const reminders = data.reminders || {};
      const reminderCounts = reminders.counts || {};
      const activeReminders = reminderCounts.active || 0;
      const openReminders = reminderCounts.open || 0;
      const conflictReminders = reminderCounts.conflicts || 0;
      const reminderClass = conflictReminders > 0 ? "bad" : activeReminders > 0 ? "work" : "ok";
      const conflictText = conflictReminders > 0 ? ` | <span class="bad">${conflictReminders} konflikt</span>` : "";
      setDashboardValue(dashboardReminders, reminders.ok === false || !reminders.counts
        ? `<span class="unknown">nelze ověřit</span>`
        : `<span class="${reminderClass}">${activeReminders} aktivní</span> | ${openReminders} otevřené${conflictText}`);
      setDashboardStatusSignal(
        "reminders",
        reminders.ok === false || !reminders.counts ? "unknown" : conflictReminders > 0 ? "bad" : activeReminders > 0 ? "work" : "ok",
        reminders.ok === false || !reminders.counts ? "Připomenutí: stav nelze ověřit" : conflictReminders > 0
          ? `Připomenutí: ${conflictReminders} konflikt`
          : activeReminders > 0
            ? `Připomenutí: ${activeReminders} aktivní`
            : "Připomenutí bez akutní akce"
      );

      renderCodexApproval(data.codex_approval || {});

      setDashboardPendingIfEmpty(dashboardProjects, "načítám samostatně");
      setDashboardPendingIfEmpty(dashboardQuantitative, "načítám samostatně");
      setDashboardPendingIfEmpty(dashboardConsistency, "načítám samostatně");
      setDashboardPendingIfEmpty(dashboardQuickNotes, "načítám samostatně");
      if (dashboardValueIsPending(dashboardProjects)) {
        setDashboardStatusSignal("projects", "loading", "Projekty se načítají samostatně");
      }
      if (dashboardValueIsPending(dashboardConsistency)) {
        setDashboardStatusSignal("consistency", "loading", "Audit se načítá samostatně");
      }
      if (dashboardValueIsPending(dashboardQuickNotes)) {
        setDashboardStatusSignal("quickNotes", "loading", "QN se načítají samostatně");
      }

      const backupState = classifyBackup(data.backup || "", data.backup_status || null);
      setDashboardValue(dashboardBackup, `<span class="${backupState.className}">${backupState.label}</span>`);
      setDashboardStatusSignal(
        "backup",
        backupState.className === "ok" ? "ok" : "warn",
        `Záloha: ${backupState.label}`
      );

      const git = data.git || {};
      if (!git.ok) {
        setDashboardValue(dashboardGit, `<span class="unknown">nelze zjistit</span>`);
        setDashboardStatusSignal("git", "unknown", "Git: nelze zjistit stav");
      } else {
        const gitClass = git.ahead && git.behind ? "bad" : git.dirty_count || git.behind ? "warn" : git.ahead ? "work" : "ok";
        const sync = git.ahead && git.behind ? " | rozcházející se historie" : git.ahead ? " | čeká push" : git.behind ? " | čeká pull" : "";
        const reviewCount = Math.max(0, Number(git.dirty_count || 0) - Number(git.safe_commit_count || 0) - Number(git.excluded_private_count || 0));
        const gitBreakdown = git.dirty_count
          ? `<br>git-safe ${git.safe_commit_count || 0} | zkontrolovat ${reviewCount} | private/family mimo ${git.excluded_private_count || 0}`
          : "";
        setDashboardValue(dashboardGit, `<span class="${gitClass}">${escapeDashboardHtml(git.message || "")}${sync}</span><br>${escapeDashboardHtml(git.branch || "")}${gitBreakdown}`);
        setDashboardStatusSignal(
          "git",
          git.ahead && git.behind ? "bad" : git.dirty_count || git.behind ? "warn" : git.ahead ? "work" : "ok",
          git.ahead && git.behind ? "Git: lokální a vzdálená historie se rozcházejí" : git.dirty_count
            ? `Git: ${git.message || `${git.dirty_count} změn v pracovní kopii`} | git-safe ${git.safe_commit_count || 0}, private/family mimo ${git.excluded_private_count || 0}`
            : git.ahead
              ? "Git: lokální změny čekají na push"
              : git.behind
                ? "Git: vzdálené změny čekají na pull"
                : "Git je synchronizovaný"
        );
	      }
	    }

	    function renderDecisionCards(target, items, emptyMessage) {
	      target.innerHTML = "";
	      if (!items.length) {
	        const empty = document.createElement("div");
	        empty.className = "status-line";
	        if (!emptyMessage) return;
	        empty.textContent = emptyMessage;
	        target.appendChild(empty);
	        return;
	      }
	      items.forEach((item) => {
	        const card = document.createElement("article");
	        const categoryClass = item.category === "blocks_now"
	          ? "blocks-now"
	          : item.category === "needs_decision" ? "needs-decision" : "do-soon";
	        card.className = `decision-card ${categoryClass}`;

	        const head = document.createElement("div");
	        head.className = "decision-card-head";
	        const category = document.createElement("span");
	        category.className = "decision-category";
	        category.textContent = item.category_label || "Další krok";
	        const priority = document.createElement("span");
	        priority.className = "project-priority";
	        priority.textContent = `P${item.priority || "?"}`;
	        head.appendChild(category);
	        head.appendChild(priority);

	        const title = document.createElement("div");
	        title.className = "decision-title";
	        title.textContent = item.title || "Doporučená kontrola";
	        const reason = document.createElement("div");
	        reason.className = "decision-reason";
	        reason.textContent = item.reason || "";
	        const evidence = document.createElement("div");
	        evidence.className = `decision-evidence ${item.freshness || "unknown"}`;
	        evidence.textContent = `Zdroj: ${item.source || "nezjištěno"} · ${item.freshness_label || "stáří nezjištěno"} · ${item.evidence_at || "čas důkazu neznámý"}`;

	        card.appendChild(head);
	        card.appendChild(title);
	        card.appendChild(reason);
	        card.appendChild(evidence);
	        const button = actionQueueButton({
	          action: item.navigation || "",
	          action_label: item.navigation_label || "Otevřít přehled"
	        });
	        if (button) card.appendChild(button);
	        target.appendChild(card);
	      });
	    }

	    function renderDecisionCockpit(decision) {
	      const items = Array.isArray(decision.items) ? decision.items.slice(0, 3) : [];
	      const suggestions = Array.isArray(decision.memory_suggestions)
	        ? decision.memory_suggestions.slice(0, 3)
	        : [];
	      const warning = decision.source_warning ? ` ${decision.source_warning}` : "";
	      decisionCockpitStatus.textContent = `${decision.message || "Žádné aktuální ToDo."}${warning} · Podklad: ${decision.generated_at || "čas neznámý"}`;
	      renderDecisionCards(
	        decisionCockpitList,
	        items,
	        ""
	      );
	      decisionCockpitSuggestionCount.textContent = suggestions.length ? `(${suggestions.length})` : "";
	      decisionCockpitSuggestionStatus.textContent = decision.memory_message
	        || "Projektová paměť nyní nenabízí žádný další krok.";
	      renderDecisionCards(
	        decisionCockpitSuggestionList,
	        suggestions,
	        "Žádný návrh z projektové paměti."
	      );
	    }

	    function renderActionQueue(queue) {
	      const items = queue.items || [];
	      const counts = queue.counts || {};
	      actionQueueStatus.textContent = queue.message || (
	        items.length ? `${items.length} doporučených akcí.` : "Žádná urgentní akce."
	      );
	      actionQueueList.innerHTML = "";
	      if (!items.length) {
	        const empty = document.createElement("div");
	        empty.className = "status-line";
	        empty.textContent = "Nic akutního. Vhodný další krok je jen ruční kontrola projektu nebo pokračování podle plánu.";
	        actionQueueList.appendChild(empty);
	        return;
	      }
	      items.forEach((item) => {
	        const card = document.createElement("div");
	        card.className = "action-card";
	        const head = document.createElement("div");
	        head.className = "action-card-head";
	        const title = document.createElement("div");
	        title.className = "action-title";
	        title.textContent = item.title || "Doporučená akce";
	        const badge = document.createElement("span");
	        badge.className = "project-priority";
	        badge.textContent = `P${item.priority || "?"}`;
	        head.appendChild(title);
	        head.appendChild(badge);
	        const detail = document.createElement("div");
	        detail.className = "action-detail";
	        detail.textContent = item.detail || "";
	        card.appendChild(head);
	        card.appendChild(detail);
	        const button = actionQueueButton(item);
	        if (button) card.appendChild(button);
	        actionQueueList.appendChild(card);
	      });
	      if (counts.total > items.length) {
	        const more = document.createElement("div");
	        more.className = "status-line";
	        more.textContent = `Zobrazeno ${items.length} z ${counts.total} položek.`;
	        actionQueueList.appendChild(more);
	      }
	    }

	    function actionQueueButton(item) {
	      const action = item.action || "";
	      if (!action || action === "none") return null;
	      const button = document.createElement("button");
	      button.className = "secondary";
	      button.type = "button";
	      button.textContent = item.action_label || "Otevřít";
	      button.addEventListener("click", () => {
	        if (action === "open_scandocu") {
	          openScanDocu();
	        } else if (action === "open_document_review" || action === "open_scandocu_review") {
	          openDocumentReviewPanel();
	        } else if (action === "open_reminders") {
	          openRemindersModal();
        } else if (action === "open_urgent_reminders") {
          openUrgentRemindersModal();
	        } else if (action === "open_recovery") {
	          openRecoveryModal();
        } else if (action === "open_scheduled_tasks") {
          openScheduledTasks();
	        } else if (action === "open_projects") {
	          openProjectsModal();
	        }
	      });
	      return button;
	    }

    function renderConsistencyAudit(consistency) {
      const node = document.getElementById("consistencyText");
      if (!node) return;
      node.innerHTML = "";
      const summary = document.createElement("pre");
      summary.textContent = consistency.summary_text || "";
      node.appendChild(summary);
      const findings = Array.isArray(consistency.findings) ? consistency.findings : [];
      findings.forEach((finding) => {
        const card = document.createElement("div");
        card.className = "consistency-finding";
        const head = document.createElement("div");
        head.className = "consistency-finding-head";
        const title = document.createElement("div");
        title.className = "consistency-finding-title";
        title.textContent = finding.title || finding.message || finding.finding_id || "Auditní nález";
        const badge = document.createElement("span");
        badge.className = `project-priority ${finding.severity === "critical" ? "bad" : "warn"}`;
        badge.textContent = finding.severity || "warning";
        head.appendChild(title);
        head.appendChild(badge);
        const meta = document.createElement("div");
        meta.className = "consistency-finding-meta";
        meta.textContent = `${finding.code || ""} | ${finding.asset || ""} | ${finding.coverage_start || ""} | ${finding.finding_id || ""}`;
        const message = document.createElement("div");
        message.className = "project-next";
        message.textContent = finding.message || "";
        const actions = document.createElement("div");
        actions.className = "project-flags";
        const okBtn = document.createElement("button");
        okBtn.type = "button";
        okBtn.className = "secondary";
        okBtn.textContent = "Označit jako OK";
        okBtn.disabled = !finding.finding_id;
        okBtn.addEventListener("click", () => resolveConsistencyFinding(finding, okBtn));
        actions.appendChild(okBtn);
        card.appendChild(head);
        card.appendChild(meta);
        if (message.textContent) card.appendChild(message);
        card.appendChild(actions);
        node.appendChild(card);
      });
      const suppressedCount = Number(consistency.suppressed_finding_count || 0);
      if (suppressedCount) {
        const suppressed = document.createElement("div");
        suppressed.className = "consistency-finding-meta";
        suppressed.textContent = `${suppressedCount} nálezů je potlačeno lokálním rozhodnutím.`;
        node.appendChild(suppressed);
      }
    }

    async function resolveConsistencyFinding(finding, button) {
      const findingId = finding && finding.finding_id || "";
      if (!findingId) return;
      const defaultReason = finding.code === "multiple_payment_options_in_document"
        ? "Zkontrolováno ručně: jde o volitelnou variantu nebo vyřešenou platební cestu."
        : "Zkontrolováno ručně a nález je v pořádku.";
      const reason = window.prompt("Proč je tento auditní nález v pořádku? Uloží se jen lokálně do private dat.", defaultReason);
      if (!reason) return;
      const originalText = button.textContent;
      button.disabled = true;
      button.textContent = "Ukládám...";
      try {
        const result = await postJson("/api/consistency/resolve-finding", {
          finding_id: findingId,
          status: "resolved",
          reason
        });
        if (result.consistency) {
          renderConsistencyAudit(result.consistency);
        }
        await refreshConsistencySummary();
        showMessage(result.message || "Auditní rozhodnutí uloženo.");
      } catch (err) {
        recordFrontendError(err);
        showMessage(`Chyba uložení auditního rozhodnutí: ${err}`);
        button.disabled = false;
        button.textContent = originalText;
      }
    }

    function setDashboardPendingIfEmpty(node, text) {
      if (!node || node.textContent.trim()) return;
      node.innerHTML = `<span class="warn">${escapeDashboardHtml(text || "načítám...")}</span>`;
    }

    function dashboardValueIsPending(node) {
      const text = String(node && node.textContent || "").trim().toLocaleLowerCase("cs-CZ");
      return !text || text.includes("načítám");
    }

    function setDashboardValue(node, html, loadedAt = new Date()) {
      if (!node) return;
      node.innerHTML = `${html}<span class="dashboard-updated">načteno ${formatDashboardLoadedAt(loadedAt)}</span>`;
    }

    function formatDashboardLoadedAt(value) {
      const date = value instanceof Date ? value : new Date(value);
      if (!Number.isFinite(date.getTime())) return "čas neznámý";
      return date.toLocaleTimeString("cs-CZ", {hour: "2-digit", minute: "2-digit", second: "2-digit"});
    }

    function dashboardStatusRank(level) {
      if (level === "bad") return 4;
      if (level === "warn") return 3;
      if (level === "unknown") return 2.5;
      if (level === "loading") return 2;
      if (level === "ok") return 1;
      return 0;
    }

    function dashboardStatusPriority(key) {
      const priorities = {
        main: 100,
        autosave: 98,
        decision: 95,
        consistency: 90,
        documents: 80,
        reminders: 70,
        backup: 60,
        git: 50,
        projects: 40,
        quickNotes: 35,
        quantitative: 30,
        scandocu: 10
      };
      return priorities[key] || 0;
    }

    function setDashboardStatusSignal(key, level, reason) {
      if (!key) return;
      dashboardStatusSignals = {
        ...dashboardStatusSignals,
        [key]: {key, level: level || "unknown", reason: reason || "", observedAt: new Date().toISOString()}
      };
      updateDashboardOverallStatus();
    }

    function updateDashboardOverallStatus() {
      if (!dashboardOverall || !dashboardOverallLabel || !dashboardOverallReason) return;
      const signals = Object.values(dashboardStatusSignals).filter(Boolean);
      if (!signals.length) {
        dashboardOverall.className = "dashboard-overall dashboard-overall-loading";
        dashboardOverallLabel.textContent = "Načítám";
        dashboardOverallReason.textContent = "Skládám hlavní a samostatně načítané kontroly.";
        return;
      }
      const sorted = signals.slice().sort((a, b) => {
        const rankDiff = dashboardStatusRank(b.level) - dashboardStatusRank(a.level);
        if (rankDiff) return rankDiff;
        return dashboardStatusPriority(b.key) - dashboardStatusPriority(a.key);
      });
      const worst = sorted[0] || {level: "loading"};
      const actionSignals = sorted.filter((item) => item.level === "bad" || item.level === "warn");
      const loadingSignals = sorted.filter((item) => item.level === "loading");
      let level = "ok";
      let label = "Provoz v pořádku";
      let reasons = [{reason: "Kontroly bez varování; čekající práci najdeš v Co teď."}];
      if (worst.level === "bad") {
        level = "bad";
        label = "Provoz: nutná kontrola";
        reasons = actionSignals;
      } else if (worst.level === "warn") {
        level = "warn";
        label = "Provoz: pozor";
        reasons = actionSignals;
      } else if (worst.level === "unknown") {
        level = "unknown";
        label = "Provoz není plně ověřený";
        reasons = sorted.filter((item) => item.level === "unknown" || item.level === "loading");
      } else if (worst.level === "loading") {
        level = "loading";
        label = "Čekám na kontroly";
        reasons = loadingSignals;
      }
      dashboardOverall.className = `dashboard-overall dashboard-overall-${level}`;
      dashboardOverallLabel.textContent = label;
      dashboardOverallReason.textContent = Array.isArray(reasons)
        ? reasons.map((item) => item.reason ? `${item.reason}${item.observedAt ? ` (načteno ${formatDashboardLoadedAt(item.observedAt)})` : ""}` : "").filter(Boolean).slice(0, 3).join(" | ")
        : String(reasons || "");
    }

    function escapeDashboardHtml(value) {
      return String(value || "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
    }

    function consistencyDashboardSummary(consistency) {
      if (!consistency || consistency.ok === false) return "nelze zjistit";
      const findingCount = Number(consistency.finding_count || 0);
      const suppressedCount = Number(consistency.suppressed_finding_count || 0);
      const suppressedSuffix = suppressedCount ? ` | ${suppressedCount} potlačeno` : "";
      if (!findingCount) return `0 nálezů${suppressedSuffix}`;
      const severityCounts = consistency.severity_counts || {};
      const severity = severityCounts.critical ? "kritické" : severityCounts.warning ? "varování" : "info";
      const findings = Array.isArray(consistency.findings) ? consistency.findings : [];
      const first = findings[0] || {};
      const title = String(first.title || first.message || "detail je v auditním okně");
      const compactTitle = title.length > 90 ? `${title.slice(0, 87)}...` : title;
      return `${findingCount} ${severity}: ${compactTitle}${suppressedSuffix}`;
    }

    async function fetchJson(url) {
      const res = await fetch(url, {cache: "no-store"});
      if (!res.ok) {
        const error = new Error(`${url} returned ${res.status}`);
        recordFrontendError(error);
        throw error;
      }
      return await res.json();
    }

    async function fetchJsonWithTimeout(url, timeoutMs, options = {}) {
      const controller = new AbortController();
      const timer = window.setTimeout(() => controller.abort(), timeoutMs);
      try {
        const res = await fetch(url, {...options, cache: "no-store", signal: controller.signal});
        if (!res.ok) throw new Error(`${url} returned ${res.status}`);
        return await res.json();
      } catch (err) {
        if (err && err.name === "AbortError") {
          throw new Error(`${url} timeout po ${timeoutMs} ms`);
        }
        throw err;
      } finally {
        window.clearTimeout(timer);
      }
    }

    async function refreshProjectsSummary() {
      setDashboardPendingIfEmpty(dashboardProjects, "načítám...");
      try {
        const projects = await fetchJson("/api/projects/status");
        if (!projects || projects.ok !== true || !projects.summary) throw new Error("Chybí projektový souhrn");
        const projectSummary = projects.summary || {};
        const catalogSummary = projects.catalog_summary || {};
        const priorityCounts = projectSummary.priority_counts || {};
        const flagCounts = projectSummary.flag_counts || {};
        const priorityOne = (priorityCounts["1"] || 0) + (priorityCounts["A1+"] || 0);
        const remindCount = flagCounts["připomenout"] || 0;
        const activeProjects = projectSummary.active_total || catalogSummary.projects || projectSummary.total || 0;
        setDashboardValue(
          dashboardProjects,
          projects.ok === false
            ? `<span class="warn">nelze načíst</span>`
            : `<span class="${priorityOne > 0 ? "work" : "ok"}">${priorityOne} priorita 1</span> | ${activeProjects} aktivních projektů | ${catalogSummary.tools || 0} toolů | ${catalogSummary.infrastructure_capabilities || 0} vrstev${remindCount ? ` | ${remindCount} připomenout` : ""}`
        );
        setDashboardStatusSignal(
          "projects",
          projects.ok === false ? "unknown" : remindCount > 0 ? "work" : "ok",
          projects.ok === false
            ? "Projekty: nelze načíst"
            : remindCount > 0
              ? `Projekty: ${remindCount} připomenout`
              : "Projekty bez samostatného varování"
        );
      } catch (err) {
        recordFrontendError(err);
        setDashboardValue(dashboardProjects, `<span class="warn">chyba načtení</span>`);
        setDashboardStatusSignal("projects", "unknown", `Projekty: chyba načtení (${err})`);
      }
    }

    async function refreshQuantitativeSummary() {
      setDashboardPendingIfEmpty(dashboardQuantitative, "načítám...");
      try {
        const quantitative = await fetchJson("/api/quantitative-status");
        const quantitativeCurrentSummary = quantitative.current || {};
        const quantitativeTotals = quantitativeCurrentSummary.totals || {};
        const quantitativeLocalTotals = quantitativeTotals.local || {};
        const quantitativeGitTotals = quantitativeTotals.git_tracked || {};
        setDashboardValue(
          dashboardQuantitative,
          quantitative.ok === false
            ? `<span class="warn">nelze zjistit</span>`
            : `<span class="ok">${quantitativeLocalTotals.files || 0} souborů</span> | ${quantitativeLocalTotals.lines || 0} lokálních řádků | git ${quantitativeGitTotals.lines || 0} řádků`
        );

      } catch (err) {
        recordFrontendError(err);
        setDashboardValue(dashboardQuantitative, `<span class="warn">chyba načtení</span>`);
      }
    }

    async function refreshConsistencySummary() {
      setDashboardPendingIfEmpty(dashboardConsistency, "načítám...");
      renderConsistencyAudit({summary_text: "Načítám consistency audit samostatně..."});
      try {
        const consistency = await fetchJson("/api/consistency-status");
        if (!consistency || consistency.ok !== true || !consistency.severity_counts) throw new Error("Chybí výsledek auditu");
        const severityCounts = consistency.severity_counts || {};
        const criticalFindings = severityCounts.critical || 0;
        const warningFindings = severityCounts.warning || 0;
        const findingCount = consistency.finding_count || 0;
        const auditClass = criticalFindings > 0 ? "bad" : warningFindings > 0 ? "warn" : "ok";
        setDashboardValue(
          dashboardConsistency,
          consistency.ok === false
            ? `<span class="warn">nelze zjistit</span>`
            : `<span class="${auditClass}">${escapeDashboardHtml(consistencyDashboardSummary(consistency))}</span>`
        );
        setDashboardStatusSignal(
          "consistency",
          consistency.ok === false ? "unknown" : criticalFindings > 0 ? "bad" : warningFindings > 0 ? "warn" : "ok",
          consistency.ok === false ? "Audit: nelze zjistit" : `Audit: ${consistencyDashboardSummary(consistency)}`
        );
        renderConsistencyAudit(consistency || {});
        clearFrontendErrorsMatching("escapeHtml");
      } catch (err) {
        recordFrontendError(err);
        setDashboardValue(dashboardConsistency, `<span class="warn">chyba načtení</span>`);
        setDashboardStatusSignal("consistency", "unknown", `Audit: chyba načtení (${err})`);
        renderConsistencyAudit({summary_text: `Chyba načtení consistency auditu: ${err}`});
      }
    }

    async function refreshQuickNotesSummary() {
      if (quickNotesRefreshInFlight) return;
      quickNotesRefreshInFlight = true;
      setDashboardPendingIfEmpty(dashboardQuickNotes, "načítám...");
      try {
        const quickNotes = await fetchJson("/api/quick-notes/status");
        if (!quickNotes || quickNotes.ok !== true || !quickNotes.counts) throw new Error("Chybí stav poznámek");
        const counts = quickNotes.counts || {};
        const active = counts.active || 0;
        const first = (quickNotes.notes || [])[0] || {};
        const firstClass = first.triage && first.triage.classification ? ` | poslední: ${escapeDashboardHtml(first.triage.classification)}` : "";
        setDashboardValue(
          dashboardQuickNotes,
          quickNotes.ok === false
            ? `<span class="warn">nelze načíst</span>`
            : `<span class="${active > 0 ? "work" : "ok"}">${active} aktivní</span>${firstClass}`
        );
        setDashboardStatusSignal(
          "quickNotes",
          quickNotes.ok === false ? "unknown" : active > 0 ? "work" : "ok",
          quickNotes.ok === false ? "QN: nelze načíst" : active > 0 ? `QN: ${active} aktivních poznámek` : "QN inbox je prázdný"
        );
      } catch (err) {
        recordFrontendError(err);
        setDashboardValue(dashboardQuickNotes, `<span class="warn">chyba načtení</span>`);
        setDashboardStatusSignal("quickNotes", "unknown", `QN: chyba načtení (${err})`);
      } finally {
        quickNotesRefreshInFlight = false;
      }
    }

    async function openQuantitativeModal() {
      quantitativeModal.classList.remove("hidden");
      quantitativeStatus.textContent = "Načítám systémový souhrn...";
      quantitativeCurrent.textContent = "";
      quantitativePrevious.textContent = "";
      quantitativeDiffTotals.innerHTML = "";
      quantitativeDiffList.innerHTML = "";
      try {
        const data = await fetchJson("/api/quantitative-status");
        currentQuantitative = data;
        renderQuantitativeStatus(data);
      } catch (err) {
        recordFrontendError(err);
        quantitativeStatus.textContent = `Chyba načtení systémového souhrnu: ${err}`;
      }
    }

    function closeQuantitativeModal() {
      quantitativeModal.classList.add("hidden");
    }

    async function openProjectAuditModal() {
      projectAuditModal.classList.remove("hidden");
      projectAuditStatus.textContent = "Načítám systémový audit...";
      projectAuditText.textContent = "";
      await Promise.all([
        fetchJson("/api/project-audit?mode=quick")
          .then((data) => renderProjectAuditReport(data))
          .catch((err) => {
            recordFrontendError(err);
            projectAuditStatus.textContent = `Chyba načtení systémového auditu: ${err}`;
          }),
        loadRecentProjectAuditReports(),
      ]);
    }

    function closeProjectAuditModal() {
      projectAuditModal.classList.add("hidden");
    }

    function renderProjectAuditReport(data) {
      projectAuditStatus.textContent = data.message || "Systémový audit načten.";
      projectAuditText.textContent = data.report || "Report je prázdný.";
    }

    async function loadRecentProjectAuditReports() {
      try {
        const data = await fetchJson("/api/project-audit/recent?limit=5");
        renderRecentProjectAuditReports(data.reports || []);
      } catch (err) {
        recordFrontendError(err);
        projectAuditRecentList.innerHTML = `<div class="muted">Nelze načíst uložené audity: ${escapeHtml(err.message || String(err))}</div>`;
      }
    }

    function renderRecentProjectAuditReports(reports) {
      projectAuditRecentList.innerHTML = "";
      if (!reports.length) {
        projectAuditRecentList.innerHTML = '<div class="muted">Zatím není uložený žádný audit.</div>';
        return;
      }
      reports.forEach((report) => {
        const item = document.createElement("div");
        item.className = "project-row";
        item.innerHTML = `
          <div>
            <strong>${escapeHtml(report.name || "")}</strong>
            <div class="project-meta">${escapeHtml(report.modified_at || "")} · ${Number(report.size || 0)} B</div>
            <div class="project-meta">${escapeHtml(report.path || "")}</div>
          </div>
          <button class="secondary" type="button">Načíst</button>
        `;
        item.querySelector("button").addEventListener("click", () => loadProjectAuditReport(report.name || ""));
        projectAuditRecentList.appendChild(item);
      });
    }

    async function loadProjectAuditReport(name) {
      if (!name) return;
      projectAuditStatus.textContent = "Načítám uložený audit...";
      try {
        const data = await fetchJson(`/api/project-audit/report?name=${encodeURIComponent(name)}`);
        renderProjectAuditReport(data);
      } catch (err) {
        recordFrontendError(err);
        projectAuditStatus.textContent = `Chyba načtení uloženého auditu: ${err}`;
      }
    }

    async function saveProjectAuditReport() {
      const original = projectAuditSaveBtn.textContent;
      projectAuditSaveBtn.disabled = true;
      projectAuditSaveBtn.textContent = "Ukládám...";
      projectAuditStatus.textContent = "Generuji a ukládám full systémový audit...";
      try {
        const res = await fetch("/api/project-audit/save", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({mode: "full"}),
        });
        if (!res.ok) {
          throw new Error(`/api/project-audit/save returned ${res.status}`);
        }
        const data = await res.json();
        renderProjectAuditReport(data);
        await loadRecentProjectAuditReports();
      } catch (err) {
        recordFrontendError(err);
        projectAuditStatus.textContent = `Chyba uložení systémového auditu: ${err}`;
      } finally {
        projectAuditSaveBtn.disabled = false;
        projectAuditSaveBtn.textContent = original;
      }
    }

    function renderQuantitativeStatus(data) {
      const current = data.current || {};
      const previous = data.previous || null;
      const diff = data.diff || {};
      const currentLocal = (current.totals && current.totals.local) || {files: 0, lines: 0};
      const currentGit = (current.totals && current.totals.git_tracked) || {files: 0, lines: 0};
      const previousLocal = previous ? (((previous.totals || {}).local) || {files: 0, lines: 0}) : {files: 0, lines: 0};
      const previousGit = previous ? (((previous.totals || {}).git_tracked) || {files: 0, lines: 0}) : {files: 0, lines: 0};
      const diffLocal = (diff.totals && diff.totals.local) || {files: 0, lines: 0};
      const diffGit = (diff.totals && diff.totals.git_tracked) || {files: 0, lines: 0};

      quantitativeStatus.textContent = data.message || "Systémový souhrn načten.";
      quantitativeCurrent.textContent = [
        `Created: ${current.created_at || ""}`,
        `Git: ${current.git_summary || ""}`,
        `Stored: ${current.stored_path || "ne"}`,
        "",
        `Lokalni: ${currentLocal.files || 0} souborů, ${currentLocal.lines || 0} řádků`,
        `Git tracked: ${currentGit.files || 0} souborů, ${currentGit.lines || 0} řádků`,
      ].join("\n");
      quantitativePrevious.textContent = previous ? [
        `Created: ${previous.created_at || ""}`,
        `Git: ${previous.git_summary || ""}`,
        `Lokalni: ${previousLocal.files || 0} souborů, ${previousLocal.lines || 0} řádků`,
        `Git tracked: ${previousGit.files || 0} souborů, ${previousGit.lines || 0} řádků`,
      ].join("\n") : "Žádný předchozí snapshot nebyl nalezen.";

      quantitativeDiffTotals.innerHTML = "";
      [
        ["Lokalni soubory", diffLocal.files],
        ["Lokalni řádky", diffLocal.lines],
        ["Git tracked soubory", diffGit.files],
        ["Git tracked řádky", diffGit.lines],
      ].forEach(([label, delta]) => {
        const row = document.createElement("div");
        row.className = "quantitative-diff-meta";
        row.textContent = `${label}: ${formatDelta(Number(delta))}`;
        quantitativeDiffTotals.appendChild(row);
      });

      quantitativeDiffList.innerHTML = "";
      const sections = [
        ["Lokalní diff", diff.local || []],
        ["Git tracked diff", diff.git_tracked || []],
      ];
      sections.forEach(([label, items]) => {
        const heading = document.createElement("div");
        heading.className = "project-meta";
        heading.textContent = label;
        quantitativeDiffList.appendChild(heading);
        if (!items.length) {
          const empty = document.createElement("div");
          empty.className = "quantitative-diff-meta";
          empty.textContent = "Bez změn.";
          quantitativeDiffList.appendChild(empty);
          return;
        }
        items.forEach((item) => {
          const row = document.createElement("div");
          row.className = "quantitative-diff-item";
          const title = document.createElement("div");
          title.className = "project-title";
          title.textContent = item.extension || "";
          const meta = document.createElement("div");
          meta.className = "quantitative-diff-meta";
          meta.textContent = `Soubory ${formatDelta(Number(item.delta_files))} | Řádky ${formatDelta(Number(item.delta_lines))} | nyní ${item.files || 0} souborů / ${item.lines || 0} řádků`;
          row.appendChild(title);
          row.appendChild(meta);
          quantitativeDiffList.appendChild(row);
        });
      });
    }

    function formatDelta(value) {
      const prefix = value > 0 ? "+" : "";
      return `${prefix}${value}`;
    }

    function vaultSummaryCount(raw, label) {
      const prefix = `- ${label}:`;
      const line = raw
        .split(/\r?\n/)
        .find((candidate) => candidate.startsWith(prefix));
      if (!line) return null;
      const match = line.slice(prefix.length).trim().match(/^(\d+)/);
      return match ? Number(match[1]) : null;
    }

    function appendVaultMetric(target, label, value, tone = "") {
      const metric = document.createElement("div");
      metric.className = "metric";
      const metricValue = document.createElement("span");
      metricValue.className = `metric-value${tone ? " " + tone : ""}`;
      metricValue.textContent = value === null ? "—" : String(value);
      const metricLabel = document.createElement("span");
      metricLabel.className = "metric-label";
      metricLabel.textContent = label;
      metric.appendChild(metricValue);
      metric.appendChild(metricLabel);
      target.appendChild(metric);
    }

    function vaultTechnicalDetails(raw) {
      const hiddenPrefixes = [
        "Document vault status",
        "- Dokumentu v indexu:",
        "- Inbox incoming (ceka na zpracovani):",
        "Dalsi krok:"
      ];
      return raw
        .split(/\r?\n/)
        .filter((line) => !hiddenPrefixes.some((prefix) => line.startsWith(prefix)))
        .join("\n")
        .trim();
    }

    function renderVaultSummary(text, work = {}) {
      vaultText.innerHTML = "";
      const raw = text || "";
      if (!raw) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = "Souhrn vaultu není dostupný.";
        vaultText.appendChild(empty);
        return;
      }
      const summary = work.summary || {};
      const review = work.review || {};
      const documentCount = vaultSummaryCount(raw, "Dokumentu v indexu");
      const inboxCount = vaultSummaryCount(raw, "Inbox incoming (ceka na zpracovani)");
      const reviewCount = Number(summary.review_pending_count || review.pending_count || 0);
      const problemCount = Number(summary.problem_count || 0);

      const current = document.createElement("div");
      current.className = "vault-current";
      const title = document.createElement("div");
      title.className = "voice-card-title";
      title.textContent = "Aktuální stav dokumentů";
      const metrics = document.createElement("div");
      metrics.className = "dashboard-metrics vault-metrics";
      appendVaultMetric(metrics, "Uloženo v trezoru", documentCount);
      appendVaultMetric(metrics, "Čeká v inboxu", inboxCount, inboxCount > 0 ? "warn" : "ok");
      appendVaultMetric(metrics, "K vyřešení", reviewCount, reviewCount > 0 ? "warn" : "ok");
      appendVaultMetric(metrics, "Problémy", problemCount, problemCount > 0 ? "bad" : "ok");
      const hint = document.createElement("div");
      hint.className = "status-line";
      hint.textContent = inboxCount > 0
        ? `V inboxu čeká ${inboxCount} souborů na zpracování.`
        : reviewCount > 0
          ? `Inbox je prázdný; ${reviewCount} uložených dokumentů čeká na vyřešení.`
          : problemCount > 0
            ? `Inbox je prázdný; ${problemCount} položek vyžaduje ruční kontrolu.`
            : "Dokumentový trezor nyní nevyžaduje žádnou akci.";
      const actions = document.createElement("div");
      actions.className = "vault-summary-actions";
      const openDocuments = document.createElement("button");
      openDocuments.className = "secondary";
      openDocuments.type = "button";
      openDocuments.textContent = "Zpracovat další dokument";
      openDocuments.addEventListener("click", openDocumentsPanel);
      actions.appendChild(openDocuments);
      current.appendChild(title);
      current.appendChild(metrics);
      current.appendChild(hint);
      current.appendChild(actions);
      vaultText.appendChild(current);

      const technicalText = vaultTechnicalDetails(raw);
      if (technicalText) {
        const details = document.createElement("details");
        const summary = document.createElement("summary");
        summary.textContent = "Historie a technické podrobnosti";
        const note = document.createElement("div");
        note.className = "status-line";
        note.textContent = "Stará auditní stopa slouží jen ke zpětné kontrole přesunů a mazání.";
        const technical = document.createElement("pre");
        technical.textContent = technicalText;
        details.appendChild(summary);
        details.appendChild(note);
        details.appendChild(technical);
        vaultText.appendChild(details);
      }
    }

    function classifyBackup(text, status) {
      if (status && typeof status === "object") {
        const raw = String(status.status || "");
        if (raw === "ok") return {label: "v pořádku", className: "ok"};
        if (raw === "missing" || raw === "stale") return {label: "potřebuje zálohu", className: "warn"};
        if (raw === "error") return {label: "chyba stavu zálohy", className: "warn"};
      }
      if (!text) return {label: "neznámý stav", className: "warn"};
      const lower = text.toLocaleLowerCase("cs-CZ");
      if (lower.includes("starsi nez 3 dny") || lower.includes("starší než 3 dny") || lower.includes("chybi") || lower.includes("chybí")) {
        return {label: "potřebuje zálohu", className: "warn"};
      }
      if (lower.includes("posledni uspesna") || lower.includes("poslední úspěšná")) {
        return {label: "záloha evidovaná", className: "ok"};
      }
      if (
        lower.includes("v 3dennim intervalu")
        || lower.includes("v 3denním intervalu")
        || lower.includes("posledni zaloha je v 3dennim intervalu")
        || lower.includes("poslední záloha je v 3denním intervalu")
        || lower.includes("v poradku")
        || lower.includes("v pořádku")
      ) {
        return {label: "v pořádku", className: "ok"};
      }
      return {label: "zkontrolovat", className: "warn"};
    }

    function renderWorkList(target, items, mapItem, emptyText) {
      target.innerHTML = "";
      if (!items || items.length === 0) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = emptyText;
        target.appendChild(empty);
        return;
      }
      items.slice(0, 5).forEach((item) => {
        const mapped = mapItem(item);
        const row = document.createElement("div");
        row.className = "work-item";
        const title = document.createElement("div");
        title.textContent = mapped.title || "";
        const meta = document.createElement("div");
        meta.className = "work-meta";
        meta.textContent = mapped.meta || "";
        row.appendChild(title);
        row.appendChild(meta);
        target.appendChild(row);
      });
    }

    function renderDownloads(downloads) {
      downloadPills.innerHTML = "";
      const counts = downloads.counts || {};
      Object.keys(counts).sort().forEach((key) => {
        const pill = document.createElement("span");
        pill.className = `pill ${statusClass(key)}`;
        pill.textContent = `${key}: ${counts[key]}`;
        downloadPills.appendChild(pill);
      });
      downloadsBody.innerHTML = "";
      (downloads.items || []).slice(0, 20).forEach((item) => {
        const row = document.createElement("tr");
        row.innerHTML = `<td class="name"></td><td></td><td></td>`;
        row.children[0].textContent = item.name || "";
        row.children[1].textContent = item.status || "";
        row.children[1].className = statusClass(item.status || "");
        row.children[2].textContent = item.modified_at || "";
        downloadsBody.appendChild(row);
      });
      if (!downloads.items || downloads.items.length === 0) {
        const row = document.createElement("tr");
        row.innerHTML = `<td colspan="3">Žádné PDF nenalezeno.</td>`;
        downloadsBody.appendChild(row);
      }
    }

	    async function postAction(url, button) {
      button.disabled = true;
      showMessage("Provádím akci...");
      try {
        const res = await fetch(url, {method: "POST"});
        const data = await res.json();
        showMessage(data.message || data.error || (
          !res.ok || data.ok === false ? "Akce se nepodařila."
            : data.ok === true ? "Hotovo."
              : "Výsledek akce není potvrzený. Než ji zopakuješ, obnov stav."
        ));
        await refresh();
	      } catch (err) {
	        recordFrontendError(err);
	        showMessage(`Výsledek akce se nepodařilo ověřit: ${err}. Než ji zopakuješ, obnov stav.`);
	      } finally {
        button.disabled = false;
	      }
	    }

	    async function restartCockpit() {
	      const ok = window.confirm(
	        "Restartovat lokální Samantha Cockpit?\n\n" +
	        "Akce ukončí jen ověřený proces Cockpitu na portu 8770 a spustí ho znovu. " +
	        "Stránka bude pár sekund nedostupná."
	      );
	      if (!ok) return;
	      dashboardRestartBtn.disabled = true;
	      showMessage("Spouštím bezpečný restart Cockpitu...");
	      const waitForCockpitAndReload = async () => {
	        await new Promise((resolve) => window.setTimeout(resolve, 2500));
	        for (let attempt = 1; attempt <= 45; attempt += 1) {
	          try {
	            const probe = await fetch("/api/server/health", {cache: "no-store"});
	            if (probe.ok) {
	              showMessage("Cockpit znovu běží. Obnovuji stránku...");
	              window.location.reload();
	              return;
	            }
	          } catch (probeErr) {
	            // Cockpit se prave restartuje; dalsi pokus probehne za chvili.
	          }
	          showMessage(`Čekám na návrat Cockpitu... pokus ${attempt}/45`);
	          await new Promise((resolve) => window.setTimeout(resolve, 1000));
	        }
	        showMessage("Cockpit se restartoval pomaleji než čekám. Zkus stránku obnovit ručně.");
	        dashboardRestartBtn.disabled = false;
	      };
	      try {
	        const res = await fetch("/api/cockpit/restart", {
	          method: "POST",
	          headers: {"Content-Type": "application/json"},
	          body: JSON.stringify({confirmed: true})
	        });
	        const data = await res.json();
	        showMessage(data.message || (data.ok ? "Restart zahájen." : "Restart se nepodařilo zahájit."));
	        if (data.ok) {
	          await waitForCockpitAndReload();
	        } else {
	          dashboardRestartBtn.disabled = false;
	        }
	      } catch (err) {
	        recordFrontendError(err);
	        showMessage("Spojení se při restartu přerušilo. Počkám, až Cockpit znovu odpoví.");
	        await waitForCockpitAndReload();
	      }
	    }

			function formatAwakeModeRemaining(totalSeconds) {
			  const seconds = Math.max(0, Number(totalSeconds) || 0);
			  const hours = Math.floor(seconds / 3600);
			  const minutes = Math.ceil((seconds % 3600) / 60);
			  if (hours && minutes) return `${hours} h ${minutes} min`;
			  if (hours) return `${hours} h`;
			  if (minutes) return `${minutes} min`;
			  return "méně než minuta";
			}

			function setAwakeModeControls() {
			  awakeModeDurationButtons.forEach((button) => {
			    button.disabled = awakeModeBusy || awakeModeActive;
			  });
			  awakeModeStopBtn.disabled = awakeModeBusy || !awakeModeActive;
			}

			function renderAwakeMode(data) {
			  const safe = data || {};
			  awakeModeActive = Boolean(safe.ok && safe.active);
			  awakeModeRemainingSeconds = awakeModeActive
			    ? Math.max(0, Number(safe.remaining_seconds) || 0)
			    : 0;
			  awakeModeCard.classList.toggle("active", awakeModeActive);
			  awakeModeStatus.textContent = safe.message || (awakeModeActive
			    ? "Mac zůstává vzhůru pro vzdálený Cockpit."
			    : "Časově omezený režim není aktivní.");
			  if (!safe.ok) {
			    awakeModeCountdown.textContent = "Stav nelze bezpečně ověřit.";
			  } else if (awakeModeActive) {
			    awakeModeCountdown.textContent = `Zbývá ${formatAwakeModeRemaining(awakeModeRemainingSeconds)}`;
			  } else {
			    awakeModeCountdown.textContent = "Režim není aktivní.";
			  }
			  setAwakeModeControls();
			}

			async function refreshAwakeMode() {
			  if (awakeModeRefreshInFlight || awakeModeBusy) return;
			  awakeModeRefreshInFlight = true;
			  try {
			    const data = await fetchJson("/api/cockpit/awake-mode");
			    renderAwakeMode(data);
			  } catch (err) {
			    recordFrontendError(err);
			    renderAwakeMode({
			      ok: false,
			      active: false,
			      message: `Stav režimu se nepodařilo načíst: ${err}`,
			    });
			  } finally {
			    awakeModeRefreshInFlight = false;
			  }
			}

			async function startAwakeMode(hours) {
			  const duration = Number(hours);
			  if (![1, 2, 4].includes(duration) || awakeModeBusy || awakeModeActive) return;
			  const confirmed = window.confirm(
			    `Ponechat otevřený MacBook vzhůru ${duration} ${duration === 1 ? "hodinu" : "hodiny"}?\n\n` +
			    "Režim zvýší spotřebu baterie a po vypršení se automaticky ukončí. Zavření víka Mac uspí."
			  );
			  if (!confirmed) return;
			  awakeModeBusy = true;
			  setAwakeModeControls();
			  awakeModeStatus.textContent = "Spouštím časově omezený režim…";
			  try {
			    const data = await postJson("/api/cockpit/awake-mode", {
			      action: "start",
			      hours: duration,
			    });
			    if (!data.ok) {
			      awakeModeStatus.textContent = data.message || "Režim se nepodařilo spustit.";
			      showMessage(awakeModeStatus.textContent);
			      awakeModeBusy = false;
			      await refreshAwakeMode();
			      return;
			    }
			    renderAwakeMode(data);
			    showMessage(data.message || "Časově omezený režim byl spuštěn.");
			  } catch (err) {
			    recordFrontendError(err);
			    awakeModeStatus.textContent = `Režim se nepodařilo spustit: ${err}`;
			    showMessage(awakeModeStatus.textContent);
			  } finally {
			    awakeModeBusy = false;
			    setAwakeModeControls();
			  }
			}

			async function stopAwakeMode() {
			  if (awakeModeBusy || !awakeModeActive) return;
			  awakeModeBusy = true;
			  setAwakeModeControls();
			  awakeModeStatus.textContent = "Ukončuji časově omezený režim…";
			  try {
			    const data = await postJson("/api/cockpit/awake-mode", {action: "stop"});
			    if (!data.ok) {
			      awakeModeStatus.textContent = data.message || "Režim se nepodařilo ukončit.";
			      showMessage(awakeModeStatus.textContent);
			      awakeModeBusy = false;
			      await refreshAwakeMode();
			      return;
			    }
			    renderAwakeMode(data);
			    showMessage(data.message || "Časově omezený režim byl ukončen.");
			  } catch (err) {
			    recordFrontendError(err);
			    awakeModeStatus.textContent = `Režim se nepodařilo ukončit: ${err}`;
			    showMessage(awakeModeStatus.textContent);
			  } finally {
			    awakeModeBusy = false;
			    setAwakeModeControls();
			  }
			}

			function tickAwakeModeCountdown() {
			  if (!awakeModeActive || awakeModeRemainingSeconds <= 0) return;
			  awakeModeRemainingSeconds = Math.max(0, awakeModeRemainingSeconds - 1);
			  awakeModeCountdown.textContent = `Zbývá ${formatAwakeModeRemaining(awakeModeRemainingSeconds)}`;
			  if (awakeModeRemainingSeconds === 0) {
			    refreshAwakeMode();
			  }
			}

	    function isRemoteCockpitClient() {
	      const host = String(window.location.hostname || "").toLowerCase();
	      return Boolean(host && !["127.0.0.1", "localhost", "::1"].includes(host));
	    }

	    function isMobileCockpitClient() {
	      const userAgent = String(navigator.userAgent || "").toLowerCase();
	      const platform = String(navigator.platform || "").toLowerCase();
	      return /iphone|ipad|ipod|android/.test(userAgent) || /iphone|ipad|ipod/.test(platform);
	    }

	    function shouldUseSystemSpeechFallback() {
	      return !(isRemoteCockpitClient() && isMobileCockpitClient());
	    }

	    let voiceAudioContext = null;
	    let voiceAudioUnlocked = false;
	    let voiceSpeechInProgress = false;
	    const VOICE_AUDIO_DECODE_TIMEOUT_MS = 5000;

	    function getVoiceAudioContext() {
	      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
	      if (!AudioContextClass) return null;
	      if (voiceAudioContext && voiceAudioContext.state === "closed") {
	        voiceAudioContext = null;
	        voiceAudioUnlocked = false;
	      }
	      if (!voiceAudioContext) {
	        voiceAudioContext = new AudioContextClass();
	        const observedContext = voiceAudioContext;
	        observedContext.addEventListener("statechange", () => {
	          if (voiceAudioContext !== observedContext) return;
	          const state = String(observedContext.state || "unknown");
	          const running = state === "running";
	          if (!running) voiceAudioUnlocked = false;
	        });
	      }
	      return voiceAudioContext;
	    }

	    async function ensureVoiceAudioContextRunning(context) {
	      if (!context) return false;
	      const state = String(context.state || "unknown");
	      if (["suspended", "interrupted"].includes(state)) {
	        await context.resume();
	      }
	      if (context.state !== "running") {
	        throw new Error(`Audiokanal zustal ve stavu ${context.state || "unknown"}.`);
	      }
	      return true;
	    }

	    async function primeVoiceAudioContextFromGesture() {
	      const context = getVoiceAudioContext();
	      if (!context) return false;
	      await ensureVoiceAudioContextRunning(context);
	      const source = context.createBufferSource();
	      source.buffer = context.createBuffer(1, 1, 22050);
	      source.connect(context.destination);
	      source.start(0);
	      voiceAudioUnlocked = true;
	      return true;
	    }

	    function base64ToArrayBuffer(base64) {
	      const binary = window.atob(String(base64 || ""));
	      const bytes = new Uint8Array(binary.length);
	      for (let index = 0; index < binary.length; index += 1) {
	        bytes[index] = binary.charCodeAt(index);
	      }
	      return bytes.buffer;
	    }

	    function withVoiceAudioTimeout(promise, timeoutMs, stage) {
	      return new Promise((resolve, reject) => {
	        const timer = window.setTimeout(() => {
	          const error = new Error(`${stage} překročilo časový limit.`);
	          error.name = "VoiceAudioTimeoutError";
	          reject(error);
	        }, timeoutMs);
	        Promise.resolve(promise).then(
	          (value) => {
	            window.clearTimeout(timer);
	            resolve(value);
	          },
	          (error) => {
	            window.clearTimeout(timer);
	            reject(error);
	          }
	        );
	      });
	    }

	    async function playVoiceAudioBase64(edgeData) {
	      if (!voiceAudioUnlocked || !edgeData || !edgeData.audio_base64) return false;
	      const context = getVoiceAudioContext();
	      if (!context) return false;
	      await ensureVoiceAudioContextRunning(context);
	      const audioBuffer = await withVoiceAudioTimeout(
	        context.decodeAudioData(base64ToArrayBuffer(edgeData.audio_base64)),
	        VOICE_AUDIO_DECODE_TIMEOUT_MS,
	        "Dekódování zvuku"
	      );
	      const playbackTimeoutMs = Math.max(15000, Math.ceil(Number(audioBuffer.duration || 0) * 1000) + 5000);
	      await withVoiceAudioTimeout(new Promise((resolve, reject) => {
	        const source = context.createBufferSource();
	        source.buffer = audioBuffer;
	        source.connect(context.destination);
	        source.onended = resolve;
	        try {
	          source.start(0);
	        } catch (err) {
	          reject(err);
	        }
	      }), playbackTimeoutMs, "Přehrávání zvuku");
	      return true;
	    }

	    function isExpectedAudioAutoplayBlock(error) {
	      const name = String(error && error.name || "").toLowerCase();
	      const message = String(error && error.message || error || "").toLowerCase();
	      return name === "notallowederror"
	        || message.includes("not allowed by the user agent")
	        || message.includes("user denied permission")
	        || message.includes("play() failed because the user didn't interact");
	    }

	    async function speakText(text, button, label, options = {}) {
	      const cleaned = (text || "").trim();
	      if (!cleaned) {
	        showMessage("Nejdřív označ text, který mám přečíst.");
	        return;
	      }
	      if (voiceSpeechInProgress) return;
	      voiceSpeechInProgress = true;
	      const allowSystemFallback = options.allowSystemFallback !== false && shouldUseSystemSpeechFallback();
	      button.disabled = true;
	      showMessage(label || "Čtu nahlas...");
	      try {
	        if (isRemoteCockpitClient()) {
	          try {
	            await primeVoiceAudioContextFromGesture();
	          } catch (audioPrimeErr) {
	            voiceAudioUnlocked = false;
	          }
	        }
	        const edgeRes = await fetch("/api/speech/edge-tts", {
	          method: "POST",
	          headers: {"Content-Type": "application/json"},
	          body: JSON.stringify({text: cleaned})
	        });
	        const edgeData = await edgeRes.json();
	        if (edgeData.ok && edgeData.audio_base64) {
	          if (isRemoteCockpitClient() && voiceAudioUnlocked) {
	            try {
	              await playVoiceAudioBase64(edgeData);
	              showMessage(edgeData.message || "Přehráno v tomto prohlížeči.");
	              return;
	            } catch (contextPlayErr) {
	              if (isExpectedAudioAutoplayBlock(contextPlayErr)) {
	                voiceAudioUnlocked = false;
	              }
	            }
	          }
	          const audio = new Audio(`data:${edgeData.mime_type || "audio/mpeg"};base64,${edgeData.audio_base64}`);
	          try {
	            await audio.play();
	            showMessage(edgeData.message || "Přečteno českým mužským hlasem.");
	            return;
	          } catch (playErr) {
	            const autoplayBlocked = isExpectedAudioAutoplayBlock(playErr);
	            if (!autoplayBlocked) {
	              recordFrontendError(playErr);
	            }
	            if (!allowSystemFallback) {
	              showMessage(autoplayBlocked
	                ? "Prohlížeč zablokoval přehrání. Klepni na tlačítko pro předčítání znovu."
	                : "Přehrání v prohlížeči se nepodařilo.");
	              return;
	            }
	          }
	        }
	        if (!allowSystemFallback) {
	          showMessage("Přehrání v prohlížeči se nepodařilo.");
	          return;
	        }
	        const res = await fetch("/api/speech/speak", {
	          method: "POST",
	          headers: {"Content-Type": "application/json"},
	          body: JSON.stringify({text: cleaned})
	        });
	        const data = await res.json();
	        const fallbackHint = edgeData && edgeData.message ? ` Edge TTS: ${edgeData.message}` : "";
	        showMessage((data.message || (data.ok ? "Přečteno nahlas." : "Hlasový výstup selhal.")) + fallbackHint);
	      } catch (err) {
	        recordFrontendError(err);
	        showMessage(`Chyba hlasového výstupu: ${err}`);
	      } finally {
	        button.disabled = false;
	        voiceSpeechInProgress = false;
	      }
	    }

	    async function speakDashboardStatus() {
	      const parts = [
	        statusLine.textContent,
	        dashboardOverallLabel.textContent,
	        dashboardOverallReason.textContent,
	        decisionCockpitStatus.textContent
	      ].map((part) => (part || "").trim()).filter(Boolean);
	      const text = parts.length
	        ? parts.join(". ")
	        : "Samantha Cockpit běží, ale aktuální stav ještě není načtený.";
	      await speakText(text, dashboardSpeakBtn, "Čtu aktuální stav nahlas...");
	    }

	    async function speakSelectedText() {
	      const currentSelection = captureSelectedSpeechText();
	      const text = currentSelection || lastSelectedSpeechText;
	      await speakText(text, dashboardSpeakSelectionBtn, "Čtu vybraný text nahlas...");
	    }

		    function renderCodexApproval(approval) {
		      if (!codexApprovalCard) return;
			      const active = Boolean(approval && approval.active);
			      codexApprovalCard.classList.toggle("hidden", !active);
			      if (!active) {
			        lastCodexApprovalActive = false;
			        return;
			      }
			      const becameActive = !lastCodexApprovalActive;
			      lastCodexApprovalActive = true;
		      const reason = String(approval.reason || approval.message || "Codex čeká na systémové potvrzení.").trim();
		      const command = String(approval.command || approval.action || "").trim();
		      const risk = String(approval.risk || "").trim();
		      const nextStep = String(approval.next_step || "").trim();
		      const confirmationText = String(approval.confirmation_text || "").trim();
		      if (codexApprovalReason) {
		        codexApprovalReason.textContent = reason;
		      }
		      if (codexApprovalCommand) {
		        codexApprovalCommand.textContent = command || "V Codexu je otevřená systémová žádost o povolení.";
		      }
		      if (codexApprovalRisk) {
		        codexApprovalRisk.textContent = risk || "Běžné systémové potvrzení. Před schválením se řiď textem v Codexu, pokud ukazuje vyšší riziko.";
		      }
		      if (codexApprovalNextStep) {
		        codexApprovalNextStep.textContent = nextStep || "Otevři aktivní Codex relaci a schval nebo zamítni systémové potvrzení podle zobrazeného textu.";
		      }
		      if (codexApprovalConfirmationBlock) {
		        codexApprovalConfirmationBlock.classList.toggle("hidden", !confirmationText);
		      }
		      if (codexApprovalConfirmationText) {
		        codexApprovalConfirmationText.textContent = confirmationText;
		      }
		      if (codexApprovalConfirmationInput && confirmationText && codexApprovalConfirmationInput.value.trim() !== confirmationText) {
		        codexApprovalConfirmationInput.value = confirmationText;
		      }
			      if (codexApprovalCopyConfirmationBtn) {
			        codexApprovalCopyConfirmationBtn.classList.toggle("hidden", !confirmationText);
			        codexApprovalCopyConfirmationBtn.disabled = !confirmationText;
			      }
			      if (becameActive) {
			        showMessage(confirmationText
			          ? "Codex čeká na potvrzení. Přesná potvrzovací věta je v samostatné kartě."
			          : "Codex čeká na potvrzení. Samostatná karta ukazuje bezpečný další krok."
			        );
			        window.setTimeout(() => {
			          try {
			            codexApprovalCard.scrollIntoView({block: "center", behavior: "smooth"});
			          } catch (_err) {
			            codexApprovalCard.scrollIntoView();
			          }
			        }, 100);
			      }
			    }

		    async function clearCodexApprovalCard() {
		      if (codexApprovalClearBtn) codexApprovalClearBtn.disabled = true;
		      try {
		        const data = await postJson("/api/codex-approval/clear", {
		          confirmed: true,
		          note: "Vyčištěno z Cockpitu po ručním vyřešení nebo zrušení systémového potvrzení."
		        });
		        showMessage(data.message || (data.ok ? "Karta Codex potvrzení byla vyčištěna." : "Kartu se nepodařilo vyčistit."));
		        await refresh({silent: true, includeSecondary: false});
		      } catch (err) {
		        recordFrontendError(err);
		        showMessage(`Vyčištění karty Codex potvrzení selhalo: ${err}`);
		      } finally {
		        if (codexApprovalClearBtn) codexApprovalClearBtn.disabled = false;
		      }
		    }

		    async function copyCodexApprovalConfirmation() {
		      const text = String((codexApprovalConfirmationInput && codexApprovalConfirmationInput.value) || (codexApprovalConfirmationText && codexApprovalConfirmationText.textContent) || "").trim();
		      if (!text) return;
		      if (codexApprovalCopyConfirmationBtn) codexApprovalCopyConfirmationBtn.disabled = true;
		      try {
		        if (navigator.clipboard && navigator.clipboard.writeText) {
		          await navigator.clipboard.writeText(text);
		          showMessage("Potvrzovací věta je zkopírovaná.");
		        } else {
		          if (codexApprovalConfirmationInput) {
		            codexApprovalConfirmationInput.focus();
		            codexApprovalConfirmationInput.select();
		          }
		          showMessage("Větu nejde automaticky kopírovat, ale je označená v poli.");
		        }
		      } catch (err) {
		        recordFrontendError(err);
		        showMessage(`Kopírování potvrzovací věty selhalo: ${err}`);
		      } finally {
		        if (codexApprovalCopyConfirmationBtn) codexApprovalCopyConfirmationBtn.disabled = false;
		      }
		    }

    const {searchDocuments, refreshAfterTrash} = window.SamanthaDocumentSearch.create({
      elements: {documentSearchInput, documentSearchBtn, documentSearchStatus, documentSearchResults,
        documentSearchPagination: document.getElementById("documentSearchPagination"),
        documentSearchPreviousBtn: document.getElementById("documentSearchPreviousBtn"),
        documentSearchNextBtn: document.getElementById("documentSearchNextBtn"),
        documentSearchRange: document.getElementById("documentSearchRange"),
        documentSearchTrashLink: document.getElementById("documentSearchTrashLink")},
      fetch: (...args) => fetch(...args),
      readingStatusOptions,
      openDocumentForReading,
      openPurchaseForReading,
      printDocument,
      archiveDocument,
      trashDocument: (reference, button) => SamanthaDocumentLifecycle.apply("document", reference, "trash", button),
      setDocumentReadingStatus,
    });

    let documentReaderWindow = null;
    window.addEventListener("message", event => {
      if (event.origin === window.location.origin && event.source === documentReaderWindow
          && event.data === "samantha-document-trashed") {
        void refreshAfterTrash();
      }
    });

    async function postJson(url, payload) {
      const res = await fetch(url, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload || {})
      });
      return await res.json();
    }

    function documentReaderUrl(documentId) {
      return `/documents/read?document_id=${encodeURIComponent(documentId || "")}`;
    }

    function purchaseReaderUrl(purchaseId) {
      return `/purchases/read?purchase_id=${encodeURIComponent(purchaseId || "")}`;
    }

    function openDocumentReaderWindow(documentId, statusNode, button) {
      if (!documentId) return;
      const originalText = button ? button.textContent : "";
      if (button) button.disabled = true;
      if (button) button.textContent = "Otevírám...";
      const url = documentReaderUrl(documentId);
      try {
        const reader = window.open(url, "samanthaDocumentReader", "width=1180,height=860");
        if (reader) {
          documentReaderWindow = reader;
          reader.focus();
          if (statusNode) statusNode.textContent = "Dokument je otevřený ve čtecím okně Cockpitu.";
        } else {
          if (statusNode) statusNode.textContent = "Prohlížeč zablokoval čtečku. Použij odkaz ve zprávě.";
          showMessage("Prohlížeč zablokoval čtečku. Odkaz otevře dokument v nové kartě a zachová hledání.", url);
        }
      } catch (err) {
        recordFrontendError(err);
        if (statusNode) statusNode.textContent = `Chyba otevření dokumentu: ${err}`;
      } finally {
        if (button) button.disabled = false;
        if (button) button.textContent = originalText || "Otevřít PDF";
      }
    }

    function openDocumentForReading(documentId, button, statusNode = documentSearchStatus) {
      openDocumentReaderWindow(documentId, statusNode, button);
    }

    function openPurchaseReaderWindow(purchaseId, statusNode, button) {
      if (!purchaseId) return;
      const originalText = button ? button.textContent : "";
      if (button) button.disabled = true;
      if (button) button.textContent = "Otevírám...";
      const url = purchaseReaderUrl(purchaseId);
      try {
        const reader = window.open(url, "samanthaPurchaseReader", "width=1180,height=860");
        if (reader) {
          reader.focus();
          if (statusNode) statusNode.textContent = "Nákupní PDF je otevřené ve čtecím okně Cockpitu.";
        } else {
          if (statusNode) statusNode.textContent = "Prohlížeč zablokoval čtečku. Použij odkaz ve zprávě.";
          showMessage("Prohlížeč zablokoval čtečku. Odkaz otevře nákupní PDF v nové kartě a zachová hledání.", url);
        }
      } catch (err) {
        recordFrontendError(err);
        if (statusNode) statusNode.textContent = `Chyba otevření nákupního PDF: ${err}`;
      } finally {
        if (button) button.disabled = false;
        if (button) button.textContent = originalText || "Otevřít PDF";
      }
    }

    function openPurchaseForReading(purchaseId, button) {
      openPurchaseReaderWindow(purchaseId, documentSearchStatus, button);
    }

    async function printDocument(documentId) {
      if (!documentId) return;
      documentSearchStatus.textContent = "Připravuji kopii k tisku...";
      const prepared = await postJson("/api/documents/print/prepare", {document_id: documentId});
      if (!prepared.ok) {
        documentSearchStatus.textContent = prepared.message || "Příprava tisku selhala.";
        return;
      }
      const confirmation = `Potvrzuji, vytiskni print job ${prepared.print_job_id}.`;
      const shouldPrint = window.confirm(`Dokument je připraven k tisku.

Print job: ${prepared.print_job_id}

Odeslat na tiskárnu?`);
      if (!shouldPrint) {
        documentSearchStatus.textContent = "Tisk je připravený, ale nebyl odeslán na tiskárnu.";
        return;
      }
      documentSearchStatus.textContent = "Odesílám tisk na macOS tiskovou frontu...";
      const printed = await postJson("/api/documents/print/run", {
        print_job_id: prepared.print_job_id,
        confirmation_text: confirmation
      });
      documentSearchStatus.textContent = printed.message || "Tisk dokončen.";
    }

    async function archiveDocument(documentId) {
      if (!documentId) return;
      const confirmation = `Potvrzuji, archivuj dokument ${documentId}.`;
      const ok = window.confirm(`Přesunout dokument do archivu?

${documentId}

Soubor nebude trvale smazán.`);
      if (!ok) return;
      documentSearchStatus.textContent = "Archivuji dokument...";
      const result = await postJson("/api/documents/lifecycle", {
        document_id: documentId,
        target: "archive",
        confirmation_text: confirmation
      });
      documentSearchStatus.textContent = result.message || "Akce dokončena.";
      if (result.ok && documentSearchInput.value.trim().length >= 2) {
        await searchDocuments();
        await refresh();
      }
    }

    async function setDocumentReadingStatus(documentId, readingStatus, options = {}) {
      if (!documentId) return;
      const statusNode = options.statusNode || documentSearchStatus;
      if (statusNode) statusNode.textContent = "Ukládám stav čtení dokumentu...";
      const result = await postJson("/api/documents/reading-status", {
        document_id: documentId,
        reading_status: readingStatus
      });
      if (statusNode) statusNode.textContent = result.message || "Stav uložen.";
      if (result.ok) {
        await refresh();
        if (documentSearchInput.value.trim().length >= 2) {
          await searchDocuments();
        }
        if (typeof options.afterSave === "function") {
          await options.afterSave();
        }
      }
    }

    async function openScanDocu(options = {}) {
      const mode = options.mode === "review" ? "review" : "";
      const documentRef = String(options.documentRef || "");
      const scanDocuWindow = window.open(
        "about:blank",
        "SamanthaScanDocu",
        "popup=yes,width=1380,height=920,left=80,top=60"
      );
      const activeButton = options.button || scanDocuBtn;
      activeButton.disabled = true;
      showMessage(documentRef ? "Otevírám dokument ve ScanDocu..." : "Spouštím ScanDocu...");
      try {
        const res = await fetch("/api/scandocu/open", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({mode, document_ref: documentRef})
        });
        const data = await res.json();
        showMessage(data.message || data.error || "Hotovo.");
        if (data.ok && data.url) {
          const targetUrl = data.url;
          if (scanDocuWindow) {
            scanDocuWindow.location.href = targetUrl;
            scanDocuWindow.focus();
          } else {
            showMessage(`${data.message || "ScanDocu běží."} Prohlížeč zablokoval nové okno. Použij odkaz níže.`, targetUrl);
          }
        } else if (scanDocuWindow) {
          scanDocuWindow.close();
        }
        await refresh();
	      } catch (err) {
	        recordFrontendError(err);
	        if (scanDocuWindow) {
          scanDocuWindow.close();
        }
        showMessage(`Chyba: ${err}`);
      } finally {
        activeButton.disabled = false;
      }
    }

    createDocumentScanner(document, fetch, async scanId => {
      const response = await fetch("/api/scandocu/open", {method:"POST",
        headers:{"Content-Type":"application/json"}, body:JSON.stringify({})});
      const result = await response.json();
      if (!response.ok || !result.ok) throw new Error(result.message || "ScanDocu není dostupné.");
      const url = new URL(result.url, window.location.href);
      url.searchParams.set("scan_ref", scanId);
      window.location.assign(url.href);
    });

    function openScanDocuReview(item, button) {
      const documentRef = item.document_ref || "";
      if (!documentRef) return;
      return openScanDocu({mode: "review", documentRef, button});
    }

    async function openWebAppsModal() {
      webAppsModal.classList.remove("hidden");
      webAppsStatus.textContent = "Načítám aplikace...";
      webAppsList.innerHTML = "";
      try {
        const res = await fetch("/api/web-apps");
        const data = await res.json();
        renderWebApps(data.apps || []);
        webAppsStatus.textContent = data.apps && data.apps.length
          ? `${data.apps.length} aplikací k dispozici.`
          : "Žádná aplikace není v katalogu.";
      } catch (err) {
        recordFrontendError(err);
        webAppsStatus.textContent = `Chyba načtení aplikací: ${err}`;
      }
    }

    function closeWebAppsModal() {
      webAppsModal.classList.add("hidden");
      maybeReturnToJanicka("webApps");
    }

    function formatFamilyCalendarBirthDate(value) {
      const parts = String(value || "").split("-");
      if (parts.length !== 3) return "—";
      return `${Number(parts[2])}. ${Number(parts[1])}. ${parts[0]}`;
    }

    function formatFamilyCalendarNameDay(value) {
      const parts = String(value || "").split("-");
      if (parts.length !== 2) return "—";
      return `${Number(parts[1])}. ${Number(parts[0])}.`;
    }

    function familyCalendarNameDayValue() {
      const day = familyCalendarNameDayDayInput.value.trim();
      const month = familyCalendarNameDayMonthInput.value.trim();
      if (!day && !month) return "";
      if (!day || !month) throw new Error("U svátku doplň den i měsíc.");
      return `${String(Number(month)).padStart(2, "0")}-${String(Number(day)).padStart(2, "0")}`;
    }

    function familyCalendarEventTiming(event) {
      const days = Number(event.days_until || 0);
      if (days === 0) return "dnes";
      if (days === 1) return "zítra";
      if (days === 2) return "za 2 dny";
      return formatFamilyCalendarBirthDate(event.event_date);
    }

    function renderFamilyCalendarUpcoming(events) {
      const upcoming = Array.isArray(events) ? events : [];
      if (!upcoming.length) {
        familyCalendarUpcoming.innerHTML = '<div class="family-calendar-upcoming-title">Nejbližší události</div><div class="status-line">V příštích 30 dnech není žádná událost.</div>';
        return;
      }
      familyCalendarUpcoming.innerHTML = `
        <div class="family-calendar-upcoming-title">Nejbližší události</div>
        <div class="family-calendar-upcoming-list">
          ${upcoming.map((event) => {
            const relation = event.relation ? ` – ${event.relation}` : "";
            const age = event.event_type === "birthday" && event.age !== null ? `, ${event.age} let` : "";
            return `<span class="family-calendar-event"><strong>${escapeHtml(event.display_name || "")}${escapeHtml(relation)}</strong>: ${escapeHtml(event.event_label || "událost")} ${escapeHtml(familyCalendarEventTiming(event))}${escapeHtml(age)}</span>`;
          }).join("")}
        </div>`;
    }

    function renderFamilyCalendar(data) {
      currentFamilyCalendarPeople = Array.isArray(data.people) ? data.people : [];
      renderFamilyCalendarUpcoming(data.events || []);
      if (!currentFamilyCalendarPeople.length) {
        familyCalendarTableBody.innerHTML = '<tr><td colspan="6" class="family-calendar-empty">Zatím není uložená žádná osoba.</td></tr>';
        familyCalendarStatus.textContent = "Rodinný kalendář je prázdný.";
        return;
      }
      familyCalendarTableBody.innerHTML = currentFamilyCalendarPeople.map((person) => {
        const relation = person.relation ? `<div class="library-meta">${escapeHtml(person.relation)}</div>` : "";
        const age = person.age === null || person.age === undefined ? "—" : `${Number(person.age)} let`;
        return `
          <tr class="${person.active ? "" : "inactive"}">
            <td class="name">
              <strong>${escapeHtml(person.display_name || "")}</strong>${relation}
              <div class="family-calendar-person-actions"><button class="secondary" type="button" data-family-person-id="${escapeHtml(person.id || "")}">Upravit údaje</button></div>
            </td>
            <td>${escapeHtml(formatFamilyCalendarBirthDate(person.birth_date))}</td>
            <td>${escapeHtml(age)}</td>
            <td>${escapeHtml(formatFamilyCalendarNameDay(person.name_day))}</td>
            <td>${person.reminders_enabled ? "Ano" : "Ne"}</td>
            <td>${person.active ? "Aktivní" : "Skrytá"}</td>
          </tr>`;
      }).join("");
      const activeCount = Number((data.counts || {}).active_people || 0);
      familyCalendarStatus.textContent = `Uloženo ${currentFamilyCalendarPeople.length} osob, aktivních ${activeCount}.`;
    }

    function resetFamilyCalendarPreview() {
      familyCalendarPreviewForm.reset();
      familyCalendarPreviewResults.replaceChildren();
      familyCalendarPreviewStatus.textContent = "Aplikace adresy neukládá a po zavření okna je z formuláře vymaže.";
      familyCalendarPreviewBtn.disabled = false;
    }

    function renderFamilyCalendarPreviews(previews) {
      familyCalendarPreviewResults.replaceChildren();
      (Array.isArray(previews) ? previews : []).forEach((preview) => {
        const card = document.createElement("article");
        card.className = "family-calendar-preview-card";
        const subject = document.createElement("div");
        subject.className = "family-calendar-preview-subject";
        subject.textContent = String(preview.subject || "Náhled upozornění");
        const recipients = document.createElement("div");
        recipients.className = "family-calendar-preview-recipients";
        recipients.textContent = `Příjemci: ${(Array.isArray(preview.recipients) ? preview.recipients : []).join(" • ")}`;
        const body = document.createElement("pre");
        body.className = "family-calendar-preview-body";
        body.textContent = String(preview.body || "");
        card.append(subject, recipients, body);
        familyCalendarPreviewResults.append(card);
      });
    }

    async function loadFamilyCalendarNotificationPreview(event) {
      event.preventDefault();
      familyCalendarPreviewBtn.disabled = true;
      familyCalendarPreviewStatus.textContent = "Sestavuji read-only náhled…";
      familyCalendarPreviewResults.replaceChildren();
      try {
        const data = await postJson("/api/family-calendar/notification-preview", {
          recipients: [
            familyCalendarRecipientOne.value.trim(),
            familyCalendarRecipientTwo.value.trim(),
          ],
        });
        if (!data.ok) {
          familyCalendarPreviewStatus.textContent = data.message || "Náhled upozornění se nepodařilo sestavit.";
          return;
        }
        renderFamilyCalendarPreviews(data.previews || []);
        familyCalendarPreviewStatus.textContent = data.message || "Náhled byl sestaven bez odeslání.";
      } catch (err) {
        recordFrontendError(err);
        familyCalendarPreviewStatus.textContent = `Chyba sestavení náhledu: ${err}`;
      } finally {
        familyCalendarPreviewBtn.disabled = false;
      }
    }

    function markFamilyCalendarDirty() {
      familyCalendarEditorDirty = true;
      familyCalendarFormStatus.textContent = "Formulář obsahuje neuložené změny.";
    }

    function confirmFamilyCalendarDiscard() {
      if (!familyCalendarEditorDirty) return true;
      return window.confirm("Formulář rodinného kalendáře obsahuje neuložené změny. Chceš je zahodit?");
    }

    function resetFamilyCalendarForm({focus = false} = {}) {
      familyCalendarForm.reset();
      familyCalendarPersonId.value = "";
      familyCalendarRemindersInput.checked = true;
      familyCalendarActiveInput.checked = true;
      familyCalendarFormTitle.textContent = "Přidat osobu";
      familyCalendarSaveBtn.textContent = "Uložit osobu";
      familyCalendarFormStatus.textContent = "Doplň alespoň datum narození nebo datum svátku.";
      familyCalendarEditorDirty = false;
      if (focus) familyCalendarNameInput.focus();
    }

    async function loadFamilyCalendar() {
      familyCalendarStatus.textContent = "Načítám rodinný kalendář…";
      try {
        const data = await fetchJson("/api/family-calendar/status");
        if (!data.ok) {
          familyCalendarStatus.textContent = data.message || "Rodinný kalendář se nepodařilo načíst.";
          familyCalendarTableBody.innerHTML = "";
          renderFamilyCalendarUpcoming([]);
          return false;
        }
        if (Number((data.counts || {}).people || 0) === 0) {
          familyCalendarStatus.textContent = "Předvyplňuji základní seznam osob a svátků…";
          const prefill = await postJson("/api/family-calendar/prefill", {});
          if (!prefill.ok) {
            renderFamilyCalendar(data);
            familyCalendarStatus.textContent = prefill.message || "Předvyplnění rodinného kalendáře selhalo.";
            return false;
          }
          renderFamilyCalendar(prefill.status || {});
          familyCalendarStatus.textContent = prefill.message || "Rodinný kalendář byl předvyplněn.";
          return true;
        }
        renderFamilyCalendar(data);
        return true;
      } catch (err) {
        recordFrontendError(err);
        familyCalendarStatus.textContent = `Chyba načtení rodinného kalendáře: ${err}`;
        familyCalendarTableBody.innerHTML = "";
        renderFamilyCalendarUpcoming([]);
        return false;
      }
    }

    function openScheduledTasks() {
      document.getElementById("servicePanel").open = true;
      document.getElementById("serviceOperationsPanel").open = true;
      const panel = document.getElementById("scheduledTaskPanel");
      panel.scrollIntoView({block: "start"});
      panel.focus();
    }

    function isVerifiedScheduledTaskReport(report) {
      return Boolean(report && report.ok === true && report.read_only === true
        && report.transport_called === false && report.writes_performed === false
        && Number.isFinite(Date.parse(report.checked_at)));
    }

    function renderScheduledTasks(report) {
      const verified = isVerifiedScheduledTaskReport(report);
      if (verified && Date.parse(report.checked_at) < scheduledTaskObservedAt) return;
      if (verified) scheduledTaskObservedAt = Date.parse(report.checked_at);
      const active = verified ? Number(report.active_problem_count || 0) : 0;
      const level = !verified ? "unknown" : active ? "bad" : "ok";
      const message = verified ? report.message : "Výsledek rodinných SMS se nepodařilo ověřit.";
      const formatTime = (value) => value && Number.isFinite(Date.parse(value))
        ? new Date(value).toLocaleString("cs-CZ") : "chybí doklad";
      scheduledTaskAlert.classList.toggle("hidden", verified && !active);
      scheduledTaskAlertTitle.textContent = message;
      scheduledTaskStatus.textContent = `${message}${verified ? ` Ověřeno: ${formatTime(report.checked_at)}. Dnes odesláno ${report.today_sent_count || 0}/${report.today_expected_count || 0}, doručeno ${report.today_delivered_count || 0}, uzavřeno bez potvrzeného doručení ${report.today_closed_count || 0}.` : ""}`;
      scheduledTaskResults.replaceChildren();
      scheduledTaskArchiveResults.replaceChildren();
      scheduledTaskArchiveCount.textContent = verified ? `(${report.archive_count || 0})` : "";
      if (verified) {
        const summary = document.createElement("p");
        summary.textContent = `Dnešní plán: ${report.expected_at ? formatTime(report.expected_at) : "dnes není splatná SMS"}. Poslední pokus: ${formatTime(report.last_attempt_at)}.`;
        scheduledTaskResults.appendChild(summary);
        const appendIssue = (target, issue) => {
          const row = document.createElement("div");
          row.className = "dashboard-row";
          const text = document.createElement("span");
          text.textContent = `${issue.historical ? "Archiv" : issue.state === "sent" ? "Odesláno · doručení lze prověřit" : "Vyžaduje kontrolu"} · plán ${formatTime(issue.expected_at)} · poslední pokus ${formatTime(issue.last_attempt_at)} · pokusů ${issue.attempt_count || 0}. ${issue.reason || ""}`;
          row.appendChild(text);
          const labels = {verify: "Prověřit výsledek", close: "Uzavřít bez dalšího odesílání", reopen: "Vrátit k prověření"};
          (Array.isArray(issue.actions) ? issue.actions : []).filter((action) => labels[action]).forEach((action) => {
            const button = document.createElement("button");
            button.type = "button"; button.className = "secondary"; button.textContent = labels[action];
            button.disabled = scheduledTaskActionBusy;
            button.addEventListener("click", () => reviewScheduledSMS(issue, action));
            row.appendChild(button);
          });
          target.appendChild(row);
        };
        (Array.isArray(report.issues) ? report.issues : []).forEach((issue) => appendIssue(scheduledTaskResults, issue));
        (Array.isArray(report.pending_verifications) ? report.pending_verifications : []).forEach((issue) => appendIssue(scheduledTaskResults, issue));
        (Array.isArray(report.archive) ? report.archive : []).forEach((issue) => appendIssue(scheduledTaskArchiveResults, issue));
        if (!report.archive_count) {
          const empty = document.createElement("p");
          empty.textContent = "Archiv je prázdný.";
          scheduledTaskArchiveResults.appendChild(empty);
        }
        if (report.issues_truncated) {
          const note = document.createElement("p");
          note.textContent = "Zobrazeno nejvýše 30 problémů; souhrn zahrnuje všechny.";
          scheduledTaskResults.appendChild(note);
        }
        if (report.archive_truncated) {
          const note = document.createElement("p");
          note.textContent = "Zobrazeno 30 posledních archivních záznamů; souhrn zahrnuje všechny. Původní evidence je zachovaná.";
          scheduledTaskArchiveResults.appendChild(note);
        }
      } else {
        scheduledTaskArchiveResults.textContent = "Archiv se nepodařilo ověřit.";
      }
      setDashboardStatusSignal("scheduledTasks", level, message);
    }

    async function reviewScheduledSMS(issue, action) {
      if (scheduledTaskActionBusy) return;
      if (action === "close" && !window.confirm("Uzavřít toto upozornění bez dalšího odesílání? Pokud je výsledek nejistý, uzavření nepotvrdí doručení. Zpráva se už automaticky znovu neodešle.")) return;
      scheduledTaskActionBusy = true;
      document.getElementById("scheduledTaskPanel").querySelectorAll("button").forEach((button) => { button.disabled = true; });
      scheduledTaskActionStatus.textContent = action === "verify" ? "Ověřuji pouze původní zprávu…" : "Ukládám rozhodnutí…";
      try {
        const data = await postJson("/api/family-calendar/sms-review", {
          action, incident_ref: issue.incident_ref, fingerprint: issue.fingerprint, confirmed: true
        });
        scheduledTaskActionStatus.textContent = data.message || "Výsledek požadavku se nepodařilo ověřit. Obnov stav.";
        if (data.sms_monitor) renderScheduledTasks(data.sms_monitor);
        await refreshDecisionCockpit();
      } catch (_err) {
        scheduledTaskActionStatus.textContent = "Výsledek požadavku není ověřený. Obnov stav; požadavek automaticky neopakuji.";
      } finally {
        scheduledTaskActionBusy = false;
        document.getElementById("scheduledTaskPanel").querySelectorAll("button").forEach((button) => { button.disabled = false; });
      }
    }

    document.getElementById("scheduledTaskAlertBtn").addEventListener("click", openScheduledTasks);
    document.getElementById("scheduledTaskRefreshBtn").addEventListener("click", () => refresh({silent: true, includeSecondary: false}));

    async function refreshFamilyCalendarDeliveryStatus() {
      const request = ++familyCalendarDeliveryRequest;
      familyCalendarDeliveryStatus.textContent = "Ověřuji stav automatického e-mailového odesílání…";
      try {
        const data = await fetchJsonWithTimeout("/api/family-calendar/delivery-status", 15000);
        if (request !== familyCalendarDeliveryRequest) return;
        const known = ["active", "disabled", "dry_run", "attention"].includes(data.state);
        if (!Number.isFinite(Date.parse(data.checked_at))) {
          throw new Error("Neověřený stav automatického odesílání");
        }
        const emailText=data.ok===true&&known&&data.message?data.message:"Stav automatického e-mailového odesílání se nepodařilo ověřit.";
        const sms=data.sms||{},smsText=sms.status==='active'?'Osobní SMS: zapnuté, v den události od 9:00.':sms.status==='disabled'?'Osobní SMS: připravené, zatím vypnuté.':sms.status==='not_configured'?'Osobní SMS nejsou nastavené.':'Stav osobních SMS není ověřený.';
        const smsMonitorVerified=isVerifiedScheduledTaskReport(data.sms_monitor);
        const smsAttention=smsMonitorVerified
          ? (data.sms_monitor.active_problem_count>0?' Některé SMS vyžadují kontrolu původního výsledku.':'')
          : ' Výsledky osobních SMS se nepodařilo ověřit.';
        const nextCheckText = data.next_check?.read_only === true && typeof data.next_check.message === "string"
          ? data.next_check.message : "Čas další kontroly e-mailů není ověřený.";
        familyCalendarDeliveryStatus.textContent = `${emailText} ${nextCheckText} ${smsText}${smsAttention} Ověřeno: ${new Date(data.checked_at).toLocaleString("cs-CZ")}.`;
        if (data.sms_monitor) {
          renderScheduledTasks(data.sms_monitor);
          if (smsMonitorVerified) familyCalendarDeliveryStatus.textContent += ` ${data.sms_monitor.message}`;
        }
      } catch (_err) {
        if (request !== familyCalendarDeliveryRequest) return;
        familyCalendarDeliveryStatus.textContent = "Stav automatického e-mailového odesílání se nepodařilo ověřit. Zkus kalendář znovu otevřít.";
      }
    }

    async function openFamilyCalendarModal() {
      familyCalendarBirthDateInput.max = new Date().toISOString().slice(0, 10);
      familyCalendarModal.classList.remove("hidden");
      await Promise.all([loadFamilyCalendar(), refreshFamilyCalendarDeliveryStatus()]);
    }

    function closeFamilyCalendarModal() {
      familyCalendarModal.classList.add("hidden");
      familyCalendarDeliveryRequest += 1;
      familyCalendarDeliveryStatus.textContent = "Stav automatického odesílání se ověří po otevření kalendáře.";
      return true;
    }

    function editFamilyCalendarPerson(personId) {
      if (!confirmFamilyCalendarDiscard()) return;
      const person = currentFamilyCalendarPeople.find((item) => item.id === personId);
      if (!person) {
        familyCalendarFormStatus.textContent = "Vybraná osoba už není v načteném přehledu.";
        return;
      }
      const nameDayParts = String(person.name_day || "").split("-");
      familyCalendarPersonId.value = person.id || "";
      familyCalendarNameInput.value = person.display_name || "";
      familyCalendarRelationInput.value = person.relation || "";
      familyCalendarBirthDateInput.value = person.birth_date || "";
      familyCalendarNameDayMonthInput.value = nameDayParts.length === 2 ? Number(nameDayParts[0]) : "";
      familyCalendarNameDayDayInput.value = nameDayParts.length === 2 ? Number(nameDayParts[1]) : "";
      familyCalendarRemindersInput.checked = Boolean(person.reminders_enabled);
      familyCalendarActiveInput.checked = Boolean(person.active);
      familyCalendarFormTitle.textContent = "Upravit osobu";
      familyCalendarSaveBtn.textContent = "Uložit úpravy";
      familyCalendarFormStatus.textContent = "Uprav údaje a změny ulož.";
      familyCalendarEditorDirty = false;
      familyCalendarForm.scrollIntoView({behavior: "smooth", block: "start"});
      familyCalendarNameInput.focus();
    }

    async function saveFamilyCalendarPerson(event) {
      event.preventDefault();
      const displayName = familyCalendarNameInput.value.trim();
      let nameDay = "";
      if (!displayName) {
        familyCalendarFormStatus.textContent = "Doplň jméno nebo oslovení.";
        familyCalendarNameInput.focus();
        return;
      }
      try {
        nameDay = familyCalendarNameDayValue();
      } catch (err) {
        familyCalendarFormStatus.textContent = String(err.message || err);
        return;
      }
      if (!familyCalendarBirthDateInput.value && !nameDay) {
        familyCalendarFormStatus.textContent = "Doplň datum narození nebo datum svátku.";
        return;
      }
      familyCalendarSaveBtn.disabled = true;
      familyCalendarFormStatus.textContent = "Ukládám osobu…";
      try {
        const data = await postJson("/api/family-calendar/save", {
          person_id: familyCalendarPersonId.value,
          display_name: displayName,
          relation: familyCalendarRelationInput.value.trim(),
          birth_date: familyCalendarBirthDateInput.value,
          name_day: nameDay,
          reminders_enabled: familyCalendarRemindersInput.checked,
          active: familyCalendarActiveInput.checked,
        });
        if (!data.ok) {
          familyCalendarFormStatus.textContent = data.message || "Osobu se nepodařilo uložit.";
          return;
        }
        familyCalendarEditorDirty = false;
        resetFamilyCalendarForm();
        resetFamilyCalendarPreview();
        renderFamilyCalendar(data.status || {});
        familyCalendarFormStatus.textContent = data.message || "Osoba byla uložena.";
      } catch (err) {
        recordFrontendError(err);
        familyCalendarFormStatus.textContent = `Chyba uložení osoby: ${err}`;
      } finally {
        familyCalendarSaveBtn.disabled = false;
      }
    }

    const librarianPanel = document.getElementById("libraryLibrarianPanel");
    const librarianFrame = document.getElementById("libraryLibrarianFrame");
    librarianPanel?.addEventListener("toggle", () => {
      if (librarianPanel.open && !libraryModal.classList.contains("hidden")) {
        if (!librarianFrame.hasAttribute("src")) librarianFrame.src = "/samantha/librarian/";
        if (librarianFrame.getBoundingClientRect().bottom > window.innerHeight) {
          librarianPanel.scrollIntoView({block:"start"});
        }
      } else {
        librarianFrame.removeAttribute("src");
      }
    });

    const backToLibrarian = document.getElementById("backToLibrarian");
    window.addEventListener("message", async event => {
      if (event.origin !== window.location.origin || !librarianFrame ||
          event.source !== librarianFrame.contentWindow || !librarianPanel?.open ||
          libraryModal.classList.contains("hidden") || event.data?.kind !== "librarian-detail") return;
      const id = event.data.id;
      if (typeof id !== "string" || !/^[a-zA-Z0-9][a-zA-Z0-9_-]{0,180}$/.test(id)) return;
      if (currentLibraryCategory !== "books" && !await loadLibraryCategory("books")) return;
      if (!librarianPanel.open || libraryModal.classList.contains("hidden")) return;
      await loadLibraryItem(id);
      if (currentLibrarySelectedId !== id || !librarianPanel.open || libraryModal.classList.contains("hidden")) return;
      backToLibrarian.classList.remove("hidden");
      backToLibrarian.focus({preventScroll:true});
      libraryReader.scrollIntoView({block:"start"});
    });
    backToLibrarian?.addEventListener("click", () => {
      if (!librarianPanel.open) librarianPanel.open = true;
      librarianFrame.focus({preventScroll:true});
      librarianPanel.scrollIntoView({block:"start"});
    });
    librarianPanel?.addEventListener("toggle", () => {
      if (!librarianPanel.open) backToLibrarian?.classList.add("hidden");
    });

    let libraryOpened = false;
    async function openLibraryModal() {
      libraryModal.classList.remove("hidden");
      // Reopening the same tab must retain the selected item, editor, filters and attachments.
      if (libraryOpened) return;
      libraryOpened = true;
      await loadLibraryBookOptions();
      await loadLibraryCategory(currentLibraryCategory);
    }

    function closeLibraryModal() {
      closeLibraryAttachmentViewer();
      libraryModal.classList.add("hidden");
      if (librarianPanel) librarianPanel.open = false;
      librarianFrame?.removeAttribute("src");
      return true;
    }

    function setLibraryAddMode(mode) {
      if (window.SamanthaBookQuickUI) window.SamanthaBookQuickUI.close();
      const showUrl = mode === "url";
      const showText = mode === "text";
      const showBook = mode === "book";
      libraryArchivePanel.classList.toggle("hidden", !showUrl);
      libraryTextPanel.classList.toggle("hidden", !showText);
      libraryBookPanel.classList.toggle("hidden", !showBook);
      libraryAddUrlBtn.classList.toggle("active", showUrl);
      libraryAddTextBtn.classList.toggle("active", showText);
      libraryAddBookBtn.classList.toggle("active", showBook);
      libraryAddUrlBtn.setAttribute("aria-expanded", showUrl ? "true" : "false");
      libraryAddTextBtn.setAttribute("aria-expanded", showText ? "true" : "false");
      libraryAddBookBtn.setAttribute("aria-expanded", showBook ? "true" : "false");
      if (!showBook) {
        clearLibraryBookIsbnPhoto();
        clearLibraryBookCatalogComparison("create");
      }
    }

    function toggleLibraryAddMode(mode) {
      const panel = mode === "url"
        ? libraryArchivePanel
        : (mode === "book" ? libraryBookPanel : libraryTextPanel);
      const willOpen = panel.classList.contains("hidden");
      if (willOpen) syncLibraryCreateCategories(currentLibraryCategory);
      setLibraryAddMode(willOpen ? mode : "");
      if (!willOpen) return;
      window.setTimeout(() => {
        (mode === "url"
          ? libraryArchiveUrlInput
          : (mode === "book" ? libraryBookTitleInput : libraryTextTitleInput)).focus();
      }, 0);
    }

    function syncLibraryCreateCategories(category) {
      const allowed = new Set(["recipes", "science", "health_info", "ai_tools", "travel_places", "other"]);
      if (!allowed.has(category)) return;
      libraryArchiveCategory.value = category;
      libraryTextCategory.value = category;
    }

    function syncLibraryBookAddAvailability(category, readState) {
      const available = category === "books" && !readState;
      if (window.SamanthaBookQuickUI) window.SamanthaBookQuickUI.setAvailable(available);
      if (!available && !libraryBookPanel.classList.contains("hidden")) {
        setLibraryAddMode("");
      }
      if (!available) clearLibraryBookOcrPhotos();
      libraryAddBookBtn.classList.toggle("hidden", !available);
      libraryAddBookBtn.disabled = !available;
    }

    function renderLibraryBookLocationOptions(select, values) {
      const selected = select.value;
      select.replaceChildren();
      const empty = document.createElement("option");
      empty.value = "";
      empty.textContent = "Vyber umístění";
      select.append(empty);
      values.forEach((value) => {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = value;
        select.append(option);
      });
      if (selected && !values.some((value) => value.toLocaleLowerCase("cs") === selected.toLocaleLowerCase("cs"))) {
        const existing = document.createElement("option");
        existing.value = selected;
        existing.textContent = selected;
        select.append(existing);
      }
      select.value = selected;
    }

    function setLibraryBookLocationValue(select, value) {
      const cleanValue = String(value || "");
      if (cleanValue && !Array.from(select.options).some((option) => option.value === cleanValue)) {
        const option = document.createElement("option");
        option.value = cleanValue;
        option.textContent = cleanValue;
        select.append(option);
      }
      select.value = cleanValue;
    }

    function renderLibraryBookOptions(options) {
      if (Array.isArray(options.groups)) {
        LibraryBookFacets.setGroupOptions(options.groups);
        Object.keys(bookClassifications).forEach(target => showBookClassification(target, bookClassifications[target]));
        if (window.SamanthaBookQuickUI) window.SamanthaBookQuickUI.refreshGroups();
      }
      libraryBookOptions = {locations: Array.isArray(options.locations) ? options.locations.map(String) : libraryBookOptions.locations};
      if (window.SamanthaBookQuickUI) window.SamanthaBookQuickUI.setLocations(libraryBookOptions.locations);
      renderLibraryBookLocationOptions(libraryBookLocationInput, libraryBookOptions.locations);
      renderLibraryBookLocationOptions(libraryEditBookLocationInput, libraryBookOptions.locations);
    }

    async function loadLibraryBookOptions() {
      try {
        const data = await fetchJson("/api/library/book/options");
        renderLibraryBookOptions(data.options || libraryBookOptions);
        libraryBookOptionsStatus.textContent = data.ok ? "Umístění můžeš doplnit později. Obor vyber z nabídky." : data.message || "Seznam umístění není dostupný.";
        return Boolean(data.ok);
      } catch (err) {
        recordFrontendError(err); renderLibraryBookOptions(libraryBookOptions);
        libraryBookOptionsStatus.textContent = "Seznam umístění se nepodařilo načíst."; return false;
      }
    }

    async function addLibraryBookOption(kind) {
      if (kind !== "location") return;
      const value = libraryBookNewLocationInput.value.trim();
      if (!value) { libraryBookOptionsStatus.textContent = "Napiš nové umístění."; return; }
      libraryBookAddLocationBtn.disabled = true;
      try {
        const data = await postJson("/api/library/book/options", {kind, value});
        if (!data.ok) { libraryBookOptionsStatus.textContent = data.message; return; }
        renderLibraryBookOptions(data.options); libraryBookLocationInput.value = data.value || value;
        libraryBookNewLocationInput.value = ""; libraryBookOptionsStatus.textContent = "Umístění je přidané.";
      } catch (err) { recordFrontendError(err); libraryBookOptionsStatus.textContent = "Umístění se nepodařilo přidat."; }
      finally { libraryBookAddLocationBtn.disabled = false; }
    }

    function resetLibraryExportState(message) {
      currentLibraryExport = null;
      libraryExportPrepareBtn.disabled = !currentLibrarySelectedId;
      libraryExportSendBtn.disabled = true;
      libraryExportStatus.textContent = message || "Export PDF se připraví lokálně a odešle až po potvrzení.";
    }

    function updateLibraryReadStateButtons(item) {
      currentLibrarySelectedItem = item || null;
      const selected = Boolean(currentLibrarySelectedId);
      const state = selected && item ? String(item.read_state || "normal") : "normal";
      libraryToReadBtn.disabled = !selected || state === "to_read";
      libraryDoneBtn.disabled = !selected || state === "done";
      libraryClearReadStateBtn.disabled = !selected || state === "normal";
      currentLibrarySourceUrl = selected && item ? librarySourceUrl(item) : "";
      libraryOpenSourceBtn.disabled = !currentLibrarySourceUrl;
      libraryEditBtn.disabled = !selected;
      setLibraryAttachmentControlsDisabled(!selected);
    }

    function setLibraryAttachmentControlsDisabled(disabled) {
      [
        libraryAttachmentFileInput,
        libraryAttachmentLabelInput,
        libraryAttachmentTagsInput,
        libraryAttachmentNoteInput,
        libraryAttachmentSaveBtn,
      ].forEach((field) => {
        field.disabled = disabled;
      });
    }

    function librarySourceUrl(item) {
      const url = String((item && (item.canonical_url || item.source_url)) || "").trim();
      if (!url) return "";
      try {
        const parsed = new URL(url);
        return parsed.protocol === "http:" || parsed.protocol === "https:" ? parsed.href : "";
      } catch (_err) {
        return "";
      }
    }

    function markLibraryEditorDirty() {
      if (libraryEditPanel.classList.contains("hidden")) return;
      libraryEditorDirty = true;
      libraryEditStatus.textContent = "Máš neuložené úpravy článku.";
    }

    function setLibraryEditorFieldsDisabled(disabled) {
      [
        libraryEditTitleInput,
        libraryEditCategoryInput,
        libraryEditBookAuthorInput,
        libraryEditBookPublicationYearInput,
        libraryEditBookLocationInput,
        libraryEditBookIsbnInput,
        libraryEditBookIsbnPhotoInput,
        libraryEditBookIsbnPhotoReadBtn,
        libraryEditBookIsbnLookupBtn,
        libraryEditBookCatalogKeepBtn,
        libraryEditBookCatalogReplaceBtn,
        libraryEditTagsInput,
        libraryEditSourceInput,
        libraryEditSourceNoteInput,
        libraryEditTextInput,
        bookSubjectInputs.edit,
        bookGroupInputs.edit,
      ].forEach((field) => {
        field.disabled = disabled;
      });
    }

    function syncLibraryEditBookFields(category) {
      const isBook = String(category || "") === "books";
      libraryEditBookFields.classList.toggle("hidden", !isBook);
      libraryEditTagsInput.closest(".library-field").classList.toggle("hidden", isBook);
      libraryEditBookAuthorInput.required = isBook;
      libraryEditBookLocationInput.required = isBook;
    }

    function resetLibraryEditBookIsbnTools() {
      libraryEditBookIsbnPhotoInput.value = "";
      libraryEditBookIsbnPhotoReadBtn.disabled = false;
      libraryEditBookIsbnLookupBtn.disabled = false;
      libraryEditBookIsbnPhotoStatus.textContent = "Vyfoť stránku s ISBN nebo čárovým kódem; fotografie se ke kartě nepřipojí.";
      libraryEditBookIsbnLookupStatus.textContent = "Výsledek pouze předvyplní tuto editaci. Karta se změní až po stisku Uložit úpravy.";
      clearLibraryBookIsbnLookupResult(libraryEditBookIsbnSourceLink);
      clearLibraryBookCatalogComparison("edit");
    }

    function confirmLibraryEditorDiscard() {
      if (libraryEditPanel.classList.contains("hidden") || !libraryEditorDirty) return true;
      return window.confirm("Máš neuložené úpravy článku. Chceš je zahodit?");
    }

    function closeLibraryEditor(force = false) {
      if (!force && !confirmLibraryEditorDiscard()) return false;
      libraryEditPanel.classList.add("hidden");
      libraryTravel.editing(false);
      libraryEditorDirty = false;
      setLibraryEditorFieldsDisabled(false);
      libraryEditSaveBtn.disabled = false;
      resetLibraryEditBookIsbnTools();
      libraryEditStatus.textContent = "Úpravy se uloží pouze do této soukromé karty.";
      syncLibraryEditBookFields("");
      return true;
    }

    async function openLibraryEditor() {
      const articleId = currentLibrarySelectedId;
      const request = libraryItemRequest;
      if (!articleId) {
        libraryStatus.textContent = "Nejdřív vyber položku v knihovně.";
        return;
      }
      if (!libraryEditPanel.classList.contains("hidden")) {
        libraryEditTitleInput.focus();
        return;
      }
      libraryEditBtn.disabled = true;
      libraryEditSaveBtn.disabled = true;
      setLibraryEditorFieldsDisabled(true);
      libraryEditStatus.textContent = "Načítám celý text k bezpečné editaci...";
      libraryEditPanel.classList.remove("hidden");
      libraryTravel.editing(true);
      try {
        const data = await fetchJson(`/api/library/item?id=${encodeURIComponent(articleId)}&full=1`);
        if (request !== libraryItemRequest || currentLibrarySelectedId !== articleId) return;
        if (!data.ok) {
          libraryEditStatus.textContent = data.message || "Článek nelze načíst k editaci.";
          return;
        }
        const item = data.item || {};
        currentLibrarySelectedItem = item;
        currentLibrarySelectedText = data.text || "";
        libraryEditTitleInput.value = item.title || item.one_line_title || "";
        libraryEditCategoryInput.value = item.category || "other";
        libraryEditBookAuthorInput.value = item.book_author || "";
        libraryEditBookPublicationYearInput.value = item.book_publication_year || "";
        setLibraryBookLocationValue(libraryEditBookLocationInput, item.book_location || "");
        libraryEditBookIsbnInput.value = item.book_isbn || "";
        resetLibraryEditBookIsbnTools();
        showBookClassification("edit", item.book_classification, item);
        syncLibraryEditBookFields(item.category || "other");
        libraryEditTagsInput.value = Array.isArray(item.tags) ? item.tags.join(", ") : "";
        libraryEditSourceInput.value = item.source_label || "";
        libraryEditSourceNoteInput.value = item.source_note || "";
        libraryEditTextInput.value = currentLibrarySelectedText;
        libraryEditorDirty = false;
        setLibraryEditorFieldsDisabled(false);
        libraryEditSaveBtn.disabled = false;
        libraryEditStatus.textContent = "Můžeš upravit text i údaje a spravovat fotografie této karty.";
        libraryEditTitleInput.focus();
      } catch (err) {
        if (request !== libraryItemRequest || currentLibrarySelectedId !== articleId) return;
        recordFrontendError(err);
        libraryEditStatus.textContent = `Chyba načtení editace: ${err}`;
      } finally {
        if (request === libraryItemRequest && currentLibrarySelectedId === articleId) libraryEditBtn.disabled = false;
      }
    }

    async function saveLibraryEdits() {
      const articleId = currentLibrarySelectedId;
      const title = libraryEditTitleInput.value.trim();
      const text = libraryEditTextInput.value.trim();
      const isBook = libraryEditCategoryInput.value === "books";
      const basicBook = isBook && currentLibrarySelectedItem && currentLibrarySelectedItem.book_record_state === "basic";
      const bookAuthor = libraryEditBookAuthorInput.value.trim();
      const bookPublicationYear = libraryEditBookPublicationYearInput.value.trim();
      const bookLocation = libraryEditBookLocationInput.value.trim();
      const bookIsbn = libraryEditBookIsbnInput.value.trim();
      if (!articleId) {
        libraryEditStatus.textContent = "Nejdřív vyber položku v knihovně.";
        return;
      }
      if (!title || (!text && !basicBook)) {
        libraryEditStatus.textContent = "Název ani text článku nesmí být prázdný.";
        (!title ? libraryEditTitleInput : libraryEditTextInput).focus();
        return;
      }
      if (isBook && !basicBook && (!bookAuthor || !bookLocation)) {
        libraryEditStatus.textContent = "U knihy vyplň autora i umístění.";
        (!bookAuthor ? libraryEditBookAuthorInput : libraryEditBookLocationInput).focus();
        return;
      }
      libraryEditSaveBtn.disabled = true;
      setLibraryEditorFieldsDisabled(true);
      libraryEditStatus.textContent = "Ukládám úpravy článku...";
      try {
        const data = await postJson("/api/library/update", {
          article_id: articleId,
          title,
          text,
          category: libraryEditCategoryInput.value || "other",
          tags: isBook ? (currentLibrarySelectedItem.tags || []).filter(value => ["obalka", "ma-obrazek"].includes(value)) : libraryEditTagsInput.value.trim(),
          source_label: libraryEditSourceInput.value.trim(),
          source_note: libraryEditSourceNoteInput.value.trim(),
          book_author: bookAuthor,
          book_publication_year: bookPublicationYear,
          book_location: bookLocation,
          book_isbn: bookIsbn,
          ...bookClassificationPayload("edit", bookIsbn)
        });
        if (!data.ok) {
          libraryEditStatus.textContent = data.message || "Úpravy článku se nepodařilo uložit.";
          return;
        }
        const item = data.item || {};
        const targetCategory = item.category || currentLibraryCategory || "other";
        closeLibraryEditor(true);
        await reloadLibraryAfterChange(targetCategory, "");
        if (item.id) await loadLibraryItem(item.id);
        libraryStatus.textContent = data.message || "Úpravy článku byly uloženy.";
      } catch (err) {
        recordFrontendError(err);
        libraryEditStatus.textContent = `Chyba uložení úprav: ${err}`;
      } finally {
        setLibraryEditorFieldsDisabled(false);
        libraryEditSaveBtn.disabled = false;
      }
    }

    function openSelectedLibrarySource() {
      if (!currentLibrarySourceUrl) {
        libraryStatus.textContent = "Vybraná položka nemá původní webovou URL.";
        return;
      }
      const opened = window.open(currentLibrarySourceUrl, "_blank", "noopener");
      if (!opened) {
        libraryStatus.textContent = `Prohlížeč zablokoval nové okno. Otevři ručně: ${currentLibrarySourceUrl}`;
        return;
      }
      libraryStatus.textContent = "Otevírám původní článek na webu.";
    }

    function libraryBookAlphabetical(items) {
      return [...items].sort((left, right) => {
        const titleOrder = String(left.one_line_title || left.title || "").localeCompare(
          String(right.one_line_title || right.title || ""),
          "cs",
          {sensitivity: "base"},
        );
        if (titleOrder) return titleOrder;
        return String(left.book_author || "").localeCompare(String(right.book_author || ""), "cs", {sensitivity: "base"});
      });
    }

    function bookFacetSelections() {
      return Object.fromEntries(Object.entries(bookFacetSelects).map(([key, select]) => [key,
        Array.from(select.selectedOptions).map(option => option.value).filter(Boolean)]));
    }

    function refreshLibraryBookOverviewFilters() {
      const selections = bookFacetSelections();
      const allLabels = {author: "Všichni autoři", location: "Všechna umístění"};
      Object.entries(bookFacetSelects).forEach(([key, select]) => {
        const entries = LibraryBookFacets.facets(currentLibraryBookOverviewItems, selections, key);
        if (key === "groups") entries.sort((a, b) => LibraryBookFacets.groupLabel(a.value, currentLibraryBookOverviewItems)
          .localeCompare(LibraryBookFacets.groupLabel(b.value, currentLibraryBookOverviewItems), "cs"));
        select.replaceChildren();
        if (!select.multiple) {
          const option = document.createElement("option"); option.value = ""; option.textContent = allLabels[key]; select.append(option);
        }
        entries.forEach(({value, count}) => {
          const option = document.createElement("option"); option.value = value;
          option.textContent = `${value === LibraryBookFacets.MISSING ? "Bez zařazení" : key === "groups" ? LibraryBookFacets.groupLabel(value, currentLibraryBookOverviewItems) : value} (${count})`;
          option.selected = (selections[key] || []).includes(value); select.append(option);
        });
        if (!select.multiple && !(selections[key] || []).length) select.value = "";
      });
    }

    function filteredLibraryBookOverviewItems() {
      const selections = bookFacetSelections();
      return libraryBookAlphabetical(currentLibraryBookOverviewItems.filter(item => LibraryBookFacets.matches(item, selections)));
    }

    function renderLibraryBookGrouped(items, view) {
      const groups = new Map();
      items.forEach((item) => {
        let keys = [];
        if (view === "category") {
          const selected = bookFacetSelections().subjects;
          keys = LibraryBookFacets.values(item, "subjects").filter(value => !selected.length || selected.includes(value)).map(value => value === LibraryBookFacets.MISSING ? "Bez zařazení" : value);
        } else if (view === "group") {
          const selected = bookFacetSelections().groups;
          keys = LibraryBookFacets.values(item, "groups", bookFacetSelections().subjects).filter(value => !selected.length || selected.includes(value))
            .map(value => value === LibraryBookFacets.MISSING ? "Bez skupiny" : value);
        } else if (view === "author") {
          keys = [String(item.book_author || "").trim() || "Autor neuveden"];
        } else {
          keys = [String(item.book_location || "").trim() || "Umístění neuvedeno"];
        }
        keys.forEach((key) => {
          if (!groups.has(key)) groups.set(key, []);
          groups.get(key).push(item);
        });
      });
      libraryList.replaceChildren();
      if (!groups.size) {
        renderLibraryItems([]);
        return;
      }
      [...groups.entries()]
        .sort(([left], [right]) => left.localeCompare(right, "cs", {sensitivity: "base"}))
        .forEach(([groupName, groupItems]) => {
          const section = document.createElement("section");
          section.className = "library-book-group";
          const heading = document.createElement("h4");
          heading.className = "library-book-group-title";
          heading.textContent = `${view === "group" ? LibraryBookFacets.groupLabel(groupName, items) : groupName} (${groupItems.length})`;
          section.append(heading);
          libraryBookAlphabetical(groupItems).forEach((item) => section.append(createLibraryItemRow(item)));
          libraryList.append(section);
        });
    }

    function bookCountText(count) {
      return `${count} ${count === 1 ? "kniha" : count >= 2 && count <= 4 ? "knihy" : "knih"}`;
    }

    function renderLibraryBookOverviewItems() {
      refreshLibraryBookOverviewFilters();
      const items = filteredLibraryBookOverviewItems();
      libraryBookOverviewCount.textContent = items.length === currentLibraryBookOverviewItems.length
        ? `Celkem ${bookCountText(items.length)}`
        : `Zobrazeno ${items.length} z ${currentLibraryBookOverviewItems.length}`;
      document.querySelectorAll("[data-library-book-view]").forEach((button) => {
        button.classList.toggle("active", button.dataset.libraryBookView === currentLibraryBookView);
      });
      currentLibraryItems = items;
      if (currentLibraryBookView === "all") {
        renderLibraryItems(items);
      } else {
        renderLibraryBookGrouped(items, currentLibraryBookView);
      }
    }

    function clearLibraryBookOverviewFilters() {
      Object.values(bookFacetSelects).forEach(select => Array.from(select.options).forEach(option => { option.selected = false; }));
      renderLibraryBookOverviewItems();
    }

    function configureBookSearch() {
      const books = currentLibraryCategory === "books";
      libraryBookFulltextLabel.classList.toggle("hidden", !books);
      if (!books) {
        libraryBookFulltext.checked = false;
        return;
      }
      librarySearchInput.placeholder = libraryBookFulltext.checked ? "Název, autor nebo anotace" : "Název nebo autor";
    }

    async function loadLibraryCategory(category, readState = "") {
      if (!confirmLibraryEditorDiscard()) return false;
      closeLibraryEditor(true);
      currentLibraryCategory = category || "other";
      currentLibraryReadStateFilter = readState || "";
      const request = ++libraryListRequest;
      libraryItemRequest++;
      libraryTravel.configure(currentLibraryCategory);
      configureBookSearch();
      syncLibraryCreateCategories(currentLibraryCategory);
      syncLibraryBookAddAvailability(currentLibraryCategory, currentLibraryReadStateFilter);
      currentLibrarySelectedId = "";
      currentLibrarySelectedText = "";
      updateLibraryReadStateButtons(null);
      setLibraryActiveTab();
      librarySearchInput.value = "";
      libraryDeleteBtn.disabled = true;
      resetLibraryExportState();
      libraryStatus.textContent = "Načítám knihovnu...";
      libraryReaderTitle.textContent = currentLibraryCategory === "books" ? "Vyber knihu" : "Vyber článek";
      libraryReaderMeta.textContent = currentLibraryCategory === "books"
        ? "Vyber knihu ze seznamu nebo zadej název či autora."
        : "Vlevo vyber položku nebo použij fulltextové hledání.";
      libraryReaderText.textContent = "";
      setLibraryFullTextNotice(false);
      renderLibraryAttachments("", []);
      try {
        const showBookOverview = currentLibraryCategory === "books" && !currentLibraryReadStateFilter;
        libraryBookOverview.classList.toggle("hidden", !showBookOverview);
        if (showBookOverview) {
          const data = await fetchJson("/api/library/books/overview");
          if (request !== libraryListRequest) return false;
          if (!data.ok) throw new Error(data.message || "Úplný přehled knih se nepodařilo načíst.");
          currentLibraryBookOverviewItems = Array.isArray(data.items) ? data.items : [];
          refreshLibraryBookOverviewFilters();
          renderLibraryBookOverviewItems();
          libraryStatus.textContent = currentLibraryBookOverviewItems.length
            ? `Úplný přehled – ${bookCountText(currentLibraryBookOverviewItems.length)}`
            : "Knihy zatím nemají uložené položky.";
          return true;
        }
        currentLibraryBookOverviewItems = [];
        const url = `/api/library/list?category=${encodeURIComponent(currentLibraryCategory)}&read_state=${encodeURIComponent(currentLibraryReadStateFilter)}&limit=200`;
        const data = await fetchJson(url);
        if (request !== libraryListRequest) return false;
        currentLibraryItems = data.items || [];
        renderLibraryItems(currentLibraryItems);
        const label = currentLibraryReadStateFilter ? (data.read_state_label || "K přečtení") : (data.category_label || "Kategorie");
        libraryStatus.textContent = currentLibraryItems.length
          ? `${label}: ${currentLibraryItems.length} položek.`
          : `${label} zatím nemá uložené položky.`;
        return true;
      } catch (err) {
        recordFrontendError(err);
        if (request !== libraryListRequest) return false;
        libraryStatus.textContent = `Chyba načtení knihovny: ${err}`;
        return false;
      }
    }

    function setLibraryActiveTab() {
      document.querySelectorAll("[data-library-category]").forEach((button) => {
        const category = button.dataset.libraryCategory || "other";
        const readState = button.dataset.libraryReadState || "";
        button.classList.toggle("active", category === currentLibraryCategory && readState === currentLibraryReadStateFilter);
      });
    }

    async function reloadLibraryAfterChange(category, readState = "") {
      const query = libraryTravel.active() ? librarySearchInput.value : "";
      await loadLibraryCategory(category, readState);
      if (libraryTravel.active()) {
        if (query.trim().length >= 2) {
          librarySearchInput.value = query;
          await searchLibrary();
        }
        libraryTravel.restoreListPosition();
      }
    }

    async function searchLibrary() {
      const query = librarySearchInput.value.trim();
      if (query.length < 2) {
        await loadLibraryCategory(currentLibraryCategory, currentLibraryReadStateFilter);
        return;
      }
      if (!confirmLibraryEditorDiscard()) return;
      closeLibraryEditor(true);
      const request = ++libraryListRequest;
      libraryItemRequest++;
      libraryTravel.configure(currentLibraryCategory);
      configureBookSearch();
      libraryBookOverview.classList.add("hidden");
      currentLibrarySelectedId = "";
      currentLibrarySelectedText = "";
      updateLibraryReadStateButtons(null);
      libraryDeleteBtn.disabled = true;
      resetLibraryExportState();
      const books = currentLibraryCategory === "books";
      const fulltext = books && libraryBookFulltext.checked;
      libraryStatus.textContent = books
        ? (fulltext ? "Hledám v názvech, autorech a anotacích…" : "Hledám v názvech a autorech…")
        : "Hledám ve fulltextu...";
      libraryReaderTitle.textContent = books ? "Vyber knihu" : "Vyber článek";
      libraryReaderMeta.textContent = "Vlevo vyber položku z výsledků hledání.";
      libraryReaderText.textContent = "";
      setLibraryFullTextNotice(false);
      renderLibraryAttachments("", []);
      try {
        const url = `/api/library/search?category=${encodeURIComponent(currentLibraryCategory)}&read_state=${encodeURIComponent(currentLibraryReadStateFilter)}&q=${encodeURIComponent(query)}&limit=80`
          + (fulltext ? "&fulltext=1" : "");
        const data = await fetchJson(url);
        if (request !== libraryListRequest) return false;
        currentLibraryItems = data.items || [];
        renderLibraryItems(currentLibraryItems);
        if (books && currentLibraryItems.length) {
          const count = data.count ?? currentLibraryItems.length;
          const limit = count > currentLibraryItems.length ? `. Zobrazeno prvních ${currentLibraryItems.length}.` : "";
          libraryStatus.textContent = `Výsledky pro „${query}“ – ${bookCountText(count)}${limit}`;
        } else {
          libraryStatus.textContent = currentLibraryItems.length
            ? `Nalezeno ${currentLibraryItems.length} položek pro „${query}“.`
            : `Pro „${query}“ nic nenalezeno.`;
        }
      } catch (err) {
        recordFrontendError(err);
        if (request !== libraryListRequest) return;
        libraryStatus.textContent = `Chyba hledání v knihovně: ${err}`;
      }
    }

    async function archiveLibraryUrl() {
      const url = libraryArchiveUrlInput.value.trim();
      if (!url) {
        libraryArchiveStatus.textContent = "Vlož URL článku.";
        libraryArchiveUrlInput.focus();
        return;
      }
      if (!confirmLibraryEditorDiscard()) return;
      closeLibraryEditor(true);
      const category = libraryArchiveCategory.value || currentLibraryCategory || "other";
      const tags = libraryArchiveTagsInput.value.trim();
      const photos = libraryPhotos.pending("url");
      libraryArchiveBtn.disabled = true;
      libraryArchiveStatus.textContent = "Stahuji a ukládám článek do soukromé knihovny...";
      try {
        const data = await postJson("/api/library/archive", {url, category, tags});
        if (!data.ok) {
          libraryArchiveStatus.textContent = data.message || "Článek se nepodařilo uložit.";
          return;
        }
        const item = data.item || {};
        if (item.id) bindLibraryPhotos(photos, item);
        const savedTitle = item.one_line_title || item.title || "uložený článek";
        const savedMessage = `${data.message || "Článek uložen."} Otevřeno: ${savedTitle}`;
        libraryArchiveStatus.textContent = savedMessage;
        libraryArchiveUrlInput.value = "";
        libraryArchiveTagsInput.value = "";
        setLibraryAddMode("");
        currentLibraryCategory = item.category || category;
        await loadLibraryCategory(currentLibraryCategory, "");
        if (item.id) {
          await loadLibraryItem(item.id);
          document.querySelectorAll(".library-item").forEach((node) => {
            if (node.dataset.articleId === item.id) {
              node.scrollIntoView({block: "nearest"});
            }
          });
        }
        libraryStatus.textContent = savedMessage;
      } catch (err) {
        recordFrontendError(err);
        libraryArchiveStatus.textContent = `Chyba uložení URL: ${err}`;
      } finally {
        libraryArchiveBtn.disabled = false;
      }
    }

    async function saveLibraryText() {
      const title = libraryTextTitleInput.value.trim();
      const text = libraryTextBodyInput.value.trim();
      if (!text) {
        libraryTextStatus.textContent = "Vlož text, který chceš uložit.";
        libraryTextBodyInput.focus();
        return;
      }
      if (!confirmLibraryEditorDiscard()) return;
      closeLibraryEditor(true);
      const category = libraryTextCategory.value || currentLibraryCategory || "other";
      const tags = libraryTextTagsInput.value.trim();
      const sourceLabel = libraryTextSourceInput.value.trim() || "Vložený text";
      const sourceNote = libraryTextSourceNoteInput.value.trim();
      const photos = libraryPhotos.pending("text");
      libraryTextSaveBtn.disabled = true;
      libraryTextStatus.textContent = "Ukládám text do znalostní databáze...";
      try {
        const data = await postJson("/api/library/text", {
          title,
          text,
          category,
          tags,
          source_label: sourceLabel,
          source_note: sourceNote,
        });
        if (!data.ok) {
          libraryTextStatus.textContent = data.message || "Text se nepodařilo uložit.";
          return;
        }
        const item = data.item || {};
        if (item.id) bindLibraryPhotos(photos, item);
        libraryTextStatus.textContent = (data.message || "Text uložen.") + (photos.length ? " Fotografie se připojují na pozadí." : "");
        libraryTextTitleInput.value = "";
        libraryTextSourceInput.value = "";
        libraryTextSourceNoteInput.value = "";
        libraryTextTagsInput.value = "";
        libraryTextBodyInput.value = "";
        setLibraryAddMode("");
        currentLibraryCategory = item.category || category;
        await loadLibraryCategory(currentLibraryCategory);
        if (item.id) {
          await loadLibraryItem(item.id);
        }
      } catch (err) {
        recordFrontendError(err);
        libraryTextStatus.textContent = `Chyba uložení textu: ${err}`;
      } finally {
        libraryTextSaveBtn.disabled = false;
      }
    }

    function validateLibraryBookImageFile(file, maxBytes) {
      if (!file) return {file: null, error: ""};
      const filename = String(file.name || "").toLowerCase();
      const supportedName = /\.(jpe?g|png|webp|heic|heif)$/.test(filename);
      if (!String(file.type || "").startsWith("image/") && !supportedName) {
        return {file: null, error: "Vybraný soubor musí být fotografie JPG, PNG, WEBP nebo HEIC/HEIF."};
      }
      if (file.size > maxBytes) {
        const limitMb = Math.round(maxBytes / (1024 * 1024));
        return {file: null, error: `Fotografie je větší než ${limitMb} MB. Vyber menší kopii.`};
      }
      return {file, error: ""};
    }

    function validateSelectedLibraryBookCover(maxBytes) {
      const file = libraryBookCoverInput.files && libraryBookCoverInput.files[0];
      return validateLibraryBookImageFile(file, maxBytes);
    }

    function clearLibraryBookCover() {
      if (libraryBookCoverTask && !libraryBookCoverTask.target) libraryPhotos.remove(libraryBookCoverTask);
      libraryBookCoverTask = null;
      libraryBookCoverInput.value = "";
      if (libraryBookCoverObjectUrl) {
        URL.revokeObjectURL(libraryBookCoverObjectUrl);
        libraryBookCoverObjectUrl = "";
      }
      libraryBookCoverPreview.removeAttribute("src");
      libraryBookCoverPreviewWrap.classList.add("hidden");
      libraryBookCoverStatus.textContent = "Rozpoznání odešle OpenAI pouze vybranou fotografii. Zmenšená obálka se uloží až s knihou.";
    }

    async function previewSelectedLibraryBookCover() {
      if (libraryBookCoverObjectUrl) {
        URL.revokeObjectURL(libraryBookCoverObjectUrl);
        libraryBookCoverObjectUrl = "";
      }
      if (libraryBookCoverTask && !libraryBookCoverTask.target) libraryPhotos.remove(libraryBookCoverTask);
      libraryBookCoverTask = null;
      libraryBookCoverPreview.removeAttribute("src");
      libraryBookCoverPreviewWrap.classList.add("hidden");
      const file = libraryBookCoverInput.files && libraryBookCoverInput.files[0];
      if (!file) {
        clearLibraryBookCover();
        return;
      }
      const task = libraryPhotos.add(file, "cover");
      libraryBookCoverTask = task;
      libraryBookCoverStatus.textContent = "Připravuji obálku do 0,3 MiB. Můžeš pokračovat ve vyplňování knihy.";
      await task.preparation;
      if (libraryBookCoverTask !== task) return;
      if (!task.prepared) {
        libraryBookCoverStatus.textContent = task.error;
        return;
      }
      libraryBookCoverObjectUrl = URL.createObjectURL(task.prepared.blob);
      libraryBookCoverPreview.src = libraryBookCoverObjectUrl;
      libraryBookCoverPreviewWrap.classList.remove("hidden");
      libraryBookCoverStatus.textContent = "Obálka je připravená do 0,3 MiB. Zmenšená obálka se uloží až s knihou; rozpoznání vyžaduje stisk tlačítka.";
    }

    async function recognizeLibraryBookCover() {
      const checked = validateSelectedLibraryBookCover(maxLibraryImageBytes);
      if (checked.error || !checked.file) {
        libraryBookCoverStatus.textContent = checked.error || "Nejdřív vyber nebo vyfoť obálku knihy.";
        libraryBookCoverInput.focus();
        return;
      }
      libraryBookCoverDraftBtn.disabled = true;
      libraryBookCoverStatus.textContent = "Rozpoznávám viditelné údaje. Kniha ani fotografie se tím neukládají...";
      try {
        const imageDataUrl = await preparedLibraryPhotoDataUrl(checked.file);
        const data = await postJson("/api/library/book/cover-draft", {
          image_data_url: imageDataUrl,
        });
        if (!data.ok) {
          libraryBookCoverStatus.textContent = data.message || "Údaje z obálky se nepodařilo rozpoznat.";
          return;
        }
        const suggestion = data.suggestion || {};
        if (suggestion.title) libraryBookTitleInput.value = suggestion.title;
        if (suggestion.author) libraryBookAuthorInput.value = suggestion.author;
        if (suggestion.isbn) libraryBookIsbnInput.value = suggestion.isbn;
        const confidence = Number.isFinite(Number(suggestion.confidence))
          ? ` Jistota: ${Math.round(Number(suggestion.confidence) * 100)} %.`
          : "";
        const uncertainties = Array.isArray(suggestion.uncertainties) && suggestion.uncertainties.length
          ? ` Ověř ručně: ${suggestion.uncertainties.join("; ")}`
          : "";
        libraryBookCoverStatus.textContent = `${data.message || "Údaje jsou předvyplněné."}${confidence}${uncertainties}`;
        (suggestion.title ? libraryBookTitleInput : libraryBookCoverInput).focus();
      } catch (err) {
        recordFrontendError(err);
        libraryBookCoverStatus.textContent = `Chyba rozpoznání obálky: ${err}`;
      } finally {
        libraryBookCoverDraftBtn.disabled = false;
      }
    }

    function discardLibraryBookOcrDraft() {
      libraryBookOcrDraftText = "";
      libraryBookOcrTextPreview.value = "";
      libraryBookOcrPreview.classList.add("hidden");
    }

    function clearLibraryBookOcrPhotos(clearDraft = true) {
      libraryBookOcrFiles = [];
      libraryBookOcrPhotoInput.value = "";
      libraryBookOcrReadBtn.disabled = true;
      if (clearDraft) discardLibraryBookOcrDraft();
      libraryBookOcrStatus.textContent = "Vyber nebo postupně vyfoť 1–3 snímky. OpenAI je obdrží až po stisku Přečíst text.";
    }

    function addLibraryBookOcrPhoto() {
      const file = libraryBookOcrPhotoInput.files && libraryBookOcrPhotoInput.files[0];
      libraryBookOcrPhotoInput.value = "";
      const checked = validateLibraryBookImageFile(file, maxLibraryImageBytes);
      if (checked.error) {
        libraryBookOcrStatus.textContent = checked.error;
        return;
      }
      if (!checked.file) return;
      if (libraryBookOcrFiles.length >= 3) {
        libraryBookOcrStatus.textContent = "Jsou vybrané už 3 fotografie. Nejdřív je přečti nebo odeber.";
        return;
      }
      libraryBookOcrFiles.push(checked.file);
      LibraryPhotos.prepare(checked.file, "recognition").catch(() => {});
      libraryBookOcrReadBtn.disabled = false;
      const count = libraryBookOcrFiles.length;
      libraryBookOcrStatus.textContent = `Vybráno ${count}/3 fotografií. ${count < 3 ? "Můžeš přidat další snímek." : "Nyní spusť OCR."}`;
    }

    async function readLibraryBookTextFromPhotos() {
      if (!libraryBookOcrFiles.length) {
        libraryBookOcrStatus.textContent = "Nejdřív vyber nebo vyfoť alespoň jeden snímek textu.";
        libraryBookOcrPhotoInput.focus();
        return;
      }
      libraryBookOcrReadBtn.disabled = true;
      libraryBookOcrStatus.textContent = "Připravuji fotografie a čtu viditelný text. Snímky se neukládají...";
      try {
        const imageDataUrls = [];
        for (let index = 0; index < libraryBookOcrFiles.length; index += 1) {
          libraryBookOcrStatus.textContent = `Dočasně zmenšuji fotografii ${index + 1}/${libraryBookOcrFiles.length} pro OCR...`;
          const originalImageDataUrl = await preparedLibraryPhotoDataUrl(libraryBookOcrFiles[index]);
          const preparation = await postJson("/api/library/book/text-photo-prepare", {
            image_data_url: originalImageDataUrl,
          });
          if (!preparation.ok || !preparation.image_data_url) {
            libraryBookOcrStatus.textContent = preparation.message || "Fotografii textu se nepodařilo připravit.";
            return;
          }
          imageDataUrls.push(preparation.image_data_url);
        }
        libraryBookOcrStatus.textContent = "Čtu viditelný text. Dočasné snímky se neukládají...";
        const data = await postJson("/api/library/book/text-ocr", {
          image_data_urls: imageDataUrls,
        });
        if (!data.ok || !data.ocr || !data.ocr.text) {
          libraryBookOcrStatus.textContent = data.message || "Text z fotografií se nepodařilo přečíst.";
          return;
        }
        libraryBookOcrDraftText = String(data.ocr.text || "");
        libraryBookOcrTextPreview.value = libraryBookOcrDraftText;
        libraryBookOcrPreview.classList.remove("hidden");
        libraryBookOcrFiles = [];
        libraryBookOcrPhotoInput.value = "";
        const uncertainties = Array.isArray(data.ocr.uncertainties) && data.ocr.uncertainties.length
          ? ` Ověř ručně: ${data.ocr.uncertainties.join("; ")}`
          : "";
        libraryBookOcrStatus.textContent = `${data.message || "Text je připravený."} Dočasné fotografie byly uvolněny.${uncertainties}`;
        libraryBookOcrTextPreview.focus();
      } catch (err) {
        recordFrontendError(err);
        libraryBookOcrStatus.textContent = `Chyba OCR: ${err}`;
      } finally {
        libraryBookOcrReadBtn.disabled = libraryBookOcrFiles.length === 0;
      }
    }

    function applyLibraryBookOcrText(mode) {
      if (!libraryBookOcrDraftText) return;
      if (mode === "append" && libraryBookSourceInput.value.trim()) {
        libraryBookSourceInput.value = `${libraryBookSourceInput.value.trim()}\n\n${libraryBookOcrDraftText}`;
      } else {
        libraryBookSourceInput.value = libraryBookOcrDraftText;
      }
      discardLibraryBookOcrDraft();
      libraryBookOcrStatus.textContent = mode === "append"
        ? "Rozpoznaný text byl přidán k podkladům. Zkontroluj jej a případně oprav."
        : "Rozpoznaný text nahradil podklady. Zkontroluj jej a případně oprav.";
      libraryBookSourceInput.focus();
    }

    async function generateLibraryBookSummary() {
      const title = libraryBookTitleInput.value.trim();
      const author = libraryBookAuthorInput.value.trim();
      const sourceText = libraryBookSourceInput.value.trim();
      if (!title || !author) {
        libraryBookStatus.textContent = "Pro návrh obsahu vyplň název a autora knihy.";
        (title ? libraryBookAuthorInput : libraryBookTitleInput).focus();
        return;
      }
      if (sourceText.length < 120) {
        libraryBookStatus.textContent = "Vlož alespoň 120 znaků podkladů pro návrh obsahu.";
        libraryBookSourceInput.focus();
        return;
      }
      libraryBookSummaryDraftBtn.disabled = true;
      libraryBookStatus.textContent = "Vytvářím návrh obsahu. Kniha se tím neukládá...";
      try {
        const data = await postJson("/api/library/book/summary-draft", {
          title,
          author,
          source_text: sourceText,
        });
        if (!data.ok || !data.draft) {
          libraryBookStatus.textContent = data.message || "Návrh obsahu se nepodařilo vytvořit.";
          return;
        }
        libraryBookSummaryInput.value = data.draft;
        libraryBookStatus.textContent = data.message || "Návrh je připravený k ruční úpravě.";
        libraryBookSummaryInput.focus();
      } catch (err) {
        recordFrontendError(err);
        libraryBookStatus.textContent = `Chyba generování návrhu: ${err}`;
      } finally {
        libraryBookSummaryDraftBtn.disabled = false;
      }
    }

    function clearLibraryBookIsbnLookupResult(sourceLink = libraryBookIsbnSourceLink) {
      sourceLink.classList.add("hidden");
      sourceLink.setAttribute("href", "#");
    }

    function clearLibraryBookCatalogComparison(target = "create") {
      const isEdit = target === "edit";
      const panel = isEdit ? libraryEditBookCatalogComparison : libraryBookCatalogComparison;
      const differences = isEdit ? libraryEditBookCatalogDifferences : libraryBookCatalogDifferences;
      panel.classList.add("hidden");
      differences.replaceChildren();
      if (isEdit) pendingLibraryEditBookCatalogComparison = null;
      else pendingLibraryBookCatalogComparison = null;
    }

    function normalizeLibraryBookCatalogValue(value) {
      return String(value || "")
        .normalize("NFKD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLocaleLowerCase("cs")
        .replace(/[^a-z0-9]+/g, " ")
        .trim();
    }

    function libraryBookCatalogPublicationYear(lookup) {
      const explicit = String(lookup && lookup.publication_year || "").trim();
      if (/^[0-9]{4}$/.test(explicit)) return explicit;
      const match = String(lookup && lookup.publish_date || "").match(/(^|[^0-9])([12][0-9]{3})(?![0-9])/);
      return match ? match[2] : "";
    }

    function libraryBookCatalogMismatches(title, author, lookup) {
      const fields = [
        ["Název", title, String(lookup && lookup.title || "").trim()],
        ["Autor", author, String(lookup && lookup.author || "").trim()],
      ];
      return fields.filter(([_label, current, catalog]) => (
        current && catalog
        && normalizeLibraryBookCatalogValue(current) !== normalizeLibraryBookCatalogValue(catalog)
      ));
    }

    function renderLibraryBookCatalogDifferences(container, mismatches) {
      container.replaceChildren();
      mismatches.forEach(([label, current, catalog]) => {
        const row = document.createElement("div");
        row.className = "library-book-catalog-difference";
        const heading = document.createElement("strong");
        heading.textContent = label;
        const coverValue = document.createElement("span");
        coverValue.textContent = `Z obálky: ${current}`;
        const catalogValue = document.createElement("span");
        catalogValue.textContent = `Z katalogu: ${catalog}`;
        row.append(heading, coverValue, catalogValue);
        container.appendChild(row);
      });
    }

    function applyLibraryBookCatalogYear(yearInput, lookup) {
      const year = libraryBookCatalogPublicationYear(lookup);
      if (!year || yearInput.value.trim()) return false;
      yearInput.value = year;
      return true;
    }

    function libraryBookCatalogYearStatus(yearInput, lookup) {
      if (applyLibraryBookCatalogYear(yearInput, lookup)) {
        return {changed: true, message: "Rok vydání byl doplněn."};
      }
      if (yearInput.value.trim()) {
        return {changed: false, message: "Dosavadní rok vydání zůstal zachovaný."};
      }
      return {changed: false, message: "Katalog rok vydání neposkytl."};
    }

    function resolveLibraryBookCatalogComparison(target, replaceWithCatalog) {
      const isEdit = target === "edit";
      const pending = isEdit ? pendingLibraryEditBookCatalogComparison : pendingLibraryBookCatalogComparison;
      if (!pending) return;
      let changed = false;
      if (replaceWithCatalog) {
        if (pending.lookup.title && pending.titleInput.value !== pending.lookup.title) {
          pending.titleInput.value = pending.lookup.title;
          changed = true;
        }
        if (pending.lookup.author && pending.authorInput.value !== pending.lookup.author) {
          pending.authorInput.value = pending.lookup.author;
          changed = true;
        }
      }
      showBookClassification(target, pending.lookup.book_classification);
      const yearStatus = libraryBookCatalogYearStatus(pending.yearInput, pending.lookup);
      changed = yearStatus.changed || changed;
      pending.lookupStatus.textContent = replaceWithCatalog
        ? `Údaje z katalogu byly převzaty do formuláře. ${yearStatus.message} Zkontroluj je před uložením.`
        : `Název a autor z obálky zůstaly zachované. ${yearStatus.message} Zkontroluj formulář před uložením.`;
      clearLibraryBookCatalogComparison(target);
      if (changed && typeof pending.onUpdated === "function") pending.onUpdated();
      pending.yearInput.focus();
    }

    function clearLibraryBookIsbnPhoto() {
      libraryBookIsbnPhotoInput.value = "";
      libraryBookIsbnPhotoReadBtn.disabled = false;
      libraryBookIsbnPhotoStatus.textContent = "Vyfoť stránku s ISBN nebo čárovým kódem; fotografie se k žádné kartě nepřipojí.";
    }

    async function readLibraryBookIsbnFromPhotoInto({
      photoInput,
      readButton,
      photoStatus,
      isbnInput,
      sourceLink,
      comparisonTarget,
      onUpdated = null,
    }) {
      const file = photoInput.files && photoInput.files[0];
      const checked = validateLibraryBookImageFile(file, maxLibraryImageBytes);
      if (checked.error || !checked.file) {
        photoStatus.textContent = checked.error || "Nejdřív vyfoť nebo vyber stránku s ISBN.";
        photoInput.focus();
        return;
      }
      readButton.disabled = true;
      photoStatus.textContent = "Čtu ISBN. Fotografie se neukládá...";
      try {
        const imageDataUrl = await preparedLibraryPhotoDataUrl(checked.file);
        const data = await postJson("/api/library/book/isbn-photo", {image_data_url: imageDataUrl});
        if (!data.ok || !data.isbn) {
          photoStatus.textContent = data.message || "ISBN se z fotografie nepodařilo přečíst.";
          return;
        }
        isbnInput.value = data.isbn;
        clearLibraryBookIsbnLookupResult(sourceLink);
        clearLibraryBookCatalogComparison(comparisonTarget);
        photoStatus.textContent = data.message || "ISBN bylo načteno do formuláře. Fotografii jsem neuložil.";
        if (typeof onUpdated === "function") onUpdated();
        isbnInput.focus();
      } catch (err) {
        recordFrontendError(err);
        photoStatus.textContent = `Chyba rozpoznání ISBN: ${err}`;
      } finally {
        photoInput.value = "";
        readButton.disabled = false;
      }
    }

    async function readLibraryBookIsbnFromPhoto() {
      return readLibraryBookIsbnFromPhotoInto({
        photoInput: libraryBookIsbnPhotoInput,
        readButton: libraryBookIsbnPhotoReadBtn,
        photoStatus: libraryBookIsbnPhotoStatus,
        isbnInput: libraryBookIsbnInput,
        sourceLink: libraryBookIsbnSourceLink,
        comparisonTarget: "create",
      });
    }

    async function readLibraryEditBookIsbnFromPhoto() {
      return readLibraryBookIsbnFromPhotoInto({
        photoInput: libraryEditBookIsbnPhotoInput,
        readButton: libraryEditBookIsbnPhotoReadBtn,
        photoStatus: libraryEditBookIsbnPhotoStatus,
        isbnInput: libraryEditBookIsbnInput,
        sourceLink: libraryEditBookIsbnSourceLink,
        comparisonTarget: "edit",
        onUpdated: markLibraryEditorDirty,
      });
    }

    async function lookupLibraryBookIsbnInto({
      isbnInput,
      titleInput,
      authorInput,
      yearInput,
      lookupButton,
      lookupStatus,
      sourceLink,
      comparisonTarget,
      comparisonPanel,
      differencesContainer,
      onUpdated = null,
    }) {
      const isbn = isbnInput.value.trim();
      const editingId = currentLibrarySelectedId;
      clearLibraryBookIsbnLookupResult(sourceLink);
      clearLibraryBookCatalogComparison(comparisonTarget);
      if (!isbn) {
        lookupStatus.textContent = "Nejdřív vyplň ISBN-10 nebo ISBN-13.";
        isbnInput.focus();
        return;
      }
      lookupButton.disabled = true;
      lookupStatus.textContent = "Dohledávám katalogové údaje. Kniha se tím neukládá...";
      try {
        const data = await postJson("/api/library/book/isbn-lookup", { isbn });
        if (isbnInput.value.trim() !== isbn || (comparisonTarget === "edit" && currentLibrarySelectedId !== editingId)) return;
        if (!data.ok || !data.lookup) {
          lookupStatus.textContent = data.message || "Katalogové údaje se nepodařilo dohledat.";
          return;
        }
        const lookup = data.lookup;
        if (lookup.isbn) isbnInput.value = lookup.isbn;
        const currentTitle = titleInput.value.trim();
        const currentAuthor = authorInput.value.trim();
        const mismatches = libraryBookCatalogMismatches(currentTitle, currentAuthor, lookup);
        const details = [];
        if (lookup.publisher) details.push(`Nakladatel: ${lookup.publisher}`);
        if (lookup.publish_date) details.push(`Vydání: ${lookup.publish_date}`);
        if (Number(lookup.number_of_pages) > 0) details.push(`Stran: ${Number(lookup.number_of_pages)}`);
        const sourceName = lookup.source_name || "veřejný katalog";
        const baseStatus = `${data.message || "Katalogový záznam byl nalezen."} Zdroj: ${sourceName}.${details.length ? ` ${details.join(" · ")}.` : ""}`;
        const sourceUrl = String(lookup.source_url || "");
        try {
          const parsedSourceUrl = new URL(sourceUrl);
          if (
            parsedSourceUrl.protocol === "https:"
            && ["www.knihovny.cz", "openlibrary.org"].includes(parsedSourceUrl.hostname)
          ) {
            sourceLink.href = parsedSourceUrl.href;
            sourceLink.classList.remove("hidden");
          }
        } catch (_err) {
          clearLibraryBookIsbnLookupResult(sourceLink);
        }
        if (mismatches.length) {
          renderLibraryBookCatalogDifferences(differencesContainer, mismatches);
          comparisonPanel.classList.remove("hidden");
          const pending = {lookup, titleInput, authorInput, yearInput, lookupStatus, onUpdated};
          if (comparisonTarget === "edit") pendingLibraryEditBookCatalogComparison = pending;
          else pendingLibraryBookCatalogComparison = pending;
          lookupStatus.textContent = `${baseStatus} Údaje z katalogu neodpovídají údajům z obálky. Vyber, které chceš ponechat.`;
          comparisonPanel.scrollIntoView({behavior: "smooth", block: "nearest"});
          return;
        }
        let changed = false;
        if (!currentTitle && lookup.title) {
          titleInput.value = lookup.title;
          changed = true;
        }
        if (!currentAuthor && lookup.author) {
          authorInput.value = lookup.author;
          changed = true;
        }
        showBookClassification(comparisonTarget, lookup.book_classification);
        const yearStatus = libraryBookCatalogYearStatus(yearInput, lookup);
        changed = yearStatus.changed || changed;
        lookupStatus.textContent = `${baseStatus} Název a autor souhlasí. ${yearStatus.message} Ověř údaje ručně.`;
        if (changed && typeof onUpdated === "function") onUpdated();
        yearInput.focus();
      } catch (err) {
        recordFrontendError(err);
        lookupStatus.textContent = `Chyba katalogového dohledání: ${err}`;
      } finally {
        lookupButton.disabled = false;
      }
    }

    async function lookupLibraryBookIsbn() {
      return lookupLibraryBookIsbnInto({
        isbnInput: libraryBookIsbnInput,
        titleInput: libraryBookTitleInput,
        authorInput: libraryBookAuthorInput,
        yearInput: libraryBookPublicationYearInput,
        lookupButton: libraryBookIsbnLookupBtn,
        lookupStatus: libraryBookIsbnLookupStatus,
        sourceLink: libraryBookIsbnSourceLink,
        comparisonTarget: "create",
        comparisonPanel: libraryBookCatalogComparison,
        differencesContainer: libraryBookCatalogDifferences,
      });
    }

    async function lookupLibraryEditBookIsbn() {
      return lookupLibraryBookIsbnInto({
        isbnInput: libraryEditBookIsbnInput,
        titleInput: libraryEditTitleInput,
        authorInput: libraryEditBookAuthorInput,
        yearInput: libraryEditBookPublicationYearInput,
        lookupButton: libraryEditBookIsbnLookupBtn,
        lookupStatus: libraryEditBookIsbnLookupStatus,
        sourceLink: libraryEditBookIsbnSourceLink,
        comparisonTarget: "edit",
        comparisonPanel: libraryEditBookCatalogComparison,
        differencesContainer: libraryEditBookCatalogDifferences,
        onUpdated: markLibraryEditorDirty,
      });
    }

    async function saveLibraryBook() {
      const title = libraryBookTitleInput.value.trim();
      const author = libraryBookAuthorInput.value.trim();
      const publicationYear = libraryBookPublicationYearInput.value.trim();
      const isbn = libraryBookIsbnInput.value.trim();
      const location = libraryBookLocationInput.value.trim();
      const summary = libraryBookSummaryInput.value.trim();
      if (!title || !author || !location || !summary) {
        libraryBookStatus.textContent = "Vyplň název, autora, umístění i stručný obsah knihy.";
        const missing = [
          [title, libraryBookTitleInput],
          [author, libraryBookAuthorInput],
          [location, libraryBookLocationInput],
          [summary, libraryBookSummaryInput],
        ].find(([value]) => !value);
        if (missing) missing[1].focus();
        return;
      }
      if (!confirmLibraryEditorDiscard()) return;
      closeLibraryEditor(true);
      const coverTask = libraryBookCoverTask;
      libraryBookSaveBtn.disabled = true;
      libraryBookStatus.textContent = "Ukládám knihu do soukromé knihovny...";
      try {
        const data = await postJson("/api/library/book", {
          title,
          author,
          publication_year: publicationYear,
          isbn,
          location,
          summary,
          tags: [],
          ...bookClassificationPayload("create", isbn),
        });
        if (!data.ok) {
          libraryBookStatus.textContent = data.message || "Knihu se nepodařilo uložit.";
          return;
        }
        const item = data.item || {};
        let finalMessage = data.message || "Kniha byla uložena.";
        if (coverTask && item.id) {
          bindLibraryPhotos([coverTask], item, {category: "books", label: "Obálka knihy", role: "book_cover", tags: "obalka"});
          finalMessage += " Obálka se připojí na pozadí; stav uvidíš u fotografie.";
        } else if (coverTask) {
          finalMessage += " Obálka zůstává ve výběru; odpověď neobsahuje identifikátor karty.";
        }
        libraryBookStatus.textContent = finalMessage;
        libraryBookTitleInput.value = "";
        libraryBookAuthorInput.value = "";
        libraryBookPublicationYearInput.value = "";
        libraryBookIsbnInput.value = "";
        bookSubjectManual.create = false; bookGroupManual.create = false; showBookClassification("create", null);
        libraryBookLocationInput.value = "";
        libraryBookSourceInput.value = "";
        libraryBookSummaryInput.value = "";
        clearLibraryBookIsbnLookupResult();
        clearLibraryBookCatalogComparison("create");
        libraryBookIsbnLookupStatus.textContent = "Po stisku se do veřejného katalogu odešle pouze validované ISBN. Výsledek se neuloží automaticky. Když se nic nenajde, knihu můžeš normálně uložit ručně.";
        clearLibraryBookCover();
        clearLibraryBookOcrPhotos();
        setLibraryAddMode("");
        await loadLibraryCategory("books");
        if (item.id) await loadLibraryItem(item.id);
        libraryStatus.textContent = finalMessage;
      } catch (err) {
        recordFrontendError(err);
        libraryBookStatus.textContent = `Chyba uložení knihy: ${err}`;
      } finally {
        libraryBookSaveBtn.disabled = false;
      }
    }

    async function attachLibraryImage() {
      const articleId = currentLibrarySelectedId;
      const item = currentLibrarySelectedItem;
      if (!articleId || !item) {
        libraryAttachmentStatus.textContent = "Nejdřív vyber kartu v seznamu vlevo.";
        return;
      }
      const photos = libraryPhotos.pending("attachment").filter((task) => task.hint && task.hint.id === articleId);
      if (!photos.length) {
        libraryAttachmentStatus.textContent = "Vyber fotografie k této kartě.";
        libraryAttachmentFileInput.focus();
        return;
      }
      bindLibraryPhotos(photos, {id: articleId, title: item.title, category: item.category}, {
        label: libraryAttachmentLabelInput.value.trim() || defaultLibraryPhotoLabel(item.category),
        tags: libraryAttachmentTagsInput.value.trim(), note: libraryAttachmentNoteInput.value.trim(),
      });
      libraryAttachmentLabelInput.value = "";
      libraryAttachmentTagsInput.value = "";
      libraryAttachmentNoteInput.value = "";
      libraryAttachmentStatus.textContent = "Fotografie se připojují na pozadí. Můžeš pokračovat v psaní nebo otevřít další kartu.";
    }

    async function deleteSelectedLibraryItem() {
      const articleId = currentLibrarySelectedId;
      if (!articleId) {
        libraryStatus.textContent = "Nejdřív vyber položku v knihovně.";
        return;
      }
      const title = libraryReaderTitle.textContent || articleId;
      const confirmed = window.confirm(`Vyřadit z knihovny: ${title}?

Položka zmizí ze seznamu a přesune se do soukromého koše.`);
      if (!confirmed) {
        return;
      }
      if (!confirmLibraryEditorDiscard()) return;
      closeLibraryEditor(true);
      libraryDeleteBtn.disabled = true;
      libraryStatus.textContent = "Vyřazuji položku z knihovny...";
      try {
        const data = await postJson("/api/library/delete", {
          article_id: articleId,
          user_confirmed: true,
          confirmation_text: "Potvrzuji vyřazení z knihovny"
        });
        if (!data.ok) {
          libraryStatus.textContent = data.message || "Položku se nepodařilo vyřadit.";
          libraryDeleteBtn.disabled = false;
          libraryExportPrepareBtn.disabled = false;
          return;
        }
        currentLibrarySelectedId = "";
        resetLibraryExportState(data.message || "Položka byla vyřazena.");
        libraryReaderTitle.textContent = "Vyber článek";
        libraryReaderMeta.textContent = data.message || "Položka byla vyřazena.";
        libraryReaderText.textContent = "";
        setLibraryFullTextNotice(false);
        updateLibraryReadStateButtons(null);
        renderLibraryAttachments("", []);
        if (librarySearchInput.value.trim().length >= 2) {
          await searchLibrary();
        } else {
          await loadLibraryCategory(currentLibraryCategory, currentLibraryReadStateFilter);
        }
        libraryStatus.textContent = data.message || "Položka byla vyřazena z knihovny.";
      } catch (err) {
        recordFrontendError(err);
        libraryStatus.textContent = `Chyba vyřazení položky: ${err}`;
        libraryDeleteBtn.disabled = false;
        libraryExportPrepareBtn.disabled = false;
      }
    }

    async function prepareSelectedLibraryPdfExport() {
      const articleId = currentLibrarySelectedId;
      if (!articleId) {
        libraryExportStatus.textContent = "Nejdřív vyber položku v knihovně.";
        return;
      }
      if (libraryEditorDirty) {
        libraryExportStatus.textContent = "Nejdřív ulož nebo zruš rozepsané úpravy článku.";
        libraryEditSaveBtn.focus();
        return;
      }
      libraryExportPrepareBtn.disabled = true;
      libraryExportSendBtn.disabled = true;
      libraryExportStatus.textContent = "Připravuji PDF a e-mailový draft lokálně...";
      try {
        const data = await postJson("/api/library/export/prepare", {article_id: articleId});
        if (!data.ok) {
          libraryExportStatus.textContent = data.message || "PDF export se nepodařilo připravit.";
          libraryExportPrepareBtn.disabled = false;
          return;
        }
        currentLibraryExport = data.export || null;
        const sizeKb = currentLibraryExport && currentLibraryExport.size_bytes
          ? `${Math.max(1, Math.round(Number(currentLibraryExport.size_bytes) / 1024))} kB`
          : "neznámá velikost";
        const confirmation = currentLibraryExport && currentLibraryExport.confirmation_text
          ? currentLibraryExport.confirmation_text
          : "";
        libraryExportStatus.textContent = `${data.message || "Export připraven."} PDF: ${sizeKb}. Potvrzení pro odeslání: ${confirmation}`;
        libraryExportSendBtn.disabled = !currentLibraryExport || !currentLibraryExport.export_id;
      } catch (err) {
        recordFrontendError(err);
        libraryExportStatus.textContent = `Chyba přípravy PDF exportu: ${err}`;
      } finally {
        libraryExportPrepareBtn.disabled = false;
      }
    }

    async function sendSelectedLibraryPdfExport() {
      if (!currentLibraryExport || !currentLibraryExport.export_id) {
        libraryExportStatus.textContent = "Nejdřív připrav PDF export.";
        return;
      }
      if (libraryEditorDirty) {
        libraryExportStatus.textContent = "Nejdřív ulož nebo zruš rozepsané úpravy článku.";
        libraryEditSaveBtn.focus();
        return;
      }
      const confirmation = currentLibraryExport.confirmation_text || "";
      const typed = window.prompt(`Pro odeslání PDF exportu opiš přesně:

${confirmation}`, "");
      if (typed === null) {
        return;
      }
      libraryExportSendBtn.disabled = true;
      libraryExportPrepareBtn.disabled = true;
      libraryExportStatus.textContent = "Odesílám PDF export e-mailem...";
      try {
        const data = await postJson("/api/library/export/send", {
          export_id: currentLibraryExport.export_id,
          user_confirmed: true,
          confirmation_text: typed
        });
        if (!data.ok) {
          libraryExportStatus.textContent = data.message || "PDF export se nepodařilo odeslat.";
          libraryExportSendBtn.disabled = false;
          return;
        }
        currentLibraryExport = null;
        libraryExportStatus.textContent = data.message || "PDF export byl odeslán.";
      } catch (err) {
        recordFrontendError(err);
        libraryExportStatus.textContent = `Chyba odeslání PDF exportu: ${err}`;
        libraryExportSendBtn.disabled = false;
      } finally {
        libraryExportPrepareBtn.disabled = !currentLibrarySelectedId;
      }
    }

    async function setSelectedLibraryReadState(readState) {
      const articleId = currentLibrarySelectedId;
      if (!articleId) {
        libraryStatus.textContent = "Nejdřív vyber položku v knihovně.";
        return;
      }
      if (!confirmLibraryEditorDiscard()) return;
      closeLibraryEditor(true);
      let note = "";
      if (readState === "to_read") {
        note = window.prompt("Volitelná poznámka k přečtení:", currentLibrarySelectedItem && currentLibrarySelectedItem.read_note ? currentLibrarySelectedItem.read_note : "") || "";
      }
      libraryToReadBtn.disabled = true;
      libraryDoneBtn.disabled = true;
      libraryClearReadStateBtn.disabled = true;
      libraryStatus.textContent = "Ukládám stav článku...";
      try {
        const data = await postJson("/api/library/read-state", {
          article_id: articleId,
          read_state: readState,
          note
        });
        if (!data.ok) {
          libraryStatus.textContent = data.message || "Stav článku se nepodařilo uložit.";
          updateLibraryReadStateButtons(currentLibrarySelectedItem);
          return;
        }
        const item = data.item || {};
        libraryStatus.textContent = data.message || "Stav článku uložen.";
        libraryReaderMeta.textContent = libraryItemDetailMeta(item);
        updateLibraryReadStateButtons(item);
        const targetCategory = currentLibraryReadStateFilter ? "all" : (item.category || currentLibraryCategory);
        const targetReadState = currentLibraryReadStateFilter || "";
        await reloadLibraryAfterChange(targetCategory, targetReadState);
        if (item.id) {
          await loadLibraryItem(item.id);
        }
      } catch (err) {
        recordFrontendError(err);
        libraryStatus.textContent = `Chyba uložení stavu článku: ${err}`;
        updateLibraryReadStateButtons(currentLibrarySelectedItem);
      }
    }

    function createLibraryItemRow(item) {
      if (item.category === "travel_places" && libraryTravel.active()) {
        return libraryTravel.card(item, () => loadLibraryItem(item.id || "", true));
      }
      const remoteCover = item.category === "books" && !item.book_cover_attachment_id
        && window.SamanthaBookQuick && window.SamanthaBookQuick.safeCover(item.book_cover_url)
        && !(item.attachment_roles || []).includes("book_cover");
      const row = document.createElement(remoteCover ? "div" : "button");
      const content = remoteCover ? document.createElement("button") : row;
      content.type = "button";
      if (remoteCover) content.className = "library-item-main";
      row.className = "library-item";
      row.dataset.articleId = item.id || "";
      row.classList.toggle("active", currentLibrarySelectedId === item.id);
      row.classList.toggle("to-read", item.read_state === "to_read");
      if (item.category === "books" && (item.book_cover_attachment_id || remoteCover)) {
        const cover = document.createElement("img");
        cover.className = "library-catalog-cover"; cover.alt = ""; cover.loading = "lazy"; cover.referrerPolicy = "no-referrer";
        if (remoteCover) {
          cover.width = 48; cover.height = 68;
          const link = document.createElement("a"); link.className = "library-catalog-cover-link";
          link.appendChild(cover); row.appendChild(link); row.classList.add("library-item-with-cover");
          // Lazy images may stay outside the viewport; do not expire them before they start loading.
          window.SamanthaBookQuick.bindCover(cover, item.book_cover_url, {link, timeoutMs: 0});
        } else {
          cover.src = libraryAttachmentUrl(item.id, item.book_cover_attachment_id, "thumb");
          cover.addEventListener("error", () => cover.remove()); row.appendChild(cover);
        }
      }
      const title = document.createElement("div");
      title.className = "library-title";
      title.textContent = item.one_line_title || item.title || "Bez názvu";
      const meta = document.createElement("div");
      meta.className = "library-meta";
      meta.textContent = libraryItemMeta(item);
      content.appendChild(title);
      if (item.read_state === "to_read") {
        const badge = document.createElement("div");
        badge.className = "library-read-badge";
        badge.textContent = item.read_state_label || "k přečtení";
        content.appendChild(badge);
      }
      content.appendChild(meta);
      if (item.snippet) {
        const snippet = document.createElement("div");
        snippet.className = "library-snippet";
        snippet.textContent = item.snippet;
        content.appendChild(snippet);
      }
      content.addEventListener("click", () => loadLibraryItem(item.id || "", true));
      if (remoteCover) row.appendChild(content);
      return row;
    }

    function renderLibraryItems(items) {
      libraryList.replaceChildren();
      if (!items.length) {
        const empty = document.createElement("div");
        empty.className = "library-item";
        empty.textContent = "Žádné položky k zobrazení.";
        libraryList.appendChild(empty);
        return;
      }
      items.forEach((item) => libraryList.appendChild(createLibraryItemRow(item)));
    }

    function scrollLibraryReaderIntoViewOnMobile() {
      if (!window.matchMedia("(max-width: 900px)").matches) return;
      const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      window.requestAnimationFrame(() => {
        libraryReader.scrollIntoView({behavior: reduceMotion ? "auto" : "smooth", block: "start"});
      });
    }

    function libraryItemMeta(item) {
      const parts = [];
      if (item.read_state && item.read_state !== "normal") {
        parts.push(item.read_state_label || item.read_state);
      }
      const date = String(item.archived_at || "").slice(0, 10);
      if (date) parts.push(date);
      if (item.category_label) parts.push(item.category_label);
      if (item.category === "books" && item.book_author) parts.push(`Autor: ${item.book_author}`);
      if (item.category === "books" && item.book_publication_year) parts.push(`Rok vydání: ${item.book_publication_year}`);
      if (item.category === "books" && item.book_isbn) parts.push(`ISBN: ${item.book_isbn}`);
      if (item.category === "books" && item.book_location) parts.push(`Umístění: ${item.book_location}`);
      if (item.category === "books") parts.push(LibraryBookFacets.describeItem(item));
      if (item.source_label) parts.push(item.source_label);
      const url = item.canonical_url || item.source_url || "";
      if (url) {
        try {
          parts.push(new URL(url).hostname);
        } catch (_err) {
          parts.push(url);
        }
      }
      if (item.text_chars) parts.push(`${item.text_chars} znaků`);
      if (item.attachment_count) parts.push(`${item.attachment_count} příloh`);
      if (item.read_note) parts.push(item.read_note);
      return parts.join(" | ");
    }

    function libraryItemDetailMeta(item) {
      const lines = [];
      const summary = libraryItemMeta(item);
      if (summary) lines.push(summary);
      const tags = item && item.category === "books"
        ? []
        : (Array.isArray(item && item.tags) ? item.tags.filter(Boolean) : []);
      if (tags.length) lines.push(`Tagy: ${tags.join(", ")}`);
      const sourceNote = String(item && item.source_note || "").trim();
      if (sourceNote) lines.push(`Poznámka ke zdroji: ${sourceNote}`);
      return lines.join("\n");
    }

    function setLibraryFullTextNotice(visible, message = "") {
      libraryFullTextNotice.classList.toggle("hidden", !visible);
      libraryFullTextMessage.textContent = message || "Zobrazená je pouze první část dlouhého článku.";
      libraryShowFullTextBtn.disabled = false;
    }

    async function loadFullLibraryItemText() {
      const articleId = currentLibrarySelectedId;
      const request = libraryItemRequest;
      if (!articleId) return;
      libraryShowFullTextBtn.disabled = true;
      libraryFullTextMessage.textContent = "Načítám celý text článku...";
      try {
        const data = await fetchJson(`/api/library/item?id=${encodeURIComponent(articleId)}&full=1`);
        if (request !== libraryItemRequest || currentLibrarySelectedId !== articleId) return;
        if (!data.ok) {
          libraryFullTextMessage.textContent = data.message || "Celý text článku nelze načíst.";
          return;
        }
        libraryReaderText.textContent = data.text || "";
        currentLibrarySelectedText = data.text || "";
        setLibraryFullTextNotice(false);
        libraryStatus.textContent = "Celý text článku je načtený.";
      } catch (err) {
        if (request !== libraryItemRequest || currentLibrarySelectedId !== articleId) return;
        recordFrontendError(err);
        libraryFullTextMessage.textContent = `Chyba načtení celého textu: ${err}`;
      } finally {
        if (request === libraryItemRequest && currentLibrarySelectedId === articleId) libraryShowFullTextBtn.disabled = false;
      }
    }

    function libraryAttachmentUrl(articleId, attachmentId, variant) {
      return `/api/library/attachment?id=${encodeURIComponent(articleId || "")}&attachment_id=${encodeURIComponent(attachmentId || "")}&variant=${encodeURIComponent(variant || "readable")}`;
    }

    function openLibraryAttachmentViewer(imageUrl, label, returnFocus) {
      if (!imageUrl) return;
      libraryAttachmentViewerReturnFocus = returnFocus || document.activeElement;
      libraryAttachmentViewerTitle.textContent = label || "Náhled přílohy";
      libraryAttachmentViewerImage.alt = label || "Příloha Knihovny";
      libraryAttachmentViewerImage.src = imageUrl;
      libraryAttachmentViewerModal.classList.remove("hidden");
      libraryAttachmentViewerCloseBtn.focus();
    }

    function closeLibraryAttachmentViewer() {
      if (libraryAttachmentViewerModal.classList.contains("hidden")) return;
      libraryAttachmentViewerModal.classList.add("hidden");
      libraryAttachmentViewerImage.removeAttribute("src");
      const returnFocus = libraryAttachmentViewerReturnFocus;
      libraryAttachmentViewerReturnFocus = null;
      if (returnFocus && typeof returnFocus.focus === "function" && document.contains(returnFocus)) {
        returnFocus.focus();
      }
    }

    function libraryAttachmentDisplayLabel(attachment, category) {
      const label = String(attachment && attachment.label || "").trim();
      if (category === "travel_places" && (!label || label === "Ručně psaný recept")) {
        return "Ilustrační foto";
      }
      return label || "Příloha";
    }

    function libraryAttachmentRoleLabel(role) {
      const labels = {
        handwritten_recipe_scan: "Ručně psaný originál",
        supporting_image: "Doprovodný obrázek",
        original_pdf: "Původní dokument",
        source_document: "Zdrojový dokument",
        supporting: "Doprovodná příloha"
      };
      return labels[String(role || "").trim().toLowerCase()] || "";
    }

    function libraryAttachmentTypeLabel(attachment) {
      const kind = String(attachment && attachment.kind || "").trim().toLowerCase();
      const mimeType = String(attachment && attachment.mime_type || "").trim().toLowerCase();
      if (kind === "pdf" || mimeType === "application/pdf") return "PDF";
      if (kind.includes("image") || mimeType.startsWith("image/")) {
        const imageFormats = {
          "image/jpeg": "JPEG",
          "image/png": "PNG",
          "image/webp": "WebP",
          "image/heic": "HEIC",
          "image/heif": "HEIF"
        };
        const format = imageFormats[mimeType] || "";
        return format ? `Obrázek ${format}` : "Obrázek";
      }
      if (kind === "text" || mimeType.startsWith("text/")) return "Textový soubor";
      if (mimeType.includes("wordprocessingml") || kind === "docx") return "Dokument Word";
      if (kind.includes("document")) return "Dokument";
      return "Soubor";
    }

    function refreshLibraryItemAfterAttachment(item, articleId) {
      if (!item || !articleId || currentLibrarySelectedId !== articleId) return;
      const itemId = item.id || articleId;
      const index = currentLibraryItems.findIndex((entry) => entry.id === itemId);
      if (index >= 0) {
        currentLibraryItems[index] = {...currentLibraryItems[index], ...item};
      }
      const overviewIndex = currentLibraryBookOverviewItems.findIndex((entry) => entry.id === itemId);
      if (overviewIndex >= 0) {
        currentLibraryBookOverviewItems[overviewIndex] = {...currentLibraryBookOverviewItems[overviewIndex], ...item};
      }
      if (!libraryBookOverview.classList.contains("hidden")) {
        renderLibraryBookOverviewItems();
      } else {
        renderLibraryItems(currentLibraryItems);
      }
      libraryReaderTitle.textContent = item.one_line_title || item.title || libraryReaderTitle.textContent || "Bez názvu";
      libraryReaderMeta.textContent = libraryItemDetailMeta(item);
      updateLibraryReadStateButtons(item);
      renderLibraryAttachments(itemId, item.attachments || [], item.category || currentLibraryCategory);
    }

    async function editLibraryAttachment(articleId, attachment) {
      const attachmentId = String(attachment && attachment.id || "");
      if (!articleId || !attachmentId) return;
      const currentLabel = libraryAttachmentDisplayLabel(attachment, currentLibrarySelectedItem && currentLibrarySelectedItem.category || currentLibraryCategory);
      const label = window.prompt("Popisek přílohy:", currentLabel);
      if (label === null) return;
      const note = window.prompt("Poznámka k příloze:", String(attachment.note || ""));
      if (note === null) return;
      libraryStatus.textContent = "Ukládám popisek přílohy...";
      try {
        const data = await postJson("/api/library/attachment/update", {
          article_id: articleId,
          attachment_id: attachmentId,
          label,
          note
        });
        if (!data.ok) {
          libraryStatus.textContent = data.message || "Popisek přílohy se nepodařilo uložit.";
          return;
        }
        refreshLibraryItemAfterAttachment(data.item || {}, articleId);
        libraryStatus.textContent = data.message || "Popisek přílohy byl uložen.";
      } catch (err) {
        recordFrontendError(err);
        libraryStatus.textContent = `Chyba úpravy přílohy: ${err}`;
      }
    }

    async function removeLibraryAttachment(articleId, attachment) {
      const attachmentId = String(attachment && attachment.id || "");
      if (!articleId || !attachmentId) return;
      const label = libraryAttachmentDisplayLabel(attachment, currentLibrarySelectedItem && currentLibrarySelectedItem.category || currentLibraryCategory);
      const phrase = "Potvrzuji odebrání přílohy";
      const typed = window.prompt(`Odebrat přílohu „${label}“ do soukromého koše?

Pro potvrzení opiš přesně:
${phrase}`, "");
      if (typed === null) return;
      libraryStatus.textContent = "Odebírám přílohu do soukromého koše...";
      try {
        const data = await postJson("/api/library/attachment/remove", {
          article_id: articleId,
          attachment_id: attachmentId,
          user_confirmed: true,
          confirmation_text: typed
        });
        if (!data.ok) {
          libraryStatus.textContent = data.message || "Přílohu se nepodařilo odebrat.";
          return;
        }
        refreshLibraryItemAfterAttachment(data.item || {}, articleId);
        libraryStatus.textContent = data.message || "Příloha byla přesunuta do soukromého koše.";
      } catch (err) {
        recordFrontendError(err);
        libraryStatus.textContent = `Chyba odebrání přílohy: ${err}`;
      }
    }

    function renderLibraryAttachments(articleId, attachments, category = "") {
      if (!libraryAttachmentSection || !libraryReaderAttachments) return;
      libraryTravel.photos(articleId, attachments);
      libraryReaderAttachments.innerHTML = "";
      const items = Array.isArray(attachments) ? attachments : [];
      const hasArticle = Boolean(articleId);
      libraryAttachmentSection.classList.toggle("hidden", !hasArticle);
      setLibraryAttachmentControlsDisabled(!hasArticle);
      libraryAttachmentStatus.textContent = hasArticle
        ? "Vyber fotografii; přidá se až po stisknutí tlačítka."
        : "Nejdřív vyber článek v knihovně.";
      if (hasArticle && items.length === 0) {
        const empty = document.createElement("div");
        empty.className = "library-meta";
        empty.textContent = "Tato karta zatím nemá žádné přílohy.";
        libraryReaderAttachments.appendChild(empty);
      }
      items.forEach((attachment) => {
        const displayLabel = libraryAttachmentDisplayLabel(attachment, category);
        const card = document.createElement("div");
        card.className = "library-attachment-card";
        const title = document.createElement("div");
        title.className = "library-attachment-title";
        title.textContent = displayLabel;
        const meta = document.createElement("div");
        meta.className = "library-attachment-meta";
        const metaParts = [];
        const roleLabel = libraryAttachmentRoleLabel(attachment.role);
        if (roleLabel) metaParts.push(roleLabel);
        metaParts.push(libraryAttachmentTypeLabel(attachment));
        if (attachment.size_bytes) metaParts.push(`${Math.round(Number(attachment.size_bytes) / 1024)} kB`);
        meta.textContent = metaParts.join(" | ");
        card.appendChild(title);
        card.appendChild(meta);
        const attachmentId = attachment.id || "";
        const imageSrc = libraryAttachmentUrl(articleId, attachmentId, attachment.has_readable ? "readable" : "original");
        const isImage = String(attachment.kind || "").toLowerCase().includes("image") || String(attachment.mime_type || "").startsWith("image/");
        if (isImage) {
          const preview = document.createElement("button");
          preview.type = "button";
          preview.className = "library-attachment-preview-trigger";
          preview.setAttribute("aria-label", `Otevřít náhled: ${displayLabel}`);
          const image = document.createElement("img");
          image.className = "library-attachment-image";
          image.src = libraryAttachmentUrl(articleId, attachmentId, attachment.has_thumb ? "thumb" : "readable");
          image.alt = displayLabel;
          preview.appendChild(image);
          preview.addEventListener("click", () => openLibraryAttachmentViewer(imageSrc, displayLabel, preview));
          card.appendChild(preview);
        }
        const actions = document.createElement("div");
        actions.className = "actions compact-actions";
        const readable = document.createElement(isImage ? "button" : "a");
        readable.className = isImage ? "primary" : "button-link";
        if (isImage) {
          readable.type = "button";
          readable.addEventListener("click", () => openLibraryAttachmentViewer(imageSrc, displayLabel, readable));
        } else {
          readable.href = imageSrc;
          readable.setAttribute("target", "_blank");
          readable.rel = "noopener";
        }
        readable.textContent = "Otevřít přílohu";
        actions.appendChild(readable);
        if (attachment.has_original) {
          const original = document.createElement("a");
          original.className = "button-link secondary-link";
          original.href = libraryAttachmentUrl(articleId, attachmentId, "original");
          original.setAttribute("target", "_blank");
          original.rel = "noopener";
          original.textContent = isImage ? "Uložený obrázek" : "Originál";
          actions.appendChild(original);
        }
        if (articleId && attachmentId) {
          const edit = document.createElement("button");
          edit.type = "button";
          edit.className = "secondary";
          edit.textContent = "Upravit popisek";
          edit.addEventListener("click", () => editLibraryAttachment(articleId, attachment));
          actions.appendChild(edit);
          const remove = document.createElement("button");
          remove.type = "button";
          remove.className = "secondary danger";
          remove.textContent = "Odebrat přílohu";
          remove.addEventListener("click", () => removeLibraryAttachment(articleId, attachment));
          actions.appendChild(remove);
        }
        card.appendChild(actions);
        if (attachment.note) {
          const note = document.createElement("div");
          note.className = "library-snippet";
          note.textContent = attachment.note;
          card.appendChild(note);
        }
        libraryReaderAttachments.appendChild(card);
      });
    }

    async function loadLibraryItem(articleId, scrollOnMobile = false) {
      if (!articleId) return;
      if (articleId === currentLibrarySelectedId && !libraryEditPanel.classList.contains("hidden")) return;
      if (!confirmLibraryEditorDiscard()) return;
      closeLibraryEditor(true);
      const request = ++libraryItemRequest;
      libraryTravel.beginItem(articleId);
      if (scrollOnMobile && !libraryTravel.active()) scrollLibraryReaderIntoViewOnMobile();
      currentLibrarySelectedText = "";
      currentLibrarySelectedId = articleId;
      libraryDeleteBtn.disabled = false;
      resetLibraryExportState();
      document.querySelectorAll(".library-item").forEach((node) => {
        node.classList.toggle("active", node.dataset.articleId === articleId);
      });
      libraryReaderTitle.textContent = libraryTravel.active() ? "Načítám místo…" : "Načítám článek...";
      libraryReaderMeta.textContent = "";
      libraryReaderText.textContent = "";
      setLibraryFullTextNotice(false);
      renderLibraryAttachments("", []);
      try {
        const data = await fetchJson(`/api/library/item?id=${encodeURIComponent(articleId)}`);
        if (request !== libraryItemRequest || currentLibrarySelectedId !== articleId) return;
        if (!data.ok) {
          libraryReaderTitle.textContent = libraryTravel.active() ? "Místo nelze načíst" : "Článek nelze načíst";
          libraryReaderMeta.textContent = data.message || data.error || "";
          libraryDeleteBtn.disabled = true;
          currentLibrarySelectedId = "";
          updateLibraryReadStateButtons(null);
          resetLibraryExportState(data.message || "Článek nelze načíst.");
          return;
        }
        const item = data.item || {};
        libraryReaderTitle.textContent = item.one_line_title || item.title || "Bez názvu";
        libraryReaderMeta.textContent = libraryItemDetailMeta(item);
        libraryReaderText.textContent = data.text || "";
        currentLibrarySelectedText = data.text || "";
        setLibraryFullTextNotice(Boolean(data.truncated));
        updateLibraryReadStateButtons(item);
        renderLibraryAttachments(item.id || articleId, item.attachments || [], item.category || currentLibraryCategory);
      } catch (err) {
        recordFrontendError(err);
        if (request !== libraryItemRequest || currentLibrarySelectedId !== articleId) return;
        libraryReaderTitle.textContent = "Chyba čtení";
        libraryReaderMeta.textContent = String(err);
        renderLibraryAttachments("", []);
        libraryDeleteBtn.disabled = true;
        currentLibrarySelectedId = "";
        updateLibraryReadStateButtons(null);
        resetLibraryExportState(`Chyba čtení: ${err}`);
      }
    }

    async function openProjectsModal() {
      projectsModal.classList.remove("hidden");
      projectsStatus.textContent = "Načítám projekty a schopnosti...";
      projectsList.innerHTML = "";
      try {
        const res = await fetch("/api/projects/status");
        const data = await res.json();
        currentProjects = data.items || data.projects || [];
        renderProjects(currentProjects, currentProjectFilter);
        renderProjectsStatusLine(data);
      } catch (err) {
        recordFrontendError(err);
        projectsStatus.textContent = `Chyba načtení projektů a schopností: ${err}`;
      }
    }

    function renderProjectsStatusLine(data) {
      const summary = data.summary || {};
      const catalogSummary = data.catalog_summary || {};
      const management = catalogSummary.project_management || {};
      const lifecycle = catalogSummary.project_lifecycle || {};
      const flags = summary.flag_counts || {};
      const remind = flags["připomenout"] || 0;
      const needsAttention = management.needs_attention || 0;
      const archived = lifecycle.archived || catalogSummary.archived_projects || 0;
      projectsStatus.textContent = data.ok
        ? `${catalogSummary.projects || summary.active_total || 0} aktivních projektů, ${catalogSummary.tools || 0} toolů, ${catalogSummary.infrastructure_capabilities || 0} infrastrukturních vrstev${archived ? `; ${archived} archiv` : ""}${remind ? `; ${remind} připomenout` : ""}${needsAttention ? `; ${needsAttention} doplnit` : ""}.`
        : (data.message || "Projekty nejdou načíst.");
    }

    function closeProjectsModal() {
      projectsModal.classList.add("hidden");
      maybeReturnToJanicka("projects");
    }

    async function openQuickNotesModal() {
      quickNotesModal.classList.remove("hidden");
      quickNotesStatus.textContent = "Načítám rychlé poznámky...";
      quickNotesList.innerHTML = "";
      try {
        const data = await fetchJson("/api/quick-notes/status");
        renderQuickNotes(data);
      } catch (err) {
        recordFrontendError(err);
        quickNotesStatus.textContent = `Chyba načtení rychlých poznámek: ${err}`;
      }
    }

	    function closeQuickNotesModal() {
	      quickNotesModal.classList.add("hidden");
	    }

    async function openUrgentRemindersModal() {
      urgentRemindersModal.classList.remove("hidden");
      urgentRemindersStatus.textContent = "Načítám důležitá připomenutí...";
      urgentRemindersList.innerHTML = "";
      try {
        const data = await fetchJson("/api/urgent-reminders/status");
        renderUrgentReminders(data);
      } catch (err) {
        recordFrontendError(err);
        urgentRemindersStatus.textContent = `Chyba načtení důležitých připomenutí: ${err}`;
      }
    }

    function closeUrgentRemindersModal() {
      urgentRemindersModal.classList.add("hidden");
    }

    function renderUrgentReminderAlert(data) {
      const counts = data.counts || {};
      const openCount = counts.open || 0;
      const pendingDownloadCount = Number(data.pending_download_count || 0);
      const hasPendingDownload = pendingDownloadCount > 0;
      const hasLoadError = data && data.ok === false;
      urgentReminderAlert.classList.toggle("hidden", openCount <= 0 && !hasLoadError && !hasPendingDownload);
      urgentReminderAlertList.innerHTML = "";
      if (hasLoadError) {
        urgentReminderAlertTitle.textContent = "Důležitá připomenutí: chyba načtení";
        const line = document.createElement("div");
        line.className = "urgent-alert-detail";
        line.textContent = data.message || "Důležitá připomenutí se nepodařilo načíst.";
        urgentReminderAlertList.appendChild(line);
        return;
      }
      if (hasPendingDownload) {
        const pendingLine = document.createElement("div");
        pendingLine.className = "urgent-alert-detail";
        pendingLine.textContent = data.message || `${pendingDownloadCount} iCloud položek čeká na stažení.`;
        urgentReminderAlertList.appendChild(pendingLine);
      }
      if (openCount <= 0) {
        urgentReminderAlertTitle.textContent = hasPendingDownload
          ? `Důležitá připomenutí · iCloud čeká: ${pendingDownloadCount}`
          : "Důležitá připomenutí";
        return;
      }
      urgentReminderAlertTitle.textContent = hasPendingDownload
        ? `Důležitá připomenutí: ${openCount} · iCloud čeká: ${pendingDownloadCount}`
        : `Důležitá připomenutí: ${openCount}`;
      (data.items || []).slice(0, 3).forEach((item) => {
        const row = document.createElement("div");
        row.className = "urgent-alert-item";
        const toggle = document.createElement("button");
        toggle.type = "button";
        toggle.className = "urgent-alert-summary";
        toggle.textContent = `#${item.reminder_number || "?"}: ${item.summary || item.title || ""}`;
        const detail = document.createElement("div");
        detail.className = "urgent-alert-detail hidden";
        detail.textContent = urgentReminderBodyText(item);
        toggle.addEventListener("click", () => {
          detail.classList.toggle("hidden");
        });
        row.appendChild(toggle);
        row.appendChild(detail);
        urgentReminderAlertList.appendChild(row);
      });
      if ((data.items || []).length > 3 || openCount > 3) {
        const more = document.createElement("div");
        more.textContent = "Další položky jsou v přehledu.";
        urgentReminderAlertList.appendChild(more);
      }
    }

    function renderUrgentReminders(data) {
      const counts = data.counts || {};
      urgentRemindersStatus.textContent = data.ok
        ? `${counts.open || 0} otevřených. ${data.message || ""}`
        : (data.message || "Důležitá připomenutí nejdou načíst.");
      urgentRemindersList.innerHTML = "";
      const items = data.items || [];
      if (!items.length) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = data.sync_pending
          ? (data.message || "Nový iCloud soubor čeká na stažení.")
          : (data.inbox_exists ? "Žádná otevřená důležitá připomenutí." : "Inbox zatím není synchronizovaný na Mac.");
        urgentRemindersList.appendChild(empty);
        return;
      }
      items.forEach((item) => {
        const card = document.createElement("div");
        card.className = "project-card";
        const head = document.createElement("div");
        head.className = "project-head";
        const title = document.createElement("div");
        title.className = "project-title";
        title.textContent = `Připomenutí #${item.reminder_number || "?"}: ${item.summary || item.title || ""}`;
        const badge = document.createElement("span");
        badge.className = "project-priority bad";
        badge.textContent = item.priority || "urgent";
        head.appendChild(title);
        head.appendChild(badge);
        const meta = document.createElement("div");
        meta.className = "project-meta";
        meta.textContent = `${item.created_at || ""} | ${item.size_bytes || 0} B | ${item.status || "open"}`;
        const body = document.createElement("div");
        body.className = "urgent-reminder-body";
        body.textContent = urgentReminderBodyText(item);
        const actions = document.createElement("div");
        actions.className = "project-flags";
        const doneBtn = document.createElement("button");
        doneBtn.type = "button";
        doneBtn.className = "reminder-done";
        doneBtn.textContent = "Splněno";
        doneBtn.disabled = !item.reminder_number;
        doneBtn.addEventListener("click", () => markUrgentReminderDone(item.reminder_number, doneBtn));
        actions.appendChild(doneBtn);
        card.appendChild(head);
        card.appendChild(meta);
        card.appendChild(body);
        card.appendChild(actions);
        urgentRemindersList.appendChild(card);
      });
    }

    function urgentReminderBodyText(item) {
      return item.body_text || item.summary || item.title || "";
    }

    async function openCommandCheatsheetModal() {
      commandCheatsheetModal.classList.remove("hidden");
      commandCheatsheetStatus.textContent = "Načítám pamatováček...";
      commandCheatsheetList.innerHTML = "";
      try {
        const data = await fetchJson("/api/command-cheatsheet");
        if (!data.ok) throw new Error(data.message || "Pamatováček není dostupný.");
        renderCommandCheatsheet(data);
        commandCheatsheetCloseBtn.focus();
      } catch (err) {
        recordFrontendError(err);
        commandCheatsheetStatus.textContent = `Chyba načtení pamatováčku: ${err}`;
      }
    }

    function closeCommandCheatsheetModal() {
      commandCheatsheetModal.classList.add("hidden");
    }

    function renderCommandCheatsheet(data) {
      const sections = Array.isArray(data.sections) ? data.sections : [];
      commandCheatsheetStatus.textContent = data.message || "Pamatováček je načtený pouze pro čtení.";
      commandCheatsheetList.innerHTML = "";
      sections.forEach((section) => {
        const sectionCard = document.createElement("div");
        sectionCard.className = "command-cheatsheet-section";
        const heading = document.createElement("h3");
        heading.textContent = section.title || "Příkazy";
        sectionCard.appendChild(heading);
        const items = Array.isArray(section.items) ? section.items : [];
        items.forEach((item) => {
          const row = document.createElement("div");
          row.className = "command-cheatsheet-row";
          const command = document.createElement("div");
          command.className = "command-cheatsheet-command";
          command.textContent = item.command || "";
          const explanation = document.createElement("div");
          explanation.className = "command-cheatsheet-explanation";
          explanation.textContent = item.explanation || "";
          row.appendChild(command);
          row.appendChild(explanation);
          sectionCard.appendChild(row);
        });
        commandCheatsheetList.appendChild(sectionCard);
      });
    }

	    function renderQuickNotes(data) {
      const counts = data.counts || {};
      quickNotesStatus.textContent = data.ok
        ? `${counts.active || 0} aktivních QN. ${data.message || ""}`
        : (data.message || "Quick Notes nejdou načíst.");
      quickNotesList.innerHTML = "";
      const notes = data.notes || [];
      if (!notes.length) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = data.inbox_exists ? "Žádné aktivní QN." : "Inbox zatím není synchronizovaný na Mac.";
        quickNotesList.appendChild(empty);
        return;
      }
      notes.forEach((note) => {
        const card = document.createElement("div");
        card.className = "project-card";
        const head = document.createElement("div");
        head.className = "project-head";
        const title = document.createElement("div");
        title.className = "project-title";
        title.textContent = `QN #${note.note_number || "?"}: ${note.snippet || note.title || ""}`;
        const badge = document.createElement("span");
        badge.className = "project-priority";
        badge.textContent = note.category || "inbox";
        head.appendChild(title);
        head.appendChild(badge);
        const meta = document.createElement("div");
        meta.className = "project-meta";
        meta.textContent = `${note.created_at || ""} | ${note.size_bytes || 0} B`;
        const triage = document.createElement("div");
        triage.className = "project-next";
        triage.textContent = quickNoteTriageLine(note.triage || {});
        const safety = document.createElement("div");
        safety.className = "project-meta";
        safety.textContent = (note.triage && note.triage.safety_note) || "";
        const actions = document.createElement("div");
        actions.className = "project-flags";
        const detailBtn = document.createElement("button");
        detailBtn.className = "secondary";
        detailBtn.type = "button";
        detailBtn.textContent = "Detail";
        const detail = document.createElement("div");
        detail.className = "project-detail quick-note-detail hidden";
        detailBtn.addEventListener("click", () => loadQuickNoteDetail(note, detail, detailBtn));
        actions.appendChild(detailBtn);
        card.appendChild(head);
        card.appendChild(meta);
        card.appendChild(triage);
        if (safety.textContent) card.appendChild(safety);
        card.appendChild(actions);
        card.appendChild(detail);
        quickNotesList.appendChild(card);
      });
    }

    function quickNoteTriageLine(triage) {
      const classification = triage.classification || "Nezařazeno";
      const next = triage.suggested_next_step || "Přečíst detail a ručně rozhodnout.";
      return `Klasifikace: ${classification}. Další krok: ${next}`;
    }

    async function loadQuickNoteDetail(note, detailNode, button) {
      if (!note.note_number) {
        detailNode.textContent = "QN nemá platné číslo.";
        detailNode.classList.remove("hidden");
        return;
      }
      if (detailNode.dataset.loaded === "true") {
        const isHidden = detailNode.classList.toggle("hidden");
        button.textContent = isHidden ? "Detail" : "Zavřít detail";
        return;
      }
      button.disabled = true;
      button.textContent = "Načítám...";
      detailNode.classList.remove("hidden");
      detailNode.textContent = "Načítám detail QN...";
      try {
        const data = await fetchJson(`/api/quick-notes/detail?note_number=${encodeURIComponent(note.note_number)}`);
        detailNode.innerHTML = "";
        const status = document.createElement("div");
        status.className = "project-meta";
        status.textContent = data.ok
          ? `${data.created_at || ""} | ${data.size_bytes || 0} B${data.truncated ? " | zkráceno" : ""}`
          : (data.message || "Detail QN se nepodařilo načíst.");
        const triage = document.createElement("div");
        triage.className = "project-next";
        triage.textContent = quickNoteTriageLine(data.triage || {});
        const safety = document.createElement("div");
        safety.className = "project-meta";
        safety.textContent = (data.triage && data.triage.safety_note) || "";
        const pre = document.createElement("pre");
        pre.textContent = data.body_text || data.message || "";
        detailNode.appendChild(status);
        detailNode.appendChild(triage);
        if (safety.textContent) detailNode.appendChild(safety);
        detailNode.appendChild(pre);
        detailNode.dataset.loaded = "true";
        button.textContent = "Zavřít detail";
      } catch (err) {
        detailNode.textContent = `Chyba načtení detailu QN: ${err}`;
        button.textContent = "Detail";
      } finally {
        button.disabled = false;
      }
    }

    function projectMatchesFilter(project, filter) {
      const priority = String(project.priority || "");
      const flags = project.flags || [];
      const haystack = `${project.status || ""} ${project.next_step || ""}`.toLocaleLowerCase("cs-CZ");
      const category = project.category || "project";
      const lifecycle = project.lifecycle || "active";
      if (filter === "archived") return category === "project" && lifecycle === "archived";
      if (lifecycle === "archived") return false;
      if (filter === "projects") return category === "project";
      if (filter === "tools") return category === "tool";
      if (filter === "infrastructure") return category === "infrastructure";
	      if (filter === "priority1") return priority === "1" || priority === "A1+";
	      if (filter === "remind") return flags.includes("připomenout");
	      if (filter === "needs_attention") return Boolean(project.needs_attention);
	      if (filter === "waiting") {
	        return flags.includes("čeká na retest")
	          || flags.includes("blokováno")
	          || (project.management_flags || []).includes("čeká na Mílu")
	          || haystack.includes("čeká")
	          || haystack.includes("ceka")
          || haystack.includes("rozhodnout")
          || haystack.includes("otestovat")
          || haystack.includes("retest");
      }
      return true;
    }

    function renderProjects(projects, filter) {
      projectsList.innerHTML = "";
      document.querySelectorAll("[data-project-filter]").forEach((button) => {
        button.classList.toggle("active", button.dataset.projectFilter === filter);
      });
      const filtered = (projects || []).filter((project) => projectMatchesFilter(project, filter));
      if (!filtered.length) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = "Žádná položka pro tento filtr.";
        projectsList.appendChild(empty);
        return;
      }
	      filtered.forEach((project) => {
	        const card = document.createElement("div");
	        card.className = "project-card";
	        if (project.needs_attention) card.classList.add("needs-attention");
	        const head = document.createElement("div");
        head.className = "project-head";
        const title = document.createElement("div");
        title.className = "project-title";
        title.textContent = project.name || "Položka bez názvu";
        const priority = document.createElement("span");
        priority.className = "project-priority";
        priority.textContent = project.priority
          ? `P ${project.priority}`
          : (project.level || project.category_label || project.category || "?");
        head.appendChild(title);
        head.appendChild(priority);
        const status = document.createElement("div");
        status.className = "project-meta";
        status.textContent = project.summary || project.status || "";
	        const next = document.createElement("div");
	        next.className = "project-next";
        const nextLabel = project.category === "tool"
          ? "Bezpečnostní rozsah"
          : project.category === "infrastructure"
            ? "Pomáhá"
            : "Další krok";
	        next.textContent = project.next_step ? `${nextLabel}: ${project.next_step}` : `${nextLabel} není uveden.`;
	        const management = document.createElement("div");
	        management.className = project.needs_attention ? "project-next" : "project-meta";
	        management.textContent = project.management_reason || "";
	        const flags = document.createElement("div");
	        flags.className = "project-flags";
        const categoryFlag = document.createElement("span");
        categoryFlag.className = "project-flag";
        categoryFlag.textContent = project.category_label || project.category || "Project";
        flags.appendChild(categoryFlag);
        if (project.lifecycle_label) {
          const lifecycleFlag = document.createElement("span");
          lifecycleFlag.className = "project-flag";
          lifecycleFlag.textContent = project.lifecycle_label;
          flags.appendChild(lifecycleFlag);
        }
	        (project.flags || []).forEach((flag) => {
	          const node = document.createElement("span");
	          node.className = "project-flag";
	          node.textContent = flag;
	          flags.appendChild(node);
	        });
	        (project.management_flags || []).forEach((flag) => {
	          const node = document.createElement("span");
	          node.className = `project-flag ${project.needs_attention ? "attention" : ""}`;
	          node.textContent = flag;
	          flags.appendChild(node);
	        });
        const toggle = document.createElement("button");
        toggle.className = "secondary";
        toggle.type = "button";
        toggle.textContent = "Detail";
        const detail = document.createElement("div");
        detail.className = "project-detail hidden";
        appendProjectDetail(detail, "Naposledy práce", project.last_worked || "");
        (project.detail_fields || []).forEach((field) => {
          appendProjectDetail(detail, field.label || "", field.value || "");
        });
        toggle.addEventListener("click", () => {
          const hidden = detail.classList.toggle("hidden");
          toggle.textContent = hidden ? "Detail" : "Sbalit";
        });
        const actions = document.createElement("div");
        actions.className = "project-flags";
        actions.appendChild(toggle);
        if (project.category === "project") {
          const lifecycleButton = document.createElement("button");
          lifecycleButton.className = "secondary";
          lifecycleButton.type = "button";
          const archived = (project.lifecycle || "active") === "archived";
          lifecycleButton.textContent = archived ? "Obnovit" : "Archivovat";
          lifecycleButton.addEventListener("click", () => {
            setProjectLifecycle(project, archived ? "active" : "archived", lifecycleButton);
          });
          actions.appendChild(lifecycleButton);
        }
        card.appendChild(head);
	        card.appendChild(status);
	        card.appendChild(next);
	        if (management.textContent) card.appendChild(management);
	        if (project.lifecycle_label || (project.flags || []).length || (project.management_flags || []).length) card.appendChild(flags);
        card.appendChild(actions);
        card.appendChild(detail);
        projectsList.appendChild(card);
      });
    }

    async function setProjectLifecycle(project, lifecycle, button) {
      const name = project.name || "";
      if (!name) return;
      const archive = lifecycle === "archived";
      const ok = window.confirm(
        `${archive ? "Archivovat" : "Obnovit"} projekt?

${name}

` +
        "Akce pouze změní sloupec Rezim v ACTIVE_PROJECTS.md a před změnou vytvoří lokální zálohu."
      );
      if (!ok) return;
      const originalText = button ? button.textContent : "";
      if (button) button.disabled = true;
      if (button) button.textContent = "Ukládám...";
      projectsStatus.textContent = archive ? "Archivuji projekt..." : "Obnovuji projekt...";
      try {
        const data = await postJson("/api/projects/lifecycle", {
          project_name: name,
          lifecycle,
          confirmed: true
        });
        if (!data.ok) {
          projectsStatus.textContent = data.message || "Změna režimu projektu se nepodařila.";
          return;
        }
        const status = data.projects_status || {};
        currentProjects = status.items || status.projects || [];
        renderProjects(currentProjects, currentProjectFilter);
        renderProjectsStatusLine(status);
        refreshProjectsSummary();
      } catch (err) {
        recordFrontendError(err);
        projectsStatus.textContent = `Chyba změny režimu projektu: ${err}`;
      } finally {
        if (button) button.disabled = false;
        if (button) button.textContent = originalText || (archive ? "Archivovat" : "Obnovit");
      }
    }

    function appendProjectDetail(parent, label, value) {
      if (!value) return;
      const row = document.createElement("div");
      row.className = "project-meta";
      row.textContent = `${label}: ${value}`;
      parent.appendChild(row);
    }

    async function openRemindersModal() {
      remindersModal.classList.remove("hidden");
      remindersStatus.textContent = "Načítám připomínky...";
      remindersList.innerHTML = "";
      try {
        const data = await fetchJson("/api/reminders");
        renderReminders(data);
      } catch (err) {
        recordFrontendError(err);
        remindersStatus.textContent = `Chyba načtení připomínek: ${err}`;
      }
    }

    function closeRemindersModal() {
      remindersModal.classList.add("hidden");
      maybeReturnToJanicka("reminders");
    }

    function renderReminders(data) {
      const counts = data.counts || {};
      remindersStatus.textContent = data.ok
        ? `${counts.open || 0} otevřené; ${counts.active || 0} ve startovním okně do ${data.startup_window_days || 14} dnů.`
        : (data.message || "Připomínky nejdou načíst.");
      remindersList.innerHTML = "";
      renderReminderConflicts(data.conflicts || []);
      const groups = data.groups || {};
      const order = [
        ["overdue", "Prošlé"],
        ["today", "Dnes"],
        ["soon", "Do 14 dnů"],
        ["later", "Později"],
        ["undated", "Bez data"]
      ];
      let rendered = 0;
      order.forEach(([key, label]) => {
        const items = groups[key] || [];
        if (!items.length) return;
        rendered += items.length;
        const group = document.createElement("div");
        group.className = "reminder-group";
        const heading = document.createElement("h3");
        heading.textContent = `${label} (${items.length})`;
        group.appendChild(heading);
        items.forEach((item) => {
          const actionId = item.reminder_ref || item.id || "";
          const card = document.createElement("div");
          card.className = "reminder-card";
          const head = document.createElement("div");
          head.className = "reminder-card-head";
          const title = document.createElement("div");
          title.className = "reminder-title";
          title.textContent = item.title || item.id || "Připomínka bez názvu";
          const actions = document.createElement("div");
          actions.className = "reminder-actions";
          const sourceBtn = document.createElement("button");
          sourceBtn.type = "button";
          sourceBtn.className = "secondary";
          sourceBtn.textContent = "Zdroj";
          sourceBtn.disabled = !actionId;
          const doneBtn = document.createElement("button");
          doneBtn.type = "button";
          doneBtn.className = "reminder-done";
          doneBtn.textContent = "Splněno";
          doneBtn.disabled = !actionId;
          doneBtn.addEventListener("click", () => markReminderDone(actionId, doneBtn));
          actions.appendChild(sourceBtn);
          actions.appendChild(doneBtn);
          const meta = document.createElement("div");
          meta.className = "reminder-meta";
          const due = item.due_date ? `deadline ${item.due_date}` : "bez data";
          const amount = item.amount_due ? ` | částka ${item.amount_due}` : "";
          meta.textContent = `${due}${amount} | priorita ${item.priority || "nezadaná"} | zdroj ${item.source_type || "nezadaný"}`;
          const amountNote = document.createElement("div");
          amountNote.className = "reminder-meta";
          amountNote.textContent = item.amount_note || "";
          const id = document.createElement("div");
          id.className = "reminder-meta";
          id.textContent = `id: ${item.id || ""}`;
          const sourceDetail = document.createElement("div");
          sourceDetail.className = "reminder-source hidden";
          sourceBtn.addEventListener("click", () => loadReminderSource(actionId, sourceDetail, sourceBtn));
          head.appendChild(title);
          head.appendChild(actions);
          card.appendChild(head);
          card.appendChild(meta);
          if (item.amount_note) card.appendChild(amountNote);
          card.appendChild(id);
          card.appendChild(sourceDetail);
          group.appendChild(card);
        });
        remindersList.appendChild(group);
      });
      if (!rendered) {
        const empty = document.createElement("div");
        empty.className = "status-line";
        empty.textContent = "Žádné otevřené připomínky.";
        remindersList.appendChild(empty);
      }
    }

    function renderReminderConflicts(conflicts) {
      conflicts.forEach((conflict) => {
        const box = document.createElement("div");
        box.className = "reminder-conflict";
        const title = document.createElement("div");
        title.className = "reminder-conflict-title";
        title.textContent = `Konflikt plateb: ${conflict.asset || "stejná věc"} | krytí od ${conflict.coverage_start || "nezjištěno"}`;
        const message = document.createElement("div");
        message.className = "reminder-meta";
        message.textContent = conflict.message || "Nekonat platbu bez porovnání.";
        box.appendChild(title);
        box.appendChild(message);
        (conflict.items || []).forEach((item) => {
          const row = document.createElement("div");
          row.className = "reminder-conflict-item";
          const summary = document.createElement("div");
          summary.className = "reminder-meta";
          const amount = item.amount_due ? ` | částka ${item.amount_due}` : "";
          summary.textContent = `${item.title || item.id || "Připomínka"} | deadline ${item.due_date || "bez data"}${amount} | zdroj ${item.source_type || "nezadaný"}`;
          const amountNote = document.createElement("div");
          amountNote.className = "reminder-meta";
          amountNote.textContent = item.amount_note || "";
          const note = document.createElement("div");
          note.className = "reminder-meta";
          note.textContent = item.conflict_note || "";
          const sourceBtn = document.createElement("button");
          sourceBtn.type = "button";
          sourceBtn.className = "secondary";
          sourceBtn.textContent = "Zdroj";
          sourceBtn.disabled = !item.reminder_ref;
          const cancelBtn = document.createElement("button");
          cancelBtn.type = "button";
          cancelBtn.className = "secondary";
          cancelBtn.textContent = "Uzavřít jako zrušené";
          cancelBtn.disabled = !item.reminder_ref;
          const detail = document.createElement("div");
          detail.className = "reminder-source hidden";
          sourceBtn.addEventListener("click", () => loadReminderSource(item.reminder_ref || "", detail, sourceBtn));
          cancelBtn.addEventListener("click", () => cancelPaymentReminder(item.reminder_ref || "", cancelBtn));
          row.appendChild(summary);
          if (item.amount_note) row.appendChild(amountNote);
          if (item.conflict_note) row.appendChild(note);
          row.appendChild(sourceBtn);
          row.appendChild(cancelBtn);
          row.appendChild(detail);
          box.appendChild(row);
        });
        remindersList.appendChild(box);
      });
    }

    async function cancelPaymentReminder(reminderId, button) {
      if (!reminderId) return;
      const confirmed = window.confirm(
        "Uzavřít tuto platební připomínku jako zrušenou? Jako důkaz se připojí poslední uložený e-mail z EmailArchiveVault."
      );
      if (!confirmed) return;
      const originalText = button ? button.textContent : "";
      if (button) {
        button.disabled = true;
        button.textContent = "Uzavírám...";
      }
      remindersStatus.textContent = "Uzavírám připomínku a připojuji e-mailový důkaz...";
      try {
        const result = await postJson("/api/reminders/cancel-payment", {
          reminder_id: reminderId,
          evidence_archive_id: "latest",
          reason: "Pojišťovna akceptovala odstoupení od duplicitní nebo nevýhodné smlouvy."
        });
        remindersStatus.textContent = result.message || (result.ok ? "Připomínka byla uzavřena." : "Připomínku se nepodařilo uzavřít.");
        if (result.reminders) renderReminders(result.reminders);
        await refresh({silent: true, includeSecondary: false});
      } catch (err) {
        remindersStatus.textContent = `Chyba uzavření připomínky: ${err}`;
        if (button) {
          button.disabled = false;
          button.textContent = originalText || "Uzavřít jako zrušené";
        }
      }
    }

    async function loadReminderSource(reminderId, detailNode, button) {
      if (!reminderId) return;
      if (!detailNode.classList.contains("hidden") && detailNode.dataset.loaded === "1") {
        detailNode.classList.add("hidden");
        button.textContent = "Zdroj";
        return;
      }
      button.disabled = true;
      button.textContent = "Načítám...";
      detailNode.classList.remove("hidden");
      detailNode.textContent = "Načítám zdroj read-only...";
      try {
        const result = await postJson("/api/reminders/source", {reminder_id: reminderId});
        renderReminderSource(result, detailNode);
        detailNode.dataset.loaded = "1";
        button.textContent = "Skrýt zdroj";
      } catch (err) {
        detailNode.textContent = `Chyba načtení zdroje: ${err}`;
        button.textContent = "Zdroj";
      } finally {
        button.disabled = false;
      }
    }

    function renderReminderSource(result, detailNode) {
      detailNode.innerHTML = "";
      const status = document.createElement("div");
      status.className = "reminder-source-row";
      status.textContent = result.message || (result.ok ? "Zdroj načten." : "Zdroj se nepodařilo načíst.");
      detailNode.appendChild(status);
      if ((result.kind === "email" || result.kind === "email_archive") && result.email) {
        renderReminderEmailSource(result.email, detailNode, result.kind);
      } else if (result.kind === "document" && result.document) {
        renderReminderDocumentSource(result.document, detailNode);
      } else {
        renderReminderGenericSource(result, detailNode);
      }
    }

    function appendSourceRow(parent, label, value) {
      if (!value) return;
      const row = document.createElement("div");
      row.className = "reminder-source-row";
      row.textContent = `${label}: ${value}`;
      parent.appendChild(row);
    }

    function appendSourcePre(parent, text) {
      if (!text) return;
      const pre = document.createElement("pre");
      pre.textContent = text;
      parent.appendChild(pre);
    }

    function renderReminderEmailSource(email, detailNode, kind = "email") {
      const isArchive = kind === "email_archive" || email.provider === "archive";
      appendSourceRow(detailNode, isArchive ? "Uložený e-mail" : "Předmět", email.subject || "");
      appendSourceRow(detailNode, "Od", email.sender || "");
      appendSourceRow(detailNode, "Datum", email.date || "");
      const sourceText = isArchive
        ? `EmailArchiveVault / ${email.uid || ""}`
        : `${email.provider || ""} / ${email.folder || ""} / UID ${email.uid || ""}`;
      appendSourceRow(detailNode, "Zdroj", sourceText);
      appendSourcePre(detailNode, email.body_text || "");
      const attachments = email.attachments || [];
      if (attachments.length) {
        appendSourceRow(
          detailNode,
          "Přílohy",
          attachments.map((item) => `${item.filename || "(bez názvu)"} | ${item.content_type || ""} | ${item.size_bytes || 0} B${item.stored_path ? " | " + item.stored_path : ""}`).join("; ")
        );
      }
      const vaultAttachments = email.vault_attachments || [];
      vaultAttachments.forEach((item) => {
        appendSourceRow(
          detailNode,
          "Uloženo ve vaultu",
          `${item.title || item.filename || "Příloha"} | ${item.reading_status_label || ""}`
        );
        if (item.can_open && item.document_ref) {
          const openBtn = document.createElement("button");
          openBtn.type = "button";
          openBtn.className = "secondary";
          openBtn.textContent = "Otevřít uloženou přílohu";
          openBtn.addEventListener("click", () => openReminderDocument(item.document_ref, openBtn));
          detailNode.appendChild(openBtn);
        }
      });
    }

    function renderReminderDocumentSource(documentInfo, detailNode) {
      appendSourceRow(detailNode, "Dokument", documentInfo.title || documentInfo.document_id || "");
      appendSourceRow(detailNode, "Soubor", documentInfo.original_filename || "");
      appendSourceRow(detailNode, "Oblast", documentInfo.domain || "");
      appendSourceRow(detailNode, "Typ", documentInfo.document_type || "");
      appendSourceRow(detailNode, "Protistrana", documentInfo.counterparty || "");
      appendSourceRow(detailNode, "Vazba", documentInfo.related_asset || "");
      appendSourceRow(detailNode, "Stav čtení", documentInfo.reading_status_label || "");
      const paymentOptions = documentInfo.payment_options || [];
      if (paymentOptions.length) {
        appendSourceRow(
          detailNode,
          "Platební varianty",
          paymentOptions.map((item) => `${item.label || "Varianta"}: ${item.amount || ""}`).join("; ")
        );
        paymentOptions.forEach((item) => {
          if (item.note) appendSourceRow(detailNode, item.label || "Varianta", item.note);
        });
      }
      appendSourcePre(detailNode, documentInfo.snippet || "");
      const contexts = documentInfo.due_contexts || [];
      contexts.forEach((item) => {
        appendSourcePre(detailNode, `${item.date || ""} | ${item.type || ""} | ${item.confidence || ""}
${item.context || ""}`);
      });
      if (documentInfo.can_open_pdf && documentInfo.document_ref) {
        const openBtn = document.createElement("button");
        openBtn.type = "button";
        openBtn.className = "secondary";
        openBtn.textContent = "Otevřít PDF";
        openBtn.addEventListener("click", () => openReminderDocument(documentInfo.document_ref, openBtn));
        detailNode.appendChild(openBtn);
      }
    }

    function renderReminderGenericSource(result, detailNode) {
      const source = result.source || {};
      appendSourceRow(detailNode, "Typ", source.type || "");
      appendSourceRow(detailNode, "UID", source.uid || "");
      appendSourceRow(detailNode, "Datum", source.date || "");
      appendSourceRow(detailNode, "Odesílatel", source.sender || "");
      appendSourcePre(detailNode, result.notes || "");
      const links = result.links || [];
      if (links.length) {
        appendSourceRow(detailNode, "Odkazy", links.map((item) => `${item.domain || ""} (${item.count || "1"})`).join("; "));
      }
    }

    function openReminderDocument(documentId, button) {
      openDocumentReaderWindow(documentId, remindersStatus, button);
    }

    async function markReminderDone(reminderId, button) {
      if (!reminderId) return;
      if (!window.confirm("Označit tuto připomínku jako splněnou?")) {
        return;
      }
      button.disabled = true;
      remindersStatus.textContent = "Označuji připomínku jako splněnou...";
      try {
        const result = await postJson("/api/reminders/done", {reminder_id: reminderId});
        remindersStatus.textContent = result.message || "Hotovo.";
        const fresh = await fetchJson("/api/reminders");
        renderReminders(fresh);
        await refresh();
      } catch (err) {
        remindersStatus.textContent = `Chyba uložení připomínky: ${err}`;
      } finally {
        button.disabled = false;
      }
    }

    async function markUrgentReminderDone(reminderNumber, button) {
      if (!reminderNumber) return;
      if (!window.confirm("Označit toto důležité připomenutí jako splněné?")) {
        return;
      }
      button.disabled = true;
      urgentRemindersStatus.textContent = "Označuji důležité připomenutí jako splněné...";
      try {
        const result = await postJson("/api/urgent-reminders/done", {reminder_number: reminderNumber});
        urgentRemindersStatus.textContent = result.message || "Hotovo.";
        const fresh = await fetchJson("/api/urgent-reminders/status");
        renderUrgentReminders(fresh);
        renderUrgentReminderAlert(fresh);
        await refresh({silent: true, includeSecondary: false});
      } catch (err) {
        urgentRemindersStatus.textContent = `Chyba uložení důležité připomínky: ${err}`;
      } finally {
        button.disabled = false;
      }
    }

    function webAppTargetUrl(app) {
      try {
        const target = new URL(app.url, window.location.href);
        if (!["https:", "http:"].includes(target.protocol)) return "";
        if (app.kind === "GitHub Pages") target.searchParams.set("cockpit_cache", String(Date.now()));
        return target.href;
      } catch (_) { return ""; }
    }

    function renderWebApps(apps) {
      webAppsList.innerHTML = "";
      apps.forEach((app) => {
        const card = document.createElement("div");
        card.className = "app-card";
        const text = document.createElement("div");
        const title = document.createElement("div");
        title.className = "app-title";
        title.textContent = app.title || "";
        const description = document.createElement("div");
        description.className = "app-description";
        description.textContent = app.description || "";
        const kind = document.createElement("div");
        kind.className = "app-kind";
        kind.textContent = app.kind || "";
        const targetUrl = app.launch_type !== "desktop" && app.id !== "scandocu" ? webAppTargetUrl(app) : "";
        const link = document.createElement(targetUrl ? "a" : "button");
        link.className = "button-link";
        link.textContent = "Otevřít";
        if (targetUrl) {
          link.href = targetUrl;
          link.target = "_blank";
          link.rel = "noopener";
        } else {
          link.type = "button";
          link.addEventListener("click", () => openWebApp(app));
        }
        text.appendChild(title);
        text.appendChild(description);
        text.appendChild(kind);
        card.appendChild(text);
        card.appendChild(link);
        webAppsList.appendChild(card);
      });
    }

    function openJanickaModal() {
      janickaReturnBtn.classList.add("hidden");
      janickaModal.classList.remove("hidden");
    }

    function openCaminoFilm() {
      caminoFilmModal.classList.remove("hidden");
      caminoFilmLibrary.open();
    }

    function closeCaminoFilm() {
      if (!caminoFilmEditor.canClose()) return;
      caminoFilmWindow.reset();
      caminoFilmLibrary.close();
      caminoFilmModal.classList.add("hidden");
    }

    function closeJanickaModal() {
      janickaModal.classList.add("hidden");
    }

    let janickaReturnModal = "";

    function armJanickaModalReturn(modalName) {
      janickaReturnModal = modalName || "";
    }

    function maybeReturnToJanicka(modalName) {
      if (janickaReturnModal !== modalName) return;
      janickaReturnModal = "";
      window.setTimeout(openJanickaModal, 0);
    }

    function showJanickaReturnButton() {
      janickaReturnBtn.classList.remove("hidden");
    }

    function focusDocumentSearchForJanicka(message) {
      closeJanickaModal();
      cockpitDialogs.sync();
      showJanickaReturnButton();
      documentSearchInput.scrollIntoView({behavior: "smooth", block: "center"});
      documentSearchInput.focus();
      if (message) {
        documentSearchStatus.textContent = message;
      }
    }

    function openJanickaFamilyModal() {
      closeJanickaModal();
      janickaFamilyStatus.textContent = "Vyber, co chceš otevřít.";
      janickaFamilyModal.classList.remove("hidden");
    }

    function closeJanickaFamilyModal() {
      janickaFamilyModal.classList.add("hidden");
      openJanickaModal();
    }

    function openJanickaFamilyOrganizer() {
      janickaFamilyStatus.textContent = "Otevírám rodinný výběr videí a fotek...";
      openCatalogAppById("family-video-organizer");
    }

    function openJanickaFamilyProjects() {
      janickaFamilyModal.classList.add("hidden");
      armJanickaModalReturn("projects");
      openProjectsModal();
    }

    async function openCatalogAppById(appId) {
      try {
        const res = await fetch("/api/web-apps");
        const data = await res.json();
        const apps = Array.isArray(data.apps) ? data.apps : [];
        const app = apps.find((item) => item && item.id === appId);
        if (!app) {
          showMessage(`Aplikaci ${appId} se nepodařilo najít v katalogu.`);
          return;
        }
        openWebApp(app);
      } catch (err) {
        recordFrontendError(err);
        showMessage(`Chyba otevření aplikace: ${err}`);
      }
    }

    async function openDesktopApp(app) {
      if (!app || !app.id) return;
      showMessage(`Spouštím ${app.title || "desktopovou aplikaci"}...`);
      try {
        const data = await postJson("/api/desktop-apps/open", {app_id: app.id});
        showMessage(data.message || (data.ok ? "Aplikace se spouští." : "Aplikaci se nepodařilo spustit."));
      } catch (err) {
        recordFrontendError(err);
        showMessage(`Chyba spuštění aplikace: ${err}`);
      }
    }

    function openWebApp(app) {
      if (!app) return;
      if (app.launch_type === "desktop") {
        openDesktopApp(app);
        return;
      }
      if (!app.url) return;
      if (app.id === "scandocu") {
          openScanDocu();
        return;
      }
      const targetUrl = webAppTargetUrl(app);
      if (!targetUrl) { showMessage("Aplikace nemá platnou webovou adresu."); return; }
      // Async catalog shortcuts may lose user activation. Always retain a native link.
      showMessage("Pokud se aplikace neotevřela, otevři ji odkazem níže.", targetUrl);
      try { window.open(targetUrl, "_blank", "noopener"); }
      catch (err) { recordFrontendError(err); }
    }

    function openEmailHub() {
      emailHubModal.classList.remove("hidden");
    }

    function closeEmailHub() {
      emailHubModal.classList.add("hidden");
      maybeReturnToJanicka("emailHub");
    }

    function openEmailPage(path, windowName) {
      closeEmailHub();
      const emailWindow = window.open(
        path,
        windowName,
        "popup=yes,width=1280,height=880,left=120,top=70"
      );
      if (emailWindow) {
        emailWindow.focus();
      } else {
        showMessage("Prohlížeč zablokoval nové okno. Použij odkaz níže.", path);
      }
    }

    function openEmailProcessing() {
      openEmailPage("/email-processing/", "SamanthaEmailProcessing");
    }

    function openEmailArchive() {
      openEmailPage("/email-archive/", "SamanthaEmailArchive");
    }

    async function openDocumentsPanel() {
      selectCockpitMainArea("dokumenty");
      await loadDocumentReviewReport();
    }

    janickaBtn.addEventListener("click", openJanickaModal);
    caminoFilmBtn.addEventListener("click", openCaminoFilm);
    caminoFilmCloseBtn.addEventListener("click", closeCaminoFilm);
    caminoFilmModal.addEventListener("click", (event) => {
      if (event.target === caminoFilmModal) closeCaminoFilm();
    });
    janickaCloseBtn.addEventListener("click", closeJanickaModal);
    janickaFindDocumentBtn.addEventListener("click", () => focusDocumentSearchForJanicka("Zadej, co chceš najít. Po otevření detailu lze dokument přečíst, otevřít nebo vytisknout."));
    janickaR2ChatBtn.addEventListener("click", () => {
      const r2Window = window.open(
        "/r2-adam/",
        "SamanthaR2Adam",
        "popup=yes,width=980,height=900,left=150,top=60"
      );
      if (r2Window) {
        r2Window.focus();
      } else {
        window.location.href = "/r2-adam/";
      }
    });
    janickaPrintDocumentBtn.addEventListener("click", () => focusDocumentSearchForJanicka("Najdi dokument k tisku a v jeho detailu použij tlačítko Tisknout."));
    janickaEmailBtn.addEventListener("click", () => {
      armJanickaModalReturn("emailHub");
      closeJanickaModal();
      openEmailHub();
    });
    janickaLekarnaBtn.addEventListener("click", () => {
      openCatalogAppById("lekarna");
    });
    janickaFamilyBtn.addEventListener("click", openJanickaFamilyModal);
    janickaRemindersBtn.addEventListener("click", () => {
      armJanickaModalReturn("reminders");
      closeJanickaModal();
      openRemindersModal();
    });
    janickaRecoveryBtn.addEventListener("click", () => {
      armJanickaModalReturn("recovery");
      closeJanickaModal();
      openRecoveryModal();
    });
    janickaWebAppsBtn.addEventListener("click", () => {
      armJanickaModalReturn("webApps");
      closeJanickaModal();
      openWebAppsModal();
    });
    janickaProjectsBtn.addEventListener("click", () => {
      armJanickaModalReturn("projects");
      closeJanickaModal();
      openProjectsModal();
    });
    janickaCookbookBtn.addEventListener("click", () => {
      const cookbookWindow = window.open(
        "/janicka-kucharka/",
        "SamanthaJanickaCookbook",
        "popup=yes,width=920,height=900,left=160,top=60"
      );
      if (cookbookWindow) {
        cookbookWindow.focus();
      } else {
        window.location.href = "/janicka-kucharka/";
      }
    });
    janickaReturnBtn.addEventListener("click", openJanickaModal);
    janickaFamilyCloseBtn.addEventListener("click", closeJanickaFamilyModal);
    janickaFamilyOrganizerBtn.addEventListener("click", openJanickaFamilyOrganizer);
    janickaFamilyProjectsBtn.addEventListener("click", openJanickaFamilyProjects);
    humanAdamOpenBtn.addEventListener("click", () => { window.location.href = "/human-adam/"; });
    refreshBtn.addEventListener("click", refresh);
    serviceBtn.addEventListener("click", () => {
      selectCockpitMainArea("servis");
      refreshAwakeMode();
    });
    documentsBtn.addEventListener("click", openDocumentsPanel);
	    dashboardTerminalBtn.addEventListener("click", () => postAction("/api/terminal/open", dashboardTerminalBtn));
		    dashboardQuantitativeBtn.addEventListener("click", openQuantitativeModal);
    dashboardProjectAuditBtn.addEventListener("click", openProjectAuditModal);
		    dashboardQuickNotesBtn.addEventListener("click", openQuickNotesModal);
    urgentReminderAlertBtn.addEventListener("click", openUrgentRemindersModal);
		    dashboardRecoveryBtn.addEventListener("click", openRecoveryModal);
    dashboardCommandCheatsheetBtn.addEventListener("click", openCommandCheatsheetModal);
    recoveryCommandCheatsheetBtn.addEventListener("click", openCommandCheatsheetModal);
    dashboardDiagnosticsBtn.addEventListener("click", openDiagnosticsModal);
    dashboardOverall.addEventListener("click", openDiagnosticsModal);
    dashboardOverall.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        openDiagnosticsModal();
      }
    });
    dashboardRestartBtn.addEventListener("click", restartCockpit);
    awakeModeActions.addEventListener("click", (event) => {
      const button = event.target.closest("button[data-awake-mode-hours]");
      if (!button) return;
      startAwakeMode(button.dataset.awakeModeHours);
    });
    awakeModeStopBtn.addEventListener("click", stopAwakeMode);
    autosaveCleanupPreviewBtn.addEventListener("click", () => previewAutosaveCleanup(autosaveCleanupPreviewBtn));
    autosaveCleanupApplyBtn.addEventListener("click", applyAutosaveCleanup);
    dashboardSpeakBtn.addEventListener("click", speakDashboardStatus);
    dashboardSpeakSelectionBtn.addEventListener("pointerdown", captureSelectedSpeechText);
    dashboardSpeakSelectionBtn.addEventListener("mousedown", captureSelectedSpeechText);
    dashboardSpeakSelectionBtn.addEventListener("click", speakSelectedText);
    codexApprovalCopyConfirmationBtn.addEventListener("click", copyCodexApprovalConfirmation);
    codexApprovalOpenHumanAdamBtn.addEventListener("click", () => { window.location.href = "/human-adam/"; });
    codexApprovalClearBtn.addEventListener("click", clearCodexApprovalCard);
    document.getElementById("localAdamOpenBtn").addEventListener("click", () => openDesktopApp({id: "local-adam", title: "Lokální Adam"}));
			    webAppsBtn.addEventListener("click", openWebAppsModal);
    libraryBtn.addEventListener("click", openLibraryModal);
    document.getElementById("agentSupervisorRefreshBtn").addEventListener("click", window.SamanthaAgentSupervisor.refresh);
    window.SamanthaWorkspaceHousekeeping.init();
    familyCalendarBtn.addEventListener("click", openFamilyCalendarModal);
    projectsBtn.addEventListener("click", openProjectsModal);
    reviewReportBtn.addEventListener("click", loadDocumentReviewReport);
    remindersBtn.addEventListener("click", openRemindersModal);
    emailProcessingBtn.addEventListener("click", openEmailHub);
    emailHubCloseBtn.addEventListener("click", closeEmailHub);
    emailWorkBtn.addEventListener("click", openEmailProcessing);
    emailArchiveBtn.addEventListener("click", openEmailArchive);
	    remindersCloseBtn.addEventListener("click", closeRemindersModal);
		    quickNotesCloseBtn.addEventListener("click", closeQuickNotesModal);
    urgentRemindersCloseBtn.addEventListener("click", closeUrgentRemindersModal);
		    recoveryCloseBtn.addEventListener("click", closeRecoveryModal);
    commandCheatsheetCloseBtn.addEventListener("click", closeCommandCheatsheetModal);
    diagnosticsCloseBtn.addEventListener("click", closeDiagnosticsModal);
		    quantitativeCloseBtn.addEventListener("click", closeQuantitativeModal);
    projectAuditCloseBtn.addEventListener("click", closeProjectAuditModal);
    projectAuditSaveBtn.addEventListener("click", saveProjectAuditReport);
    remindersModal.addEventListener("click", (event) => {
      if (event.target === remindersModal) {
        closeRemindersModal();
      }
    });
    janickaModal.addEventListener("click", (event) => {
      if (event.target === janickaModal) {
        closeJanickaModal();
      }
    });
    janickaFamilyModal.addEventListener("click", (event) => {
      if (event.target === janickaFamilyModal) {
        closeJanickaFamilyModal();
      }
    });
    quantitativeModal.addEventListener("click", (event) => {
      if (event.target === quantitativeModal) {
        closeQuantitativeModal();
      }
    });
    projectAuditModal.addEventListener("click", (event) => {
      if (event.target === projectAuditModal) {
        closeProjectAuditModal();
      }
    });
    webAppsCloseBtn.addEventListener("click", closeWebAppsModal);
    webAppsModal.addEventListener("click", (event) => {
      if (event.target === webAppsModal) {
        closeWebAppsModal();
      }
    });
    emailHubModal.addEventListener("click", (event) => {
      if (event.target === emailHubModal) {
        closeEmailHub();
      }
    });
    libraryCloseBtn.addEventListener("click", closeLibraryModal);
    libraryAttachmentViewerCloseBtn.addEventListener("click", closeLibraryAttachmentViewer);
    libraryAttachmentViewerModal.addEventListener("click", (event) => {
      if (event.target === libraryAttachmentViewerModal) {
        closeLibraryAttachmentViewer();
      }
    });
    libraryAddUrlBtn.addEventListener("click", () => toggleLibraryAddMode("url"));
    libraryAddTextBtn.addEventListener("click", () => toggleLibraryAddMode("text"));
    libraryAddBookBtn.addEventListener("click", () => toggleLibraryAddMode("book"));
    document.addEventListener("library-inventory-opening", () => setLibraryAddMode(""));
    document.addEventListener("library-inventory-saved", () => { if (currentLibraryCategory === "books") loadLibraryCategory("books"); });
    document.addEventListener("library-inventory-open", event => { if (event.detail && event.detail.id) loadLibraryItem(event.detail.id, true); });
    libraryArchiveBtn.addEventListener("click", archiveLibraryUrl);
    libraryTextSaveBtn.addEventListener("click", saveLibraryText);
    libraryBookCoverInput.addEventListener("change", previewSelectedLibraryBookCover);
    libraryBookCoverDraftBtn.addEventListener("click", recognizeLibraryBookCover);
    libraryBookCoverClearBtn.addEventListener("click", clearLibraryBookCover);
    libraryBookOcrPhotoInput.addEventListener("change", addLibraryBookOcrPhoto);
    libraryBookOcrReadBtn.addEventListener("click", readLibraryBookTextFromPhotos);
    libraryBookOcrClearBtn.addEventListener("click", () => clearLibraryBookOcrPhotos());
    libraryBookOcrReplaceBtn.addEventListener("click", () => applyLibraryBookOcrText("replace"));
    libraryBookOcrAppendBtn.addEventListener("click", () => applyLibraryBookOcrText("append"));
    libraryBookOcrDiscardBtn.addEventListener("click", () => {
      discardLibraryBookOcrDraft();
      libraryBookOcrStatus.textContent = "Rozpoznaný text byl zrušen. Fotografie už nejsou uchované.";
    });
    libraryBookIsbnLookupBtn.addEventListener("click", lookupLibraryBookIsbn);
    libraryBookCatalogKeepBtn.addEventListener("click", () => resolveLibraryBookCatalogComparison("create", false));
    libraryBookCatalogReplaceBtn.addEventListener("click", () => resolveLibraryBookCatalogComparison("create", true));
    libraryBookIsbnPhotoReadBtn.addEventListener("click", readLibraryBookIsbnFromPhoto);
    libraryEditBookIsbnLookupBtn.addEventListener("click", lookupLibraryEditBookIsbn);
    libraryEditBookCatalogKeepBtn.addEventListener("click", () => resolveLibraryBookCatalogComparison("edit", false));
    libraryEditBookCatalogReplaceBtn.addEventListener("click", () => resolveLibraryBookCatalogComparison("edit", true));
    libraryEditBookIsbnPhotoReadBtn.addEventListener("click", readLibraryEditBookIsbnFromPhoto);
    libraryBookAddLocationBtn.addEventListener("click", () => addLibraryBookOption("location"));
    libraryBookSummaryDraftBtn.addEventListener("click", generateLibraryBookSummary);
    libraryBookSaveBtn.addEventListener("click", saveLibraryBook);
    libraryEditBtn.addEventListener("click", openLibraryEditor);
    libraryEditSaveBtn.addEventListener("click", saveLibraryEdits);
    libraryEditCancelBtn.addEventListener("click", () => closeLibraryEditor());
    [
      libraryEditTitleInput,
      libraryEditCategoryInput,
      libraryEditBookAuthorInput,
      libraryEditBookLocationInput,
      libraryEditBookIsbnInput,
      libraryEditTagsInput,
      libraryEditSourceInput,
      libraryEditSourceNoteInput,
      libraryEditTextInput,
    ].forEach((field) => {
      field.addEventListener("input", markLibraryEditorDirty);
      field.addEventListener("change", markLibraryEditorDirty);
    });
    libraryEditCategoryInput.addEventListener("change", () => {
      syncLibraryEditBookFields(libraryEditCategoryInput.value);
    });
    libraryAttachmentSaveBtn.addEventListener("click", attachLibraryImage);
    document.getElementById("libraryPhotosClearDoneBtn").addEventListener("click", () => {
      for (const task of [...libraryPhotos.tasks]) if (task.state === "attached") libraryPhotos.remove(task);
    });
    libraryAttachmentFileInput.addEventListener("change", () => selectLibraryPhotos(libraryAttachmentFileInput, "attachment"));
    libraryTextPhotosInput.addEventListener("change", () => selectLibraryPhotos(libraryTextPhotosInput, "text"));
    libraryArchivePhotosInput.addEventListener("change", () => selectLibraryPhotos(libraryArchivePhotosInput, "url"));
    [libraryBookIsbnPhotoInput, libraryEditBookIsbnPhotoInput].forEach((input) => {
      input.addEventListener("change", () => {
        const file = input.files && input.files[0];
        if (file) LibraryPhotos.prepare(file, "recognition").catch(() => {});
      });
    });
    window.addEventListener("beforeunload", (event) => {
      if (libraryPhotos.unfinished()) {
        event.preventDefault();
        event.returnValue = "";
      }
    });
    libraryShowFullTextBtn.addEventListener("click", loadFullLibraryItemText);
    libraryOpenSourceBtn.addEventListener("click", openSelectedLibrarySource);
    libraryExportPrepareBtn.addEventListener("click", prepareSelectedLibraryPdfExport);
    libraryExportSendBtn.addEventListener("click", sendSelectedLibraryPdfExport);
    libraryToReadBtn.addEventListener("click", () => setSelectedLibraryReadState("to_read"));
    libraryDoneBtn.addEventListener("click", () => setSelectedLibraryReadState("done"));
    libraryClearReadStateBtn.addEventListener("click", () => setSelectedLibraryReadState("normal"));
    libraryDeleteBtn.addEventListener("click", deleteSelectedLibraryItem);
    libraryArchiveUrlInput.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        archiveLibraryUrl();
      }
    });
    librarySearchBtn.addEventListener("click", searchLibrary);
    libraryBookFulltext.addEventListener("change", () => {
      configureBookSearch();
      if (currentLibraryCategory === "books" && librarySearchInput.value.trim().length >= 2
          && libraryBookOverview.classList.contains("hidden") && libraryEditPanel.classList.contains("hidden")) {
        searchLibrary();
      }
    });
    librarySearchInput.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        event.preventDefault();
        searchLibrary();
      }
    });
    document.querySelectorAll("[data-library-book-view]").forEach((button) => {
      button.addEventListener("click", () => {
        currentLibraryBookView = button.dataset.libraryBookView || "all";
        renderLibraryBookOverviewItems();
      });
    });
    [["create", libraryBookIsbnInput], ["edit", libraryEditBookIsbnInput]].forEach(([target, input]) => {
      input.addEventListener("input", () => { bookSubjectManual[target] = false; bookGroupManual[target] = false; showBookClassification(target, null); clearLibraryBookCatalogComparison(target); });
    });
    Object.entries(bookSubjectInputs).forEach(([target, input]) => input.addEventListener("change", () => {
      bookSubjectManual[target] = true; showBookClassification(target, bookClassifications[target]);
      if (target === "edit") markLibraryEditorDirty();
    }));
    Object.entries(bookGroupInputs).forEach(([target, input]) => input.addEventListener("change", () => {
      bookGroupManual[target] = true; showBookClassification(target, bookClassifications[target]);
      if (target === "edit") markLibraryEditorDirty();
    }));
    Object.values(bookFacetSelects).forEach((select) => {
      select.addEventListener("change", renderLibraryBookOverviewItems);
    });
    libraryBookClearFiltersBtn.addEventListener("click", clearLibraryBookOverviewFilters);
    document.getElementById("photoLibraryBtn").addEventListener("click", () => window.location.assign("/photos/"));
    document.querySelectorAll("[data-library-category]").forEach((button) => {
      button.addEventListener("click", () => loadLibraryCategory(button.dataset.libraryCategory || "other", button.dataset.libraryReadState || ""));
    });
    libraryModal.addEventListener("click", (event) => {
      if (event.target === libraryModal) {
        closeLibraryModal();
      }
    });
    familyCalendarCloseBtn.addEventListener("click", closeFamilyCalendarModal);
    familyCalendarModal.addEventListener("click", (event) => {
      if (event.target === familyCalendarModal) {
        closeFamilyCalendarModal();
      }
    });
    familyCalendarForm.addEventListener("submit", saveFamilyCalendarPerson);
    familyCalendarPreviewForm.addEventListener("submit", loadFamilyCalendarNotificationPreview);
    familyCalendarResetBtn.addEventListener("click", () => {
      if (confirmFamilyCalendarDiscard()) resetFamilyCalendarForm({focus: true});
    });
    familyCalendarTableBody.addEventListener("click", (event) => {
      const button = event.target.closest("button[data-family-person-id]");
      if (!button) return;
      editFamilyCalendarPerson(button.dataset.familyPersonId || "");
    });
    [
      familyCalendarNameInput,
      familyCalendarRelationInput,
      familyCalendarBirthDateInput,
      familyCalendarNameDayDayInput,
      familyCalendarNameDayMonthInput,
      familyCalendarRemindersInput,
      familyCalendarActiveInput,
    ].forEach((field) => {
      field.addEventListener("input", markFamilyCalendarDirty);
      field.addEventListener("change", markFamilyCalendarDirty);
    });
    window.addEventListener("beforeunload", (event) => {
      const libraryDirty = !libraryEditPanel.classList.contains("hidden") && libraryEditorDirty;
      const creationDraft = [
        libraryArchiveUrlInput, libraryArchiveTagsInput,
        libraryTextTitleInput, libraryTextBodyInput, libraryTextSourceInput, libraryTextSourceNoteInput, libraryTextTagsInput,
        libraryBookTitleInput, libraryBookAuthorInput, libraryBookPublicationYearInput, libraryBookIsbnInput, libraryBookSummaryInput,
        libraryBookSourceInput, libraryBookOcrTextPreview, familyCalendarRecipientOne, familyCalendarRecipientTwo,
        libraryAttachmentLabelInput, libraryAttachmentTagsInput, libraryAttachmentNoteInput,
      ].some(field => field.value.trim());
      if (!libraryDirty && !familyCalendarEditorDirty && !creationDraft && !libraryBookOcrFiles.length) return;
      event.preventDefault();
      event.returnValue = "";
    });
    projectsCloseBtn.addEventListener("click", closeProjectsModal);
    projectsModal.addEventListener("click", (event) => {
      if (event.target === projectsModal) {
        closeProjectsModal();
      }
    });
	    quickNotesModal.addEventListener("click", (event) => {
	      if (event.target === quickNotesModal) {
	        closeQuickNotesModal();
	      }
	    });
    urgentRemindersModal.addEventListener("click", (event) => {
      if (event.target === urgentRemindersModal) {
        closeUrgentRemindersModal();
      }
    });
	    recoveryModal.addEventListener("click", (event) => {
	      if (event.target === recoveryModal) {
	        closeRecoveryModal();
	      }
	    });
    commandCheatsheetModal.addEventListener("click", (event) => {
      if (event.target === commandCheatsheetModal) {
        closeCommandCheatsheetModal();
      }
    });
    diagnosticsModal.addEventListener("click", (event) => {
      if (event.target === diagnosticsModal) {
        closeDiagnosticsModal();
      }
    });
    document.querySelectorAll("[data-project-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        currentProjectFilter = button.dataset.projectFilter || "all";
        renderProjects(currentProjects, currentProjectFilter);
      });
    });
    const cockpitDialogEntries = [
      {element: caminoFilmModal, close: closeCaminoFilm},
      {element: emailHubModal, close: closeEmailHub},
      {element: janickaModal, close: closeJanickaModal},
      {element: janickaFamilyModal, close: closeJanickaFamilyModal},
      {element: remindersModal, close: closeRemindersModal},
      {element: webAppsModal, close: closeWebAppsModal},
      {element: libraryModal, close: closeLibraryModal},
      {element: libraryAttachmentViewerModal, close: closeLibraryAttachmentViewer},
      {element: familyCalendarModal, close: closeFamilyCalendarModal},
      {element: projectsModal, close: closeProjectsModal},
      {element: quickNotesModal, close: closeQuickNotesModal},
      {element: urgentRemindersModal, close: closeUrgentRemindersModal},
      {element: recoveryModal, close: closeRecoveryModal},
      {element: commandCheatsheetModal, close: closeCommandCheatsheetModal},
      {element: diagnosticsModal, close: closeDiagnosticsModal},
      {element: quantitativeModal, close: closeQuantitativeModal},
      {element: projectAuditModal, close: closeProjectAuditModal},
    ];
    let cockpitNavigationReady = false;
    let cockpitMainArea = "prehled";
    const cockpitAreaButtons = {
      prehled: document.getElementById("overviewBtn"), dokumenty: documentsBtn,
      servis: serviceBtn, komunikace: emailProcessingBtn, knihovna: libraryBtn, rodina: janickaBtn,
    };
    const cockpitModalAreas = {
      caminoFilmModal: "rodina",
      emailHubModal: "komunikace", remindersModal: "komunikace", urgentRemindersModal: "komunikace",
      libraryModal: "knihovna", libraryAttachmentViewerModal: "knihovna",
      janickaModal: "rodina", janickaFamilyModal: "rodina", familyCalendarModal: "rodina",
      projectsModal: "servis", webAppsModal: "servis", quickNotesModal: "servis",
      recoveryModal: "servis", commandCheatsheetModal: "servis", diagnosticsModal: "servis",
      quantitativeModal: "servis", projectAuditModal: "servis",
    };
    function markCockpitArea(area) {
      if (!cockpitNavigationReady || !Object.hasOwn(cockpitAreaButtons, area)) return;
      for (const [key, button] of Object.entries(cockpitAreaButtons)) {
        if (key === area) button.setAttribute("aria-current", "page");
        else button.removeAttribute("aria-current");
      }
      const hash = `#${area}`;
      if (window.location.hash !== hash) window.history.replaceState(null, "", hash);
    }
    const cockpitDialogs = window.SamanthaNavigation.createDialogs({
      dialogs: cockpitDialogEntries,
      fallbackFocus: cockpitAreaButtons.prehled,
      onChange: active => {
        placeActionFeedback();
        markCockpitArea(active ? cockpitModalAreas[active.id] : cockpitMainArea);
      },
    });
    function selectCockpitMainArea(area, focus = true) {
      cockpitMainArea = area;
      documentsPanel.open = area === "dokumenty";
      servicePanel.open = area === "servis";
      overviewPanel.open = area === "prehled";
      markCockpitArea(area);
      if (focus) {
        const panel = area === "dokumenty" ? documentsPanel : area === "servis" ? servicePanel : overviewPanel;
        panel.querySelector("summary").focus({preventScroll: true});
        panel.scrollIntoView({block: "start"});
      }
    }
    function openCockpitLink() {
      const area = window.location.hash.slice(1);
      if (!Object.hasOwn(cockpitAreaButtons, area)) return;
      // Route changes leave drafts in their DOM; existing close callbacks keep cleanup semantics.
      janickaReturnModal = "";
      for (const entry of [...cockpitDialogEntries].reverse()) {
        if (!entry.element.classList.contains("hidden")) entry.close();
      }
      cockpitDialogs.sync();
      if (["prehled", "dokumenty", "servis"].includes(area)) {
        selectCockpitMainArea(area);
        if (area === "dokumenty") loadDocumentReviewReport();
      } else if (area === "komunikace") openEmailHub();
      else if (area === "knihovna") openLibraryModal();
      else if (area === "rodina") openJanickaModal();
    }
    cockpitAreaButtons.prehled.addEventListener("click", () => selectCockpitMainArea("prehled"));
    documentsPanel.addEventListener("toggle", () => {
      if (documentsPanel.open) selectCockpitMainArea("dokumenty", false);
      else if (cockpitMainArea === "dokumenty") selectCockpitMainArea("prehled", false);
    });
    servicePanel.addEventListener("toggle", () => {
      if (servicePanel.open) selectCockpitMainArea("servis", false);
      else if (cockpitMainArea === "servis") selectCockpitMainArea("prehled", false);
    });
    window.addEventListener("hashchange", openCockpitLink);
    cockpitNavigationReady = true;
    if (window.location.hash) openCockpitLink();
    else markCockpitArea(cockpitMainArea);
    scanDocuBtn.addEventListener("click", openScanDocu);
    scanDocuReviewBtn.addEventListener("click", () => openScanDocu({mode: "review", button: scanDocuReviewBtn}));
    processNextBtn.addEventListener("click", openScanDocu);
    documentSearchBtn.addEventListener("click", searchDocuments);
	    documentSearchInput.addEventListener("keydown", (event) => {
	      if (event.key === "Enter") {
	        event.preventDefault();
	        searchDocuments();
	      }
	    });
	    runFrontendHealthCheck();
	    window.setInterval(runFrontendHealthCheck, 60000);
      window.setInterval(() => { refreshAutosaveStatus(); window.SamanthaAgentSupervisor.refresh(); }, 60000);
	    window.setInterval(() => refresh({silent: true, includeSecondary: false}), FULL_STATUS_MONITOR_MS);
      window.setInterval(refreshAwakeMode, AWAKE_MODE_MONITOR_MS);
      window.setInterval(tickAwakeModeCountdown, 1000);
      window.setInterval(refreshQuickNotesSummary, QUICK_NOTES_MONITOR_MS);
      window.setInterval(refreshUrgentRemindersSummary, URGENT_REMINDERS_MONITOR_MS);
      window.setInterval(runEmailIntakeMonitor, INTAKE_EMAIL_MONITOR_MS);
      window.addEventListener("focus", () => {
        if (!familyCalendarModal.classList.contains("hidden")) refreshFamilyCalendarDeliveryStatus();
        refreshAutosaveStatus();
        refreshLiveStatus();
        refreshMainStatusOnReturn();
        refreshAwakeMode();
        refreshQuickNotesSummary();
      });
      window.addEventListener("pageshow", () => {
        refreshLiveStatus();
        refreshMainStatusOnReturn();
        refreshAwakeMode();
        refreshQuickNotesSummary();
      });
      document.addEventListener("visibilitychange", () => {
        if (!document.hidden) {
          refreshLiveStatus();
          refreshMainStatusOnReturn();
          refreshAwakeMode();
          refreshQuickNotesSummary();
        }
      });
	    refresh();
      refreshAwakeMode();
      window.setTimeout(refreshQuickNotesSummary, 3000);
      window.setTimeout(refreshUrgentRemindersSummary, 3000);
      window.setTimeout(runEmailIntakeMonitor, 5000);
