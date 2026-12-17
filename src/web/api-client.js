/**
 * Thin API client abstraction for the IDP frontend.
 *
 * Separates UI workflow logic from the underlying transport so Week 2 runs
 * against MockApiService or fetch() against API Gateway + S3 presigned URLs.
 */
(function (root) {
  "use strict";

  class IdpApiClient {
    /**
     * @param {{ useMockApi?: boolean, apiBaseUrl?: string, mockApi?: object, fetchImpl?: Function }} options
     */
    constructor(options) {
      const opts = options || {};
      this.useMockApi = opts.useMockApi !== false;
      this.apiBaseUrl = (opts.apiBaseUrl || "").replace(/\/+$/, "");
      this.mockApi = opts.mockApi || null;
      this.fetchImpl = opts.fetchImpl || (typeof root.fetch === "function" ? root.fetch.bind(root) : null);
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
      return this._request("/documents", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload || {})
      });
    }

    async uploadFileToPresignedUrl(uploadInfo, file, resolvedContentType) {
      if (this.useMockApi) {
        return this.mockApi.simulateUpload(uploadInfo, {
          name: file.name,
          size: file.size,
          type: resolvedContentType || file.type
        });
      }
      if (!uploadInfo || !uploadInfo.uploadUrl || !uploadInfo.uploadMethod) {
        return this._clientError("BAD_UPLOAD_INFO", "Backend did not return a valid presigned upload URL and method.");
      }
      if (!file) {
        return this._clientError("BAD_UPLOAD_FILE", "No file was provided for upload.");
      }
      return this._requestUrl(uploadInfo.uploadUrl, {
        method: uploadInfo.uploadMethod,
        headers: uploadInfo.uploadHeaders || {},
        body: file
      });
    }

    async analyzeDocument(docId) {
      if (this.useMockApi) {
        return this.mockApi.analyzeDocument(docId);
      }
      return this._request("/documents/" + encodeURIComponent(docId) + "/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: "{}"
      });
    }

    async getDocument(docId) {
      if (this.useMockApi) {
        return this.mockApi.getDocument(docId);
      }
      return this._request("/documents/" + encodeURIComponent(docId), { method: "GET" });
    }

    _clientError(code, message) {
      return { ok: false, status: 0, data: { error: { code: code, message: message } } };
    }

    async _request(path, options) {
      if (!this.apiBaseUrl) {
        return this._clientError("CONFIGURATION_ERROR", "Set apiBaseUrl in src/web/config.js before using the real API.");
      }
      return this._requestUrl(this.apiBaseUrl + path, options);
    }

    async _requestUrl(url, options) {
      if (!this.fetchImpl) {
        return this._clientError("FETCH_UNAVAILABLE", "This browser does not provide the Fetch API.");
      }

      let response;
      try {
        response = await this.fetchImpl(url, options);
      } catch (err) {
        return this._clientError(
          "NETWORK_ERROR",
          "Request failed. Check network access and API/S3 CORS configuration." +
            (err && err.message ? " " + err.message : "")
        );
      }

      let data = null;
      const responseText = await response.text();
      if (responseText) {
        try {
          data = JSON.parse(responseText);
        } catch (err) {
          data = { error: { code: "INVALID_RESPONSE", message: "Server returned a non-JSON response." } };
        }
      }

      if (response.ok) {
        return { ok: true, status: response.status, data: data };
      }

      // Preserve the API contract error envelope. For S3/XML or gateway errors,
      // expose a compact message while keeping the same shape consumed by app.js.
      const envelope = data && data.error;
      const error = envelope && typeof envelope === "object"
        ? envelope
        : {
            code: "HTTP_ERROR",
            message: (data && data.message) || (responseText ? responseText.slice(0, 500) : "Request failed.")
          };
      return { ok: false, status: response.status, data: { error: error } };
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
