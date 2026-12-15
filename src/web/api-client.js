/**
 * Thin API client abstraction for the IDP frontend.
 *
 * Separates UI workflow logic from the underlying transport so Week 2 runs
 * against MockApiService and Week 2/3 integration can switch to fetch()
 * against API Gateway + S3 presigned URLs without rewriting app.js.
 */
(function (root) {
  "use strict";

  class IdpApiClient {
    /**
     * @param {{ useMockApi?: boolean, apiBaseUrl?: string, mockApi?: object }} options
     */
    constructor(options) {
      const opts = options || {};
      this.useMockApi = opts.useMockApi !== false;
      this.apiBaseUrl = (opts.apiBaseUrl || "").replace(/\/+$/, "");
      this.mockApi = opts.mockApi || null;
    }

    isMockMode() {
      return this.useMockApi;
    }

    setQueryConfig(queryConfig) {
      if (this.mockApi && typeof this.mockApi.setQueryConfig === "function") {
        this.mockApi.setQueryConfig(queryConfig);
      }
    }

    setMockScenario(scenario) {
      if (this.mockApi && typeof this.mockApi.setScenario === "function") {
        this.mockApi.setScenario(scenario);
      }
    }

    getMockScenarios() {
      if (this.mockApi && typeof this.mockApi.getScenarios === "function") {
        return this.mockApi.getScenarios();
      }
      return [];
    }

    async createDocument(payload) {
      if (this.useMockApi) {
        return this.mockApi.createDocument(payload);
      }
      throw new Error(
        "Real API mode is disabled in SV2 Week 2 mock deliverable. Enable after backend integration."
      );
    }

    async uploadFileToPresignedUrl(uploadInfo, file, resolvedContentType) {
      if (this.useMockApi) {
        return this.mockApi.simulateUpload(uploadInfo, {
          name: file.name,
          size: file.size,
          type: resolvedContentType || file.type
        });
      }
      throw new Error(
        "Real S3 presigned PUT upload is disabled in SV2 Week 2 mock deliverable."
      );
    }

    async analyzeDocument(docId) {
      if (this.useMockApi) {
        return this.mockApi.analyzeDocument(docId);
      }
      throw new Error(
        "Real API mode is disabled in SV2 Week 2 mock deliverable. Enable after backend integration."
      );
    }

    async getDocument(docId) {
      if (this.useMockApi) {
        return this.mockApi.getDocument(docId);
      }
      throw new Error(
        "Real API mode is disabled in SV2 Week 2 mock deliverable. Enable after backend integration."
      );
    }
  }

  const exportsObj = {
    IdpApiClient: IdpApiClient
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportsObj;
  } else {
    root.IdpApiClientModule = exportsObj;
  }
})(typeof window !== "undefined" ? window : globalThis);
