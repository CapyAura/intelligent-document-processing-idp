/**
 * Mock API for SV2 Week 2 Frontend Development.
 *
 * Implements the three mandatory endpoints from docs/architecture/api-contract.md (v0.8):
 * - POST /documents                    -> 201 Created
 * - POST /documents/{docId}/analyze    -> 200 (sync: PNG/JPEG) or 202 (async: PDF)
 * - GET  /documents/{docId}            -> 200 (poll progression ANALYZING -> DONE / FAILED)
 *
 * Also simulates direct-to-S3 presigned PUT upload without any real AWS calls.
 */
(function (root) {
  "use strict";

  const DEFAULT_MAX_UPLOAD_BYTES = 5 * 1024 * 1024; // 5242880 (5 MB per contract v0.8)
  const DEFAULT_LOW_CONFIDENCE_THRESHOLD = 80;
  const DEFAULT_EXPIRES_IN = 900;

  const SUPPORTED_MIME_MODES = Object.freeze({
    "image/png": "sync",
    "image/jpeg": "sync",
    "application/pdf": "async"
  });

  const MIME_EXTENSIONS = Object.freeze({
    "image/png": "png",
    "image/jpeg": "jpg",
    "application/pdf": "pdf"
  });

  // Exact nine document type keys from config/query-config.json.
  const VALID_DOCUMENT_TYPES = Object.freeze([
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

  // Sample realistic values keyed by query alias name (does not duplicate query-config.json).
  const SAMPLE_VALUES_BY_ALIAS = Object.freeze({
    party_a_company_name: "Vertex Logistics JSC",
    party_a_tax_id: "0314567890",
    party_a_address: "120 Nguyen Hue Blvd, District 1, Ho Chi Minh City",
    party_a_representative: "Nguyen Minh Tuan",
    party_b_company_name: "ABC Cloud Services Co., Ltd.",
    party_b_tax_id: "0309876543",
    party_b_address: "45 Le Loi St, District 1, Ho Chi Minh City",
    party_b_representative: "Tran Thu Ha",
    total_contract_value: "$24,500.00",
    contract_term: "12 months",
    payment_date: "5th of each month",
    contract_number: "HD-2026-0142",
    signing_date: "2026-11-15",
    company_name: "Pacific Tech Solutions Ltd.",
    tax_id: "0108234567",
    address: "88 Tran Hung Dao St, Hoan Kiem, Hanoi",
    authorized_representative: "Le Hoang Nam",
    full_name: "Pham Gia Bao",
    date_of_birth: "1998-04-22",
    id_number: "079098004321",
    permanent_address: "214 Vo Van Tan St, District 3, Ho Chi Minh City",
    phone: "0903 456 789",
    phone_number: "0903 456 789",
    job_title: "Cloud Support Engineer",
    workplace: "Ho Chi Minh City Campus",
    contract_type: "Indefinite term",
    start_date: "2026-12-01",
    end_date: "2027-11-30",
    monthly_salary: "$1,450.00",
    salary_payment_date: "10th of each month",
    probation_period: "2 months",
    lessor_full_name: "Doan Thanh Phong",
    lessor_id_number: "079085001122",
    lessor_address: "19 Hai Ba Trung St, District 1, Ho Chi Minh City",
    business_name: "Green Leaf Studio Co., Ltd.",
    lessee_tax_id: "0316543210",
    lessee_representative: "Vo Khanh Linh",
    lessee_address: "302 Dien Bien Phu St, Binh Thanh, Ho Chi Minh City",
    monthly_rent: "$1,800.00",
    deposit: "$3,600.00",
    rent_payment_date: "1st of each month",
    seller_company_name: "Mekong Industrial Equipment JSC",
    seller_tax_id: "0311122334",
    seller_address: "15 Industrial Zone 2, Binh Duong",
    seller_representative: "Hoang Duc Anh",
    buyer_company_name: "Saigon Manufacturing Co., Ltd.",
    buyer_tax_id: "0319988776",
    buyer_address: "72 Cong Hoa St, Tan Binh, Ho Chi Minh City",
    buyer_representative: "Nguyen Ngoc Mai",
    total_goods_value: "$48,900.00",
    delivery_date: "2026-12-20",
    delivery_address: "Warehouse B4, Thu Duc City, Ho Chi Minh City",
    payment_method: "Bank transfer",
    department: "Information Technology",
    position: "Software Developer",
    leave_start_date: "2026-12-18",
    number_of_leave_days: "3 days",
    reason: "Family matters",
    application_date: "2026-12-12",
    student_id: "24110126",
    class: "CLCO332779-01",
    faculty: "Faculty of Information Technology",
    academic_year: "2025-2026",
    issue_date: "2026-12-10",
    voucher_number: "PC-2026-089",
    date_prepared: "2026-12-11",
    account_number: "1903 4567 8910 12",
    description: "Office cloud workshop supplies",
    amount: "$320.00",
    current_department: "Operations",
    current_position: "Operations Analyst",
    requested_department: "Cloud Infrastructure"
  });

  const MOCK_SCENARIOS = Object.freeze([
    { id: "normal", label: "Normal flow (PNG/JPG: 200 sync | PDF: 202 async -> DONE)" },
    { id: "async_failed", label: "Async job FAILED (PDF: 202 -> poll -> 200 status: FAILED)" },
    { id: "error_400_bad_request", label: "400 BAD_REQUEST (POST /documents)" },
    { id: "error_400_upload_not_found", label: "400 UPLOAD_NOT_FOUND (missing object at /analyze)" },
    { id: "error_404_not_found", label: "404 NOT_FOUND (unknown docId)" },
    { id: "error_409_conflict", label: "409 CONFLICT (analyze while ANALYZING)" },
    { id: "error_413_file_too_large", label: "413 FILE_TOO_LARGE (HeadObject > maxUploadBytes)" },
    { id: "error_415_unsupported_type", label: "415 UNSUPPORTED_TYPE (unsupported MIME type)" },
    { id: "error_429_throttled", label: "429 THROTTLED (Lab concurrency limit 10)" },
    { id: "error_500_internal", label: "500 INTERNAL (async StartDocumentAnalysis / DB error)" },
    { id: "error_500_textract_failed", label: "500 TEXTRACT_FAILED (sync AnalyzeDocument error)" }
  ]);

  function generateUuidV4() {
    if (root.crypto && typeof root.crypto.randomUUID === "function") {
      return root.crypto.randomUUID();
    }
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, function (c) {
      const r = (Math.random() * 16) | 0;
      const v = c === "x" ? r : (r & 0x3) | 0x8;
      return v.toString(16);
    });
  }

  function nowIsoUtc() {
    return new Date().toISOString().replace(/\.\d{3}Z$/, "Z");
  }

  function delay(ms) {
    return new Promise(function (resolve) {
      setTimeout(resolve, ms);
    });
  }

  function buildErrorResponse(status, code, message) {
    return {
      ok: false,
      status: status,
      data: {
        error: {
          code: code,
          message: message
        }
      }
    };
  }

  function buildSuccessResponse(status, data) {
    return {
      ok: true,
      status: status,
      data: data
    };
  }

  class MockApiService {
    constructor(options) {
      const opts = options || {};
      this.simulatedLatencyMs = typeof opts.simulatedLatencyMs === "number" ? opts.simulatedLatencyMs : 250;
      this.scenario = opts.scenario || "normal";
      this.queryConfig = opts.queryConfig || null;
      this.documents = new Map();
    }

    setScenario(scenario) {
      this.scenario = scenario || "normal";
    }

    getScenarios() {
      return MOCK_SCENARIOS;
    }

    setQueryConfig(queryConfig) {
      this.queryConfig = queryConfig || null;
    }

    resetStore() {
      this.documents.clear();
    }

    _getAliasesForDocumentType(documentType) {
      const types = this.queryConfig && this.queryConfig.document_types;
      if (types && types[documentType] && Array.isArray(types[documentType].queries)) {
        return types[documentType].queries.map(function (q) {
          return q.alias;
        });
      }
      // Minimal fallback aliases only if query-config.json could not be loaded (e.g. file://).
      return [
        "document_reference",
        "primary_party_name",
        "issue_date",
        "secondary_detail",
        "unclear_handwriting_note",
        "optional_remarks",
        "total_amount"
      ];
    }

    _generateMockFields(documentType) {
      const aliases = this._getAliasesForDocumentType(documentType);
      const fields = {};
      const highScores = [98.7, 96.4, 93.8, 91.2, 89.5, 86.4, 84.1, 95.0, 92.3];

      aliases.forEach(function (alias, idx) {
        const sampleVal = SAMPLE_VALUES_BY_ALIAS[alias] || ("Mock value for " + alias);

        if (idx === 3) {
          // Low confidence (< 80) but present
          fields[alias] = {
            value: sampleVal,
            confidence: 62.4
          };
        } else if (idx === 4) {
          // Explicitly tests confidence = 0 (not missing!)
          fields[alias] = {
            value: "(partially obscured scan)",
            confidence: 0
          };
        } else if (idx === 5) {
          // Explicitly tests missing result (value: null, confidence: null)
          fields[alias] = {
            value: null,
            confidence: null
          };
        } else {
          fields[alias] = {
            value: sampleVal,
            confidence: highScores[idx % highScores.length]
          };
        }
      });

      return fields;
    }

    /**
     * POST /documents
     * @param {{ filename: string, contentType: string, documentType: string }} payload
     */
    async createDocument(payload) {
      if (this.simulatedLatencyMs > 0) {
        await delay(this.simulatedLatencyMs);
      }

      if (this.scenario === "error_400_bad_request") {
        return buildErrorResponse(
          400,
          "BAD_REQUEST",
          "Thiếu trường bắt buộc hoặc documentType không hợp lệ"
        );
      }
      if (this.scenario === "error_415_unsupported_type") {
        return buildErrorResponse(
          415,
          "UNSUPPORTED_TYPE",
          "Định dạng tệp không được hỗ trợ (chỉ nhận PDF, PNG, JPEG)"
        );
      }

      if (!payload || !payload.filename || !payload.contentType || !payload.documentType) {
        return buildErrorResponse(
          400,
          "BAD_REQUEST",
          "Thiếu filename, contentType hoặc documentType"
        );
      }

      if (VALID_DOCUMENT_TYPES.indexOf(payload.documentType) === -1) {
        return buildErrorResponse(
          400,
          "BAD_REQUEST",
          "documentType không nằm trong danh sách hỗ trợ: " + payload.documentType
        );
      }

      const mode = SUPPORTED_MIME_MODES[payload.contentType];
      if (!mode) {
        return buildErrorResponse(
          415,
          "UNSUPPORTED_TYPE",
          "Định dạng tệp không được hỗ trợ (chỉ nhận PDF, PNG, JPEG)"
        );
      }

      const docId = generateUuidV4();
      const ext = MIME_EXTENSIONS[payload.contentType];
      const createdAt = nowIsoUtc();

      const record = {
        docId: docId,
        filename: payload.filename,
        contentType: payload.contentType,
        documentType: payload.documentType,
        mode: mode,
        status: "CREATED",
        createdAt: createdAt,
        updatedAt: createdAt,
        uploaded: false,
        uploadedSize: 0,
        uploadedContentType: null,
        pollCount: 0,
        pageCount: null,
        fields: null,
        error: null,
        scenarioAtCreate: this.scenario
      };
      this.documents.set(docId, record);

      return buildSuccessResponse(201, {
        docId: docId,
        documentType: payload.documentType,
        mode: mode,
        status: "CREATED",
        uploadUrl: "https://mock-s3.local/mock-idp-bucket/uploads/" + docId + "." + ext + "?X-Mock-Upload=true",
        uploadMethod: "PUT",
        uploadHeaders: {
          "Content-Type": payload.contentType
        },
        expiresIn: DEFAULT_EXPIRES_IN,
        maxUploadBytes: DEFAULT_MAX_UPLOAD_BYTES
      });
    }

    /**
     * Simulated direct PUT to S3 presigned URL.
     * Never sends data to AWS or external servers.
     */
    async simulateUpload(uploadInfo, fileMeta) {
      if (this.simulatedLatencyMs > 0) {
        await delay(Math.max(150, Math.round(this.simulatedLatencyMs * 0.8)));
      }

      if (!uploadInfo || !uploadInfo.uploadUrl || !uploadInfo.docId) {
        return buildErrorResponse(400, "BAD_REQUEST", "Thông tin upload giả lập không hợp lệ");
      }

      const record = this.documents.get(uploadInfo.docId);
      if (!record) {
        return buildErrorResponse(404, "NOT_FOUND", "Không tìm thấy tài liệu");
      }

      // Simulate missing object on S3 when testing UPLOAD_NOT_FOUND scenario
      if (this.scenario === "error_400_upload_not_found") {
        record.uploaded = false;
        return buildSuccessResponse(200, {
          simulated: true,
          uploaded: false,
          note: "Simulated skipped S3 object so /analyze triggers UPLOAD_NOT_FOUND"
        });
      }

      if (uploadInfo.uploadMethod !== "PUT") {
        return buildErrorResponse(400, "BAD_REQUEST", "uploadMethod phải là PUT");
      }

      const expectedType = uploadInfo.uploadHeaders && uploadInfo.uploadHeaders["Content-Type"];
      const actualType = fileMeta && fileMeta.type;
      if (!expectedType || expectedType !== actualType) {
        return buildErrorResponse(
          403,
          "SIGNATURE_MISMATCH",
          "Content-Type header không khớp với presigned URL đã ký"
        );
      }

      record.uploaded = true;
      record.uploadedSize = fileMeta && typeof fileMeta.size === "number" ? fileMeta.size : 0;
      record.uploadedContentType = actualType;
      record.updatedAt = nowIsoUtc();

      return buildSuccessResponse(200, {
        simulated: true,
        uploaded: true,
        uploadUrl: uploadInfo.uploadUrl,
        bytesTransferred: record.uploadedSize
      });
    }

    /**
     * POST /documents/{docId}/analyze
     */
    async analyzeDocument(docId) {
      if (this.simulatedLatencyMs > 0) {
        await delay(this.simulatedLatencyMs);
      }

      if (this.scenario === "error_404_not_found") {
        return buildErrorResponse(404, "NOT_FOUND", "Không tìm thấy tài liệu");
      }
      if (this.scenario === "error_409_conflict") {
        return buildErrorResponse(
          409,
          "CONFLICT",
          "Tài liệu đang ở trạng thái ANALYZING, không thể chạy lại"
        );
      }
      if (this.scenario === "error_413_file_too_large") {
        return buildErrorResponse(
          413,
          "FILE_TOO_LARGE",
          "Kích thước tệp vượt quá giới hạn cho phép (5 MB)"
        );
      }
      if (this.scenario === "error_429_throttled") {
        return buildErrorResponse(
          429,
          "THROTTLED",
          "Hệ thống đang chạm giới hạn đồng thời của Lab, vui lòng thử lại sau"
        );
      }
      if (this.scenario === "error_500_internal") {
        return buildErrorResponse(
          500,
          "INTERNAL",
          "Lỗi nội bộ khi khởi tạo tác vụ Textract hoặc ghi DynamoDB"
        );
      }
      if (this.scenario === "error_500_textract_failed") {
        return buildErrorResponse(
          500,
          "TEXTRACT_FAILED",
          "Textract không đọc được tài liệu trong quá trình xử lý đồng bộ"
        );
      }

      const record = this.documents.get(docId);
      if (!record) {
        return buildErrorResponse(404, "NOT_FOUND", "Không tìm thấy tài liệu");
      }

      if (!record.uploaded || this.scenario === "error_400_upload_not_found") {
        return buildErrorResponse(
          400,
          "UPLOAD_NOT_FOUND",
          "Chưa tìm thấy tệp đã tải lên trên S3 để phân tích"
        );
      }

      if (record.uploadedSize > DEFAULT_MAX_UPLOAD_BYTES) {
        return buildErrorResponse(
          413,
          "FILE_TOO_LARGE",
          "Kích thước tệp vượt quá giới hạn cho phép (5 MB)"
        );
      }

      if (!SUPPORTED_MIME_MODES[record.uploadedContentType]) {
        return buildErrorResponse(
          415,
          "UNSUPPORTED_TYPE",
          "Định dạng tệp không được hỗ trợ (chỉ nhận PDF, PNG, JPEG)"
        );
      }

      if (record.status === "ANALYZING") {
        return buildErrorResponse(
          409,
          "CONFLICT",
          "Tài liệu đang được phân tích, vui lòng chờ hoàn tất"
        );
      }

      // Clear previous run fields before starting (contract v0.8)
      record.status = "ANALYZING";
      record.fields = null;
      record.error = null;
      record.pageCount = null;
      record.pollCount = 0;
      record.updatedAt = nowIsoUtc();

      if (record.mode === "sync") {
        // PNG / JPEG: synchronous completion -> HTTP 200
        record.status = "DONE";
        record.pageCount = 1;
        record.fields = this._generateMockFields(record.documentType);
        record.updatedAt = nowIsoUtc();

        return buildSuccessResponse(200, {
          docId: record.docId,
          documentType: record.documentType,
          mode: "sync",
          status: "DONE",
          createdAt: record.createdAt,
          updatedAt: record.updatedAt,
          pageCount: record.pageCount,
          lowConfidenceThreshold: DEFAULT_LOW_CONFIDENCE_THRESHOLD,
          fields: record.fields,
          error: null
        });
      }

      // PDF: asynchronous start -> HTTP 202
      return buildSuccessResponse(202, {
        docId: record.docId,
        status: "ANALYZING",
        mode: "async"
      });
    }

    /**
     * GET /documents/{docId}
     */
    async getDocument(docId) {
      if (this.simulatedLatencyMs > 0) {
        await delay(Math.max(120, Math.round(this.simulatedLatencyMs * 0.7)));
      }

      if (this.scenario === "error_404_not_found") {
        return buildErrorResponse(404, "NOT_FOUND", "Không tìm thấy tài liệu");
      }

      const record = this.documents.get(docId);
      if (!record) {
        return buildErrorResponse(404, "NOT_FOUND", "Không tìm thấy tài liệu");
      }

      if (record.status === "ANALYZING") {
        record.pollCount += 1;
        record.updatedAt = nowIsoUtc();

        // First poll returns ANALYZING so the UI visibly performs polling;
        // second poll transitions to DONE or FAILED.
        if (record.pollCount < 2) {
          return buildSuccessResponse(200, {
            docId: record.docId,
            documentType: record.documentType,
            mode: record.mode,
            status: "ANALYZING",
            createdAt: record.createdAt,
            updatedAt: record.updatedAt,
            lowConfidenceThreshold: DEFAULT_LOW_CONFIDENCE_THRESHOLD,
            fields: null,
            error: null
          });
        }

        if (this.scenario === "async_failed") {
          record.status = "FAILED";
          record.pageCount = 3;
          record.fields = null;
          record.error = {
            code: "TEXTRACT_FAILED",
            message: "Textract không đọc được tài liệu"
          };
        } else {
          record.status = "DONE";
          record.pageCount = 3;
          record.fields = this._generateMockFields(record.documentType);
          record.error = null;
        }
      }

      const body = {
        docId: record.docId,
        documentType: record.documentType,
        mode: record.mode,
        status: record.status,
        createdAt: record.createdAt,
        updatedAt: record.updatedAt,
        lowConfidenceThreshold: DEFAULT_LOW_CONFIDENCE_THRESHOLD,
        fields: record.fields,
        error: record.error
      };

      if (typeof record.pageCount === "number") {
        body.pageCount = record.pageCount;
      }

      return buildSuccessResponse(200, body);
    }
  }

  const exportsObj = {
    MockApiService: MockApiService,
    MOCK_SCENARIOS: MOCK_SCENARIOS,
    VALID_DOCUMENT_TYPES: VALID_DOCUMENT_TYPES,
    SUPPORTED_MIME_MODES: SUPPORTED_MIME_MODES,
    DEFAULT_MAX_UPLOAD_BYTES: DEFAULT_MAX_UPLOAD_BYTES,
    DEFAULT_LOW_CONFIDENCE_THRESHOLD: DEFAULT_LOW_CONFIDENCE_THRESHOLD
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportsObj;
  } else {
    root.MockApiModule = exportsObj;
  }
})(typeof window !== "undefined" ? window : globalThis);
