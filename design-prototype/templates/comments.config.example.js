/*
  Copy this file to comments.config.js beside the prototype and load it before
  proto-comments.js. This browser configuration is public by design: it carries
  no secret. Deployed Firestore rules, not the Firebase web config, protect the
  reviewers and their comments.
*/
const protoCommentsConfig = {
  prototypeId: 'replace-with-a-stable-prototype-id',
  prototypeUrl: 'https://example.github.io/prototype/',
  firebase: {
    apiKey: 'replace-with-firebase-web-api-key',
    authDomain: 'replace-with-project.firebaseapp.com',
    projectId: 'replace-with-project-id',
    appId: 'replace-with-firebase-app-id',
  },
  // This documents the review boundary for people; comments.rules enforces it.
  allowedEmailDomains: ['your-company.example'],
  // Omit to capture every body[data-*] switch except page/export. List keys to be explicit.
  stateKeys: ['auth', 'session', 'density', 'inv'],
};

globalThis.protoCommentsConfig = protoCommentsConfig;
globalThis.PROTO_COMMENTS_CONFIG = protoCommentsConfig;
if (typeof module !== 'undefined') module.exports = protoCommentsConfig;
