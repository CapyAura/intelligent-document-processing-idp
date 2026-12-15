/**
 * Example configuration for the SV2 frontend.
 *
 * Copy this file to `src/web/config.js` for local use.
 * `src/web/config.js` is listed in `.gitignore` so each team member can keep
 * their own AWS Learner Lab API Gateway URL without committing it.
 *
 * IMPORTANT: Never store AWS access keys, secret keys, or presigned URLs here.
 */
window.APP_CONFIG = {
  // Placeholder API Gateway base URL (stage: prod, per SV2-DECISIONS.md).
  // Replace in local `config.js` when connecting to the real backend.
  apiBaseUrl: "https://YOUR_API_ID.execute-api.us-east-1.amazonaws.com/prod",

  // Week 2 frontend starts in mock mode (no real AWS calls).
  useMockApi: true,

  // Polling interval in milliseconds when POST /analyze returns HTTP 202 (contract: 2-3s).
  pollIntervalMs: 2500,

  // Path to the shared query configuration when served from the repository root.
  queryConfigPath: "../../config/query-config.json"
};
