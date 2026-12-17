/**
 * Frontend UI Controller & Workflow Orchestration for SV2 Week 2.
 *
 * Strictly follows docs/architecture/api-contract.md (v0.8):
 * 1. Validates file type (PDF, PNG, JPEG; rejects TIFF & others).
 * 2. POST /documents -> receives docId, uploadUrl, uploadMethod, uploadHeaders, maxUploadBytes.
 * 3. Validates file.size <= maxUploadBytes returned by API (never hard-coded in frontend).
 * 4. Uploads via returned method/URL/headers (simulated PUT in Week 2 mock mode).
 * 5. POST /documents/{docId}/analyze -> 200 (sync DONE) or 202 (async ANALYZING).
 * 6. On 202, polls GET /documents/{docId} every 2-3s until DONE or FAILED.
 * 7. Renders results with server lowConfidenceThreshold, distinguishing low confidence
 *    (including confidence = 0) from missing results (value: null, confidence: null).
 */
(function (root) {
  "use strict";

  // Fallback list of exact 9 keys matching config/query-config.json when served
  // without access to ../../config/query-config.json (e.g. file://).
  const DOCUMENT_TYPE_FALLBACK_KEYS = Object.freeze([
    "service-contract",
    "employment-contract",
    "lease-agreement",
    "sale-contract",
    "leave-application",
    "staff-id-replacement",
    "student-confirmation",
    "payment-request",
    "transfer-request"
  ]);

  const DOCUMENT_TYPE_LABELS = Object.freeze({
    "service-contract": "Service Contract",
    "employment-contract": "Employment Contract",
    "lease-agreement": "Lease Agreement",
    "sale-contract": "Sale Contract",
    "leave-application": "Leave Application",
    "staff-id-replacement": "Staff ID Replacement",
    "student-confirmation": "Student Confirmation",
    "payment-request": "Payment Request",
    "transfer-request": "Transfer Request"
  });

  const ALLOWED_MIME_TYPES = Object.freeze({
    "application/pdf": { ext: "pdf", expectedMode: "async" },
    "image/png": { ext: "png", expectedMode: "sync" },
    "image/jpeg": { ext: "jpeg", expectedMode: "sync" }
  });

  const EXTENSION_TO_MIME = Object.freeze({
    pdf: "application/pdf",
    png: "image/png",
    jpg: "image/jpeg",
    jpeg: "image/jpeg"
  });

  function getFileExtension(filename) {
    if (!filename || typeof filename !== "string") {
      return "";
    }
    const parts = filename.toLowerCase().split(".");
    return parts.length > 1 ? parts.pop() : "";
  }

  /**
   * Resolves and validates the selected file's type without hard-coding max upload bytes.
   */
  function validateFileSelection(file) {
    if (!file) {
      return { valid: false, error: "Please select a document file (PDF, PNG, or JPEG)." };
    }

    const ext = getFileExtension(file.name);
    const rawMime = (file.type || "").toLowerCase();

    if (rawMime === "image/tiff" || ext === "tif" || ext === "tiff") {
      return {
        valid: false,
        error: "TIFF files are not supported (API returns 415 UNSUPPORTED_TYPE). Please choose PDF, PNG, or JPEG."
      };
    }

    let resolvedMime = rawMime;
    if (!resolvedMime && EXTENSION_TO_MIME[ext]) {
      resolvedMime = EXTENSION_TO_MIME[ext];
    }

    if (!ALLOWED_MIME_TYPES[resolvedMime]) {
      return {
        valid: false,
        error:
          "Unsupported file type (" +
          (rawMime || "." + (ext || "unknown")) +
          "). Only PDF, PNG, and JPEG are accepted."
      };
    }

    // Also guard against mismatched extension like .tiff renamed or .txt with weird type
    if (ext && !EXTENSION_TO_MIME[ext]) {
      return {
        valid: false,
        error: "Unsupported file extension ." + ext + ". Only .pdf, .png, .jpg, and .jpeg are allowed."
      };
    }

    return {
      valid: true,
      contentType: resolvedMime,
      expectedMode: ALLOWED_MIME_TYPES[resolvedMime].expectedMode
    };
  }

  /**
   * Validates file size against maxUploadBytes returned by POST /documents.
   */
  function validateFileSizeAgainstServerLimit(fileSize, maxUploadBytes) {
    if (typeof maxUploadBytes !== "number" || maxUploadBytes <= 0) {
      return { valid: true };
    }
    if (fileSize > maxUploadBytes) {
      return {
        valid: false,
        error:
          "File size (" +
          formatBytes(fileSize) +
          ") exceeds the server limit maxUploadBytes (" +
          formatBytes(maxUploadBytes) +
          ")."
      };
    }
    return { valid: true };
  }

  /**
   * Classifies a field result into one of 3 distinct states:
   * - "missing": value === null && confidence === null
   * - "low": value found, confidence < threshold (includes confidence === 0!)
   * - "high": value found, confidence >= threshold
   */
  function classifyFieldResult(fieldData, lowConfidenceThreshold) {
    if (!fieldData || (fieldData.value === null && fieldData.confidence === null)) {
      return "missing";
    }
    if (fieldData.value === null && typeof fieldData.confidence !== "number") {
      return "missing";
    }
    if (typeof fieldData.confidence === "number" && fieldData.confidence < lowConfidenceThreshold) {
      return "low";
    }
    return "high";
  }

  function formatConfidence(confidence) {
    if (confidence === null || confidence === undefined || typeof confidence !== "number") {
      return "N/A";
    }
    return confidence.toFixed(1) + "%";
  }

  function formatBytes(bytes) {
    if (typeof bytes !== "number" || Number.isNaN(bytes)) {
      return "0 B";
    }
    if (bytes < 1024) {
      return bytes + " B";
    }
    if (bytes < 1024 * 1024) {
      return (bytes / 1024).toFixed(1) + " KB (" + bytes.toLocaleString() + " bytes)";
    }
    return (bytes / (1024 * 1024)).toFixed(2) + " MB (" + bytes.toLocaleString() + " bytes)";
  }

  function formatTimeNow() {
    return new Date().toTimeString().slice(0, 8);
  }

  // Export pure helpers if imported in Node.js for unit testing
  if (typeof module !== "undefined" && module.exports && typeof document === "undefined") {
    module.exports = {
      DOCUMENT_TYPE_FALLBACK_KEYS: DOCUMENT_TYPE_FALLBACK_KEYS,
      validateFileSelection: validateFileSelection,
      validateFileSizeAgainstServerLimit: validateFileSizeAgainstServerLimit,
      classifyFieldResult: classifyFieldResult,
      formatConfidence: formatConfidence,
      formatBytes: formatBytes
    };
    return;
  }

  // Browser initialization
  document.addEventListener("DOMContentLoaded", function () {
    const config = root.APP_CONFIG || {
      apiBaseUrl: "https://mock-api.local/prod",
      useMockApi: true,
      pollIntervalMs: 2500,
      queryConfigPath: "../../config/query-config.json"
    };

    const mockApi = new root.MockApiModule.MockApiService({
      simulatedLatencyMs: 250,
      scenario: "normal"
    });

    const apiClient = new root.IdpApiClientModule.IdpApiClient({
      useMockApi: config.useMockApi !== false,
      apiBaseUrl: config.apiBaseUrl,
      mockApi: mockApi
    });

    const state = {
      selectedFile: null,
      resolvedContentType: null,
      expectedMode: null,
      isProcessing: false,
      pollTimerId: null,
      runToken: 0,
      queryConfig: null,
      currentFilename: null
    };

    // DOM references
    const els = {
      modeBadge: document.getElementById("modeBadge"),
      modeNote: document.getElementById("modeNote"),
      uploadStepTitle: document.getElementById("uploadStepTitle"),
      uploadStepDescription: document.getElementById("uploadStepDescription"),
      uploadInstructionTitle: document.getElementById("uploadInstructionTitle"),
      detailUrlRow: document.getElementById("detailUrlRow"),
      detailUrlLabel: document.getElementById("detailUrlLabel"),
      detailMethodLabel: document.getElementById("detailMethodLabel"),
      configNotice: document.getElementById("configNotice"),
      mockControlsCard: document.getElementById("mockControlsCard"),
      mockScenarioSelect: document.getElementById("mockScenarioSelect"),
      uploadForm: document.getElementById("uploadForm"),
      documentTypeSelect: document.getElementById("documentTypeSelect"),
      queryConfigHint: document.getElementById("queryConfigHint"),
      dropZone: document.getElementById("dropZone"),
      fileInput: document.getElementById("fileInput"),
      selectedFileCard: document.getElementById("selectedFileCard"),
      selectedFileName: document.getElementById("selectedFileName"),
      selectedFileType: document.getElementById("selectedFileType"),
      selectedFileSize: document.getElementById("selectedFileSize"),
      selectedFileMode: document.getElementById("selectedFileMode"),
      replaceFileBtn: document.getElementById("replaceFileBtn"),
      removeFileBtn: document.getElementById("removeFileBtn"),
      validationError: document.getElementById("validationError"),
      submitBtn: document.getElementById("submitBtn"),
      resetBtn: document.getElementById("resetBtn"),
      workflowSpinner: document.getElementById("workflowSpinner"),
      workflowSpinnerText: document.getElementById("workflowSpinnerText"),
      workflowStepper: document.getElementById("workflowStepper"),
      stepCreateBadge: document.getElementById("stepCreateBadge"),
      stepUploadBadge: document.getElementById("stepUploadBadge"),
      stepAnalyzeBadge: document.getElementById("stepAnalyzeBadge"),
      stepPollBadge: document.getElementById("stepPollBadge"),
      uploadDetailsBox: document.getElementById("uploadDetailsBox"),
      detailMethod: document.getElementById("detailMethod"),
      detailMaxBytes: document.getElementById("detailMaxBytes"),
      detailHeaders: document.getElementById("detailHeaders"),
      detailUploadUrl: document.getElementById("detailUploadUrl"),
      activityLog: document.getElementById("activityLog"),
      resultStatusBadge: document.getElementById("resultStatusBadge"),
      resultsEmptyState: document.getElementById("resultsEmptyState"),
      errorResultPanel: document.getElementById("errorResultPanel"),
      errorCodeBadge: document.getElementById("errorCodeBadge"),
      errorHttpMeta: document.getElementById("errorHttpMeta"),
      errorMessageText: document.getElementById("errorMessageText"),
      docSummaryGrid: document.getElementById("docSummaryGrid"),
      resDocId: document.getElementById("resDocId"),
      resFilename: document.getElementById("resFilename"),
      resDocType: document.getElementById("resDocType"),
      resStatus: document.getElementById("resStatus"),
      resMode: document.getElementById("resMode"),
      resPageCount: document.getElementById("resPageCount"),
      resThreshold: document.getElementById("resThreshold"),
      fieldsContainer: document.getElementById("fieldsContainer"),
      fieldsTableBody: document.getElementById("fieldsTableBody")
    };

    function updateText(element, value) {
      if (!element) return;
      try {
        element.textContent = value;
      } catch (err) {
        console.warn("Could not update a non-critical UI label:", err);
      }
    }

    function toggleElementClass(element, className, shouldHaveClass) {
      if (!element || !element.classList) return;
      try {
        element.classList.toggle(className, shouldHaveClass);
      } catch (err) {
        console.warn("Could not update a non-critical UI element:", err);
      }
    }

    function populateMockScenarios() {
      const isLiveMode = !apiClient.isMockMode();

      updateText(els.modeBadge, isLiveMode
        ? "LIVE API MODE"
        : "DEMO MODE – MOCK API");

      updateText(els.modeNote, isLiveMode
        ? "Real AWS API • S3 upload • Amazon Textract"
        : "Simulated local API & upload • No real AWS calls");

      updateText(els.uploadStepTitle, isLiveMode ? "Upload File (S3 PUT)" : "Upload File (Simulated PUT)");
      updateText(els.uploadStepDescription, isLiveMode
        ? "Check size vs maxUploadBytes, then upload directly to the S3 presigned URL using the exact signed uploadHeaders."
        : "Check size vs maxUploadBytes, then simulated PUT with exact uploadHeaders.");
      updateText(els.uploadInstructionTitle, isLiveMode
        ? "S3 Upload Instruction (Live)"
        : "API Upload Instruction (Mocked)");
      updateText(els.detailMethodLabel, isLiveMode ? "Actual Method" : "Method");
      updateText(els.detailUrlLabel, isLiveMode ? "Destination" : "Mock Upload URL");
      toggleElementClass(els.detailUrlRow, "hidden", isLiveMode);

      if (isLiveMode) {
        toggleElementClass(els.mockControlsCard, "hidden", true);
        return;
      }

      toggleElementClass(els.mockControlsCard, "hidden", false);
      if (!els.mockScenarioSelect) return;
      try {
        const scenarios = apiClient.getMockScenarios();
        els.mockScenarioSelect.innerHTML = "";
        scenarios.forEach(function (sc) {
          const option = document.createElement("option");
          option.value = sc.id;
          option.textContent = sc.label;
          els.mockScenarioSelect.appendChild(option);
        });
        els.mockScenarioSelect.addEventListener("change", function () {
          apiClient.setMockScenario(els.mockScenarioSelect.value);
          appendLog("Mock scenario switched to: " + els.mockScenarioSelect.value, "info");
        });
      } catch (err) {
        console.warn("Could not initialize Mock scenario controls:", err);
      }
    }

    function populateDocumentTypes(keys, loadedFromSource) {
      els.documentTypeSelect.innerHTML = "";
      keys.forEach(function (key) {
        const option = document.createElement("option");
        option.value = key;
        const readable = DOCUMENT_TYPE_LABELS[key];
        option.textContent = readable ? readable + " (" + key + ")" : key;
        els.documentTypeSelect.appendChild(option);
      });
      updateQueryConfigHint(loadedFromSource);
    }

    function updateQueryConfigHint(loadedFromSource) {
      const selectedType = els.documentTypeSelect.value;
      if (loadedFromSource && state.queryConfig && state.queryConfig.document_types[selectedType]) {
        const count = state.queryConfig.document_types[selectedType].queries.length;
        els.queryConfigHint.textContent =
          "Loaded from config/query-config.json: " + count + " configured query fields for " + selectedType + ".";
      } else {
        els.queryConfigHint.textContent =
          "Using fallback document type keys matching config/query-config.json.";
      }
    }

    async function loadQueryConfig() {
      const path = config.queryConfigPath || "../../config/query-config.json";
      try {
        const response = await fetch(path, { cache: "no-store" });
        if (!response.ok) {
          throw new Error("HTTP " + response.status);
        }
        const json = await response.json();
        if (!json || !json.document_types) {
          throw new Error("Missing document_types in query-config.json");
        }
        state.queryConfig = json;
        apiClient.setQueryConfig(json);
        populateDocumentTypes(Object.keys(json.document_types), true);
      } catch (err) {
        populateDocumentTypes(DOCUMENT_TYPE_FALLBACK_KEYS, false);
        els.configNotice.textContent =
          "Could not fetch config/query-config.json directly (" +
          err.message +
          "). Using the documented 9 fallback keys. To load live query definitions, serve from the repository root: python -m http.server 8000 and open http://localhost:8000/src/web/";
        els.configNotice.classList.remove("hidden");
      }
    }

    function clearLog() {
      els.activityLog.innerHTML = "";
    }

    function appendLog(message, type) {
      if (els.activityLog.querySelector(".log-empty")) {
        els.activityLog.innerHTML = "";
      }
      const li = document.createElement("li");
      li.textContent = "[" + formatTimeNow() + "] " + message;
      if (type === "error") {
        li.className = "log-error";
      } else if (type === "success") {
        li.className = "log-success";
      }
      els.activityLog.appendChild(li);
      els.activityLog.scrollTop = els.activityLog.scrollHeight;
    }

    function setStepState(stepName, stateName, badgeText) {
      const item = els.workflowStepper.querySelector('[data-step="' + stepName + '"]');
      if (!item) {
        return;
      }
      item.classList.remove("active", "done", "error", "skipped");
      if (stateName) {
        item.classList.add(stateName);
      }
      const badgeMap = {
        create: els.stepCreateBadge,
        upload: els.stepUploadBadge,
        analyze: els.stepAnalyzeBadge,
        poll: els.stepPollBadge
      };
      if (badgeMap[stepName] && badgeText) {
        badgeMap[stepName].textContent = badgeText;
      }
    }

    function resetStepper() {
      setStepState("create", "", "Pending");
      setStepState("upload", "", "Pending");
      setStepState("analyze", "", "Pending");
      setStepState("poll", "", "Pending");
      els.uploadDetailsBox.classList.add("hidden");
    }

    function setProcessingState(isProcessing, spinnerText) {
      state.isProcessing = isProcessing;
      els.documentTypeSelect.disabled = isProcessing;
      els.replaceFileBtn.disabled = isProcessing;
      els.removeFileBtn.disabled = isProcessing;
      els.resetBtn.disabled = false;
      els.dropZone.classList.toggle("disabled", isProcessing);

      if (isProcessing) {
        els.submitBtn.disabled = true;
        els.workflowSpinner.classList.remove("hidden");
        els.workflowSpinnerText.textContent = spinnerText || "Processing...";
      } else {
        els.workflowSpinner.classList.add("hidden");
        els.submitBtn.disabled = !state.selectedFile;
      }
    }

    function showValidationError(message) {
      if (!message) {
        els.validationError.classList.add("hidden");
        els.validationError.textContent = "";
      } else {
        els.validationError.textContent = message;
        els.validationError.classList.remove("hidden");
      }
    }

    function handleFileSelected(file) {
      if (state.isProcessing) {
        return;
      }
      const validation = validateFileSelection(file);
      if (!validation.valid) {
        state.selectedFile = null;
        state.resolvedContentType = null;
        state.expectedMode = null;
        els.selectedFileCard.classList.add("hidden");
        els.submitBtn.disabled = true;
        showValidationError(validation.error);
        return;
      }

      showValidationError("");
      state.selectedFile = file;
      state.resolvedContentType = validation.contentType;
      state.expectedMode = validation.expectedMode;

      els.selectedFileName.textContent = file.name;
      els.selectedFileType.textContent = validation.contentType;
      els.selectedFileSize.textContent = formatBytes(file.size);
      els.selectedFileMode.textContent =
        validation.expectedMode === "sync" ? "sync (PNG/JPEG)" : "async (PDF)";
      els.selectedFileCard.classList.remove("hidden");
      els.submitBtn.disabled = false;
    }

    function removeSelectedFile() {
      if (state.isProcessing) {
        return;
      }
      state.selectedFile = null;
      state.resolvedContentType = null;
      state.expectedMode = null;
      els.fileInput.value = "";
      els.selectedFileCard.classList.add("hidden");
      els.submitBtn.disabled = true;
      showValidationError("");
    }

    function setResultStatusBadge(status) {
      els.resultStatusBadge.className = "status-badge";
      const upper = (status || "IDLE").toUpperCase();
      els.resultStatusBadge.textContent = upper;

      if (upper === "DONE") {
        els.resultStatusBadge.classList.add("status-done");
      } else if (upper === "FAILED" || upper === "ERROR") {
        els.resultStatusBadge.classList.add("status-failed");
      } else if (upper === "ANALYZING" || upper === "CREATED") {
        els.resultStatusBadge.classList.add("status-running");
      } else {
        els.resultStatusBadge.classList.add("status-idle");
      }
    }

    function clearResultsDisplay() {
      setResultStatusBadge("IDLE");
      els.resultsEmptyState.classList.remove("hidden");
      els.errorResultPanel.classList.add("hidden");
      els.docSummaryGrid.classList.add("hidden");
      els.fieldsContainer.classList.add("hidden");
      els.fieldsTableBody.innerHTML = "";
    }

    function showErrorResult(httpStatus, errorObj, summaryPartial) {
      els.resultsEmptyState.classList.add("hidden");
      const code = (errorObj && errorObj.code) || "ERROR";
      const message = (errorObj && errorObj.message) || "Unexpected error occurred.";

      els.errorCodeBadge.textContent = code;
      els.errorHttpMeta.textContent = httpStatus ? "HTTP " + httpStatus : "Processing failed";
      els.errorMessageText.textContent = message;
      els.errorResultPanel.classList.remove("hidden");

      if (summaryPartial) {
        renderDocumentSummary(summaryPartial);
        setResultStatusBadge(summaryPartial.status || "FAILED");
      } else {
        setResultStatusBadge("ERROR");
      }
      els.fieldsContainer.classList.add("hidden");
    }

    function renderDocumentSummary(doc) {
      els.resultsEmptyState.classList.add("hidden");
      els.docSummaryGrid.classList.remove("hidden");
      els.resDocId.textContent = doc.docId || "—";
      els.resFilename.textContent = state.currentFilename || "—";
      els.resDocType.textContent = doc.documentType || "—";
      els.resStatus.textContent = doc.status || "—";
      els.resMode.textContent = doc.mode || "—";
      els.resPageCount.textContent = typeof doc.pageCount === "number" ? String(doc.pageCount) : "—";
      els.resThreshold.textContent =
        typeof doc.lowConfidenceThreshold === "number" ? doc.lowConfidenceThreshold + "%" : "—";
    }

    function getQueryQuestionText(documentType, alias) {
      const types = state.queryConfig && state.queryConfig.document_types;
      if (!types || !types[documentType] || !Array.isArray(types[documentType].queries)) {
        return "";
      }
      const match = types[documentType].queries.find(function (q) {
        return q.alias === alias;
      });
      return match ? match.text : "";
    }

    function renderExtractedFields(doc) {
      const threshold =
        typeof doc.lowConfidenceThreshold === "number" ? doc.lowConfidenceThreshold : 80;
      const fields = doc.fields || {};
      const aliases = Object.keys(fields);

      els.fieldsTableBody.innerHTML = "";

      aliases.forEach(function (alias) {
        const fieldData = fields[alias];
        const classification = classifyFieldResult(fieldData, threshold);
        const tr = document.createElement("tr");

        if (classification === "low") {
          tr.className = "field-row-low";
        } else if (classification === "missing") {
          tr.className = "field-row-missing";
        } else {
          tr.className = "field-row-high";
        }

        // Column 1: Alias + optional query question from config/query-config.json
        const tdAlias = document.createElement("td");
        const aliasSpan = document.createElement("span");
        aliasSpan.className = "field-alias";
        aliasSpan.textContent = alias;
        tdAlias.appendChild(aliasSpan);

        const questionText = getQueryQuestionText(doc.documentType, alias);
        if (questionText) {
          const qSpan = document.createElement("span");
          qSpan.className = "field-question";
          qSpan.textContent = questionText;
          tdAlias.appendChild(qSpan);
        }

        // Column 2: Extracted value
        const tdValue = document.createElement("td");
        if (classification === "missing") {
          const missingSpan = document.createElement("span");
          missingSpan.className = "missing-value-text";
          missingSpan.textContent = "No result returned";
          tdValue.appendChild(missingSpan);
        } else {
          tdValue.textContent = String(fieldData.value);
        }

        // Column 3: Confidence percentage (never 0% for null!)
        const tdConfidence = document.createElement("td");
        tdConfidence.textContent = formatConfidence(fieldData ? fieldData.confidence : null);

        // Column 4: Status badge
        const tdStatus = document.createElement("td");
        const pill = document.createElement("span");
        pill.className = "confidence-pill";
        if (classification === "missing") {
          pill.classList.add("conf-missing");
          pill.textContent = "Not Found";
        } else if (classification === "low") {
          pill.classList.add("conf-low");
          pill.textContent = "Low (< " + threshold + "%)";
        } else {
          pill.classList.add("conf-high");
          pill.textContent = "Confident";
        }
        tdStatus.appendChild(pill);

        tr.appendChild(tdAlias);
        tr.appendChild(tdValue);
        tr.appendChild(tdConfidence);
        tr.appendChild(tdStatus);
        els.fieldsTableBody.appendChild(tr);
      });

      els.fieldsContainer.classList.remove("hidden");
    }

    function renderFinalDocument(doc, httpStatus) {
      renderDocumentSummary(doc);
      setResultStatusBadge(doc.status);

      if (doc.status === "FAILED") {
        showErrorResult(httpStatus, doc.error, doc);
        appendLog(
          "Document FAILED (" + ((doc.error && doc.error.code) || "UNKNOWN") + "): " + ((doc.error && doc.error.message) || ""),
          "error"
        );
        return;
      }

      els.errorResultPanel.classList.add("hidden");
      if (doc.status === "DONE" && doc.fields) {
        renderExtractedFields(doc);
        appendLog("Extraction DONE (" + Object.keys(doc.fields).length + " fields rendered).", "success");
      }
    }

    function stopPolling() {
      if (state.pollTimerId) {
        clearTimeout(state.pollTimerId);
        state.pollTimerId = null;
      }
    }

    function resetAll() {
      state.runToken += 1;
      stopPolling();
      setProcessingState(false);
      removeSelectedFile();
      resetStepper();
      clearResultsDisplay();
      clearLog();
      const emptyLi = document.createElement("li");
      emptyLi.className = "log-empty";
      emptyLi.textContent = "Select a document type and file to begin.";
      els.activityLog.appendChild(emptyLi);
      state.currentFilename = null;
      if (apiClient.isMockMode()) {
        els.mockScenarioSelect.value = "normal";
        apiClient.setMockScenario("normal");
      }
    }

    async function pollUntilTerminal(docId, runToken) {
      const intervalMs = Math.min(3000, Math.max(2000, config.pollIntervalMs || 2500));

      async function tick() {
        if (runToken !== state.runToken) {
          return;
        }
        appendLog(
          apiClient.isMockMode()
            ? "Mock GET /documents/" + docId + " (polling simulated status)..."
            : "Polling document status through API Gateway (GET /documents/" + docId + ")..."
        );
        const resp = await apiClient.getDocument(docId);
        if (runToken !== state.runToken) {
          return;
        }

        if (!resp.ok) {
          setStepState("poll", "error", "HTTP " + resp.status);
          appendLog(
            (apiClient.isMockMode() ? "Mock GET" : "API Gateway GET /documents/" + docId) +
              " -> HTTP " + resp.status + " " + resp.data.error.code,
            "error"
          );
          showErrorResult(resp.status, resp.data.error, null);
          setProcessingState(false);
          return;
        }

        const doc = resp.data;
        appendLog(
          (apiClient.isMockMode() ? "Mock GET /documents/" + docId : "API Gateway GET /documents/" + docId) +
            " -> HTTP 200 (status: " + doc.status + ")"
        );
        renderDocumentSummary(doc);
        setResultStatusBadge(doc.status);

        if (doc.status === "DONE") {
          setStepState("poll", "done", "200 DONE");
          renderFinalDocument(doc, 200);
          setProcessingState(false);
          return;
        }

        if (doc.status === "FAILED") {
          setStepState("poll", "error", "200 FAILED");
          renderFinalDocument(doc, 200);
          setProcessingState(false);
          return;
        }

        setStepState("poll", "active", "Polling (" + doc.status + ")");
        state.pollTimerId = setTimeout(tick, intervalMs);
      }

      setStepState("poll", "active", "Waiting 2.5s");
      state.pollTimerId = setTimeout(tick, intervalMs);
    }

    async function runProcessingWorkflow() {
      if (state.isProcessing || !state.selectedFile) {
        return;
      }

      const file = state.selectedFile;
      const contentType = state.resolvedContentType;
      const documentType = els.documentTypeSelect.value;
      const runToken = ++state.runToken;

      state.currentFilename = file.name;
      stopPolling();
      resetStepper();
      clearResultsDisplay();
      clearLog();
      setProcessingState(true, apiClient.isMockMode() ? "Creating mock document..." : "Creating document through API Gateway...");

      try {
        // Step 1: POST /documents
        setStepState("create", "active", apiClient.isMockMode() ? "Mock call..." : "API request...");
        appendLog(
          (apiClient.isMockMode() ? "Mock API: simulating POST /documents" : "Creating document through API Gateway (POST /documents)") +
            " (" + file.name + ", " + contentType + ", " + documentType + ")"
        );
        const createResp = await apiClient.createDocument({
          filename: file.name,
          contentType: contentType,
          documentType: documentType
        });

        if (runToken !== state.runToken) {
          return;
        }

        if (!createResp.ok) {
          setStepState("create", "error", "HTTP " + createResp.status);
          appendLog(
            (apiClient.isMockMode() ? "Mock POST /documents" : "API Gateway POST /documents") +
              " -> HTTP " + createResp.status + " " + createResp.data.error.code,
            "error"
          );
          showErrorResult(createResp.status, createResp.data.error, null);
          setProcessingState(false);
          return;
        }

        const uploadInfo = createResp.data;
        setStepState("create", "done", "201 Created");
        appendLog(
          (apiClient.isMockMode() ? "Mock POST /documents -> simulated HTTP 201" : "Document created successfully through API Gateway (HTTP 201)") +
            " (docId=" + uploadInfo.docId + ", expected mode=" + uploadInfo.mode + ")",
          "success"
        );

        // Display returned upload metadata
        els.detailMethod.textContent = uploadInfo.uploadMethod;
        els.detailMaxBytes.textContent = formatBytes(uploadInfo.maxUploadBytes);
        els.detailHeaders.textContent = JSON.stringify(uploadInfo.uploadHeaders);
        // A presigned URL contains temporary authorization data; never render it.
        els.detailUploadUrl.textContent = apiClient.isMockMode() ? uploadInfo.uploadUrl : "Presigned URL (hidden for safety)";
        els.uploadDetailsBox.classList.remove("hidden");

        renderDocumentSummary({
          docId: uploadInfo.docId,
          documentType: uploadInfo.documentType,
          status: uploadInfo.status,
          mode: uploadInfo.mode
        });
        setResultStatusBadge(uploadInfo.status);

        // Validate file size using server-returned maxUploadBytes (never hard-coded in UI)
        const sizeCheck = validateFileSizeAgainstServerLimit(file.size, uploadInfo.maxUploadBytes);
        if (!sizeCheck.valid) {
          setStepState("upload", "error", "Exceeds limit");
          appendLog("Client check blocked upload: " + sizeCheck.error, "error");
          showErrorResult(
            null,
            { code: "FILE_TOO_LARGE", message: sizeCheck.error },
            {
              docId: uploadInfo.docId,
              documentType: uploadInfo.documentType,
              status: "CREATED",
              mode: uploadInfo.mode
            }
          );
          setProcessingState(false);
          return;
        }

        // Step 2: Mock upload or direct browser PUT to the S3 presigned URL.
        const isMockMode = apiClient.isMockMode();
        setProcessingState(true, isMockMode ? "Simulating PUT upload..." : "Uploading file directly to S3...");
        setStepState("upload", "active", isMockMode ? "Uploading (Mock)..." : "S3 PUT upload...");
        appendLog(isMockMode
          ? "Simulating PUT upload with signed Content-Type header (Mock S3)."
          : "Uploading file directly to S3 using presigned " + uploadInfo.uploadMethod + " URL and exact signed headers.");

        const uploadResp = await apiClient.uploadFileToPresignedUrl(uploadInfo, file, contentType);
        if (runToken !== state.runToken) {
          return;
        }

        if (!uploadResp.ok) {
          setStepState("upload", "error", "HTTP " + uploadResp.status);
          appendLog((isMockMode ? "Simulated upload failed" : "S3 upload failed") + " -> HTTP " + uploadResp.status, "error");
          showErrorResult(uploadResp.status, uploadResp.data.error, {
            docId: uploadInfo.docId,
            documentType: uploadInfo.documentType,
            status: "CREATED",
            mode: uploadInfo.mode
          });
          setProcessingState(false);
          return;
        }

        if (uploadResp.data && uploadResp.data.uploaded === false) {
          setStepState("upload", "skipped", "Skipped (Mock)");
          appendLog("Simulated upload skipped intentionally for UPLOAD_NOT_FOUND test.");
        } else {
          setStepState("upload", "done", isMockMode ? "Simulated OK" : "S3 upload complete");
          appendLog(
            (isMockMode ? "Simulated PUT upload complete" : "S3 upload completed successfully") +
              " (HTTP " + uploadResp.status + ", " + formatBytes(file.size) + ").",
            "success"
          );
        }

        // Step 3: POST /documents/{docId}/analyze
        setProcessingState(true, apiClient.isMockMode() ? "Simulating document analysis..." : "Starting document analysis through API Gateway...");
        setStepState("analyze", "active", apiClient.isMockMode() ? "Mock call..." : "API request...");
        appendLog(apiClient.isMockMode()
          ? "Mock API: simulating POST /documents/" + uploadInfo.docId + "/analyze"
          : "Starting document analysis through API Gateway (POST /documents/" + uploadInfo.docId + "/analyze)...");
        const analyzeResp = await apiClient.analyzeDocument(uploadInfo.docId);

        if (runToken !== state.runToken) {
          return;
        }

        if (!analyzeResp.ok) {
          setStepState("analyze", "error", "HTTP " + analyzeResp.status);
          appendLog(
            (apiClient.isMockMode() ? "Mock POST /analyze" : "API Gateway POST /documents/" + uploadInfo.docId + "/analyze") +
              " -> HTTP " + analyzeResp.status + " " + analyzeResp.data.error.code,
            "error"
          );
          showErrorResult(analyzeResp.status, analyzeResp.data.error, {
            docId: uploadInfo.docId,
            documentType: uploadInfo.documentType,
            status: "FAILED",
            mode: uploadInfo.mode
          });
          setProcessingState(false);
          return;
        }

        if (analyzeResp.status === 200) {
          // Sync completion
          setStepState("analyze", "done", "200 Sync");
          setStepState("poll", "skipped", "Not needed");
          appendLog(apiClient.isMockMode()
            ? "Mock analysis completed (HTTP 200, sync DONE)."
            : "Document analysis completed successfully through API Gateway (HTTP 200, sync DONE).");
          renderFinalDocument(analyzeResp.data, 200);
          setProcessingState(false);
          return;
        }

        if (analyzeResp.status === 202) {
          // Async processing -> poll GET /documents/{docId}
          setStepState("analyze", "done", "202 Async");
          appendLog(apiClient.isMockMode()
            ? "Mock analysis started (HTTP 202, async ANALYZING; polling every 2.5s)."
            : "Analysis accepted (HTTP 202, ANALYZING); polling API Gateway every 2.5s.");
          renderDocumentSummary({
            docId: analyzeResp.data.docId,
            documentType: uploadInfo.documentType,
            status: analyzeResp.data.status,
            mode: analyzeResp.data.mode
          });
          setResultStatusBadge(analyzeResp.data.status);
          setProcessingState(true, "Polling GET /documents/{docId}...");
          pollUntilTerminal(uploadInfo.docId, runToken);
          return;
        }

        throw new Error("Unexpected HTTP status from /analyze: " + analyzeResp.status);
      } catch (err) {
        appendLog("Unexpected client error: " + err.message, "error");
        showErrorResult(null, { code: "CLIENT_ERROR", message: err.message }, null);
        setProcessingState(false);
      }
    }

    // Event bindings
    els.documentTypeSelect.addEventListener("change", function () {
      updateQueryConfigHint(Boolean(state.queryConfig));
    });

    els.dropZone.addEventListener("click", function () {
      if (!state.isProcessing) {
        els.fileInput.click();
      }
    });

    els.dropZone.addEventListener("keydown", function (e) {
      if ((e.key === "Enter" || e.key === " ") && !state.isProcessing) {
        e.preventDefault();
        els.fileInput.click();
      }
    });

    els.dropZone.addEventListener("dragover", function (e) {
      e.preventDefault();
      if (!state.isProcessing) {
        els.dropZone.classList.add("drag-over");
      }
    });

    els.dropZone.addEventListener("dragleave", function () {
      els.dropZone.classList.remove("drag-over");
    });

    els.dropZone.addEventListener("drop", function (e) {
      e.preventDefault();
      els.dropZone.classList.remove("drag-over");
      if (state.isProcessing) {
        return;
      }
      const files = e.dataTransfer && e.dataTransfer.files;
      if (files && files.length > 0) {
        handleFileSelected(files[0]);
      }
    });

    els.fileInput.addEventListener("change", function () {
      if (els.fileInput.files && els.fileInput.files.length > 0) {
        handleFileSelected(els.fileInput.files[0]);
      }
    });

    els.replaceFileBtn.addEventListener("click", function () {
      if (!state.isProcessing) {
        els.fileInput.click();
      }
    });

    els.removeFileBtn.addEventListener("click", removeSelectedFile);
    els.resetBtn.addEventListener("click", resetAll);

    els.uploadForm.addEventListener("submit", function (e) {
      e.preventDefault();
      runProcessingWorkflow();
    });

    // Boot
    try {
      populateMockScenarios();
    } catch (err) {
      console.warn("Could not initialize mode-specific presentation:", err);
    } finally {
      // Query setup is independent from labels and mock controls. Always start it,
      // even if optional mode-specific UI initialization fails.
      loadQueryConfig();
    }
  });
})(typeof window !== "undefined" ? window : globalThis);
