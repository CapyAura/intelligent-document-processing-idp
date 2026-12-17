"use strict";

const assert = require("node:assert/strict");
const { IdpApiClient } = require("./api-client.js");
const { MockApiService } = require("./mock-api.js");

function response(status, body) {
  return {
    ok: status >= 200 && status < 300,
    status,
    async text() {
      return body === null ? "" : JSON.stringify(body);
    }
  };
}

async function testRealSyncAndAsyncRequests() {
  const calls = [];
  const replies = [
    response(201, { docId: "doc-1", uploadUrl: "https://s3.example/upload", uploadMethod: "PUT", uploadHeaders: { "Content-Type": "image/png" } }),
    response(200, { docId: "doc-1", status: "DONE", fields: { x: { value: null, confidence: null }, y: { value: "zero", confidence: 0 }, z: { value: "low", confidence: 42 } } }),
    response(201, { docId: "doc-2", uploadUrl: "https://s3.example/upload-pdf", uploadMethod: "PUT", uploadHeaders: { "Content-Type": "application/pdf" } }),
    response(202, { docId: "doc-2", status: "ANALYZING", mode: "async" }),
    response(200, { docId: "doc-2", status: "DONE", fields: {} })
  ];
  const client = new IdpApiClient({
    useMockApi: false,
    apiBaseUrl: "https://api.example/prod/",
    fetchImpl: async (url, options) => {
      calls.push({ url, options });
      return replies.shift();
    }
  });

  const created = await client.createDocument({ filename: "a.png", contentType: "image/png", documentType: "leave-application" });
  assert.equal(created.status, 201);
  const sync = await client.analyzeDocument("doc-1");
  assert.equal(sync.status, 200);
  assert.equal(sync.data.fields.x.confidence, null);
  assert.equal(sync.data.fields.y.confidence, 0);
  assert.equal(sync.data.fields.z.confidence, 42);

  const pdf = await client.createDocument({ filename: "a.pdf", contentType: "application/pdf", documentType: "leave-application" });
  assert.equal((await client.analyzeDocument(pdf.data.docId)).status, 202);
  assert.equal((await client.getDocument("doc-2")).data.status, "DONE");
  assert.equal(calls[0].url, "https://api.example/prod/documents");
  assert.equal(calls[1].url, "https://api.example/prod/documents/doc-1/analyze");
  assert.equal(calls[1].options.body, "{}");
  assert.equal(calls[3].url, "https://api.example/prod/documents/doc-2/analyze");
  assert.equal(calls[4].url, "https://api.example/prod/documents/doc-2");
}

async function testPresignedUploadUsesReturnedMethodHeadersAndFile() {
  const file = new Blob(["sample"], { type: "image/png" });
  const headers = { "Content-Type": "image/png", "x-test-signed": "keep" };
  let request;
  const client = new IdpApiClient({
    useMockApi: false,
    apiBaseUrl: "https://api.example/prod",
    fetchImpl: async (url, options) => {
      request = { url, options };
      return response(200, null);
    }
  });
  const result = await client.uploadFileToPresignedUrl(
    { uploadUrl: "https://bucket.example/signed", uploadMethod: "PUT", uploadHeaders: headers },
    file,
    "image/png"
  );
  assert.equal(result.ok, true);
  assert.equal(request.url, "https://bucket.example/signed");
  assert.equal(request.options.method, "PUT");
  assert.deepEqual(request.options.headers, headers);
  assert.equal(request.options.body, file);
}

async function testErrorsAndFailedStatus() {
  const replies = [
    response(409, { error: { code: "CONFLICT", message: "busy" } }),
    response(200, { docId: "doc-3", status: "FAILED", fields: null, error: { code: "TEXTRACT_FAILED", message: "failed" } }),
    response(403, { message: "SignatureDoesNotMatch" })
  ];
  const client = new IdpApiClient({
    useMockApi: false,
    apiBaseUrl: "https://api.example/prod",
    fetchImpl: async () => replies.shift()
  });
  const conflict = await client.analyzeDocument("doc-3");
  assert.equal(conflict.ok, false);
  assert.equal(conflict.status, 409);
  assert.equal(conflict.data.error.code, "CONFLICT");
  const failedJob = await client.getDocument("doc-3");
  assert.equal(failedJob.ok, true);
  assert.equal(failedJob.data.status, "FAILED");
  assert.equal(failedJob.data.error.code, "TEXTRACT_FAILED");
  const uploadError = await client.uploadFileToPresignedUrl(
    { uploadUrl: "https://bucket.example/signed", uploadMethod: "PUT", uploadHeaders: {} },
    new Blob(["x"])
  );
  assert.equal(uploadError.status, 403);
  assert.equal(uploadError.data.error.code, "HTTP_ERROR");
  assert.match(uploadError.data.error.message, /SignatureDoesNotMatch/);
}

async function testNetworkAndConfigurationErrors() {
  const missingConfig = await new IdpApiClient({ useMockApi: false }).getDocument("x");
  assert.equal(missingConfig.data.error.code, "CONFIGURATION_ERROR");
  const network = await new IdpApiClient({
    useMockApi: false,
    apiBaseUrl: "https://api.example/prod",
    fetchImpl: async () => { throw new Error("blocked by CORS"); }
  }).getDocument("x");
  assert.equal(network.data.error.code, "NETWORK_ERROR");
}

async function testMockBehaviorRemainsDelegated() {
  const mockApi = new MockApiService({ simulatedLatencyMs: 0 });
  const client = new IdpApiClient({ useMockApi: true, mockApi });
  const created = await client.createDocument({ filename: "a.jpg", contentType: "image/jpeg", documentType: "leave-application" });
  assert.equal(created.status, 201);
  assert.equal(client.isMockMode(), true);
}

(async () => {
  await testRealSyncAndAsyncRequests();
  await testPresignedUploadUsesReturnedMethodHeadersAndFile();
  await testErrorsAndFailedStatus();
  await testNetworkAndConfigurationErrors();
  await testMockBehaviorRemainsDelegated();
  process.stdout.write("Real API client and Mock API tests passed.\n");
})().catch((err) => {
  process.stderr.write((err.stack || String(err)) + "\n");
  process.exitCode = 1;
});
