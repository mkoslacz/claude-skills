'use strict';

const test = require('node:test');
const { assertFails, assertSucceeds, initializeTestEnvironment } = require('@firebase/rules-unit-testing');
const {
  collection,
  deleteDoc,
  doc,
  getDoc,
  getDocs,
  serverTimestamp,
  setDoc,
  updateDoc,
  writeBatch,
} = require('firebase/firestore');

const EMULATOR = process.env.FIRESTORE_EMULATOR_HOST;

const anchor = {
  label: 'Checkout',
  lang: 'en',
  page: 'checkout.html',
  rx: 0.5,
  ry: 0.5,
  selector: '#pay',
  selectorKind: 'id',
  state: {},
  text: 'Pay',
  viewport: 'desktop',
};

function threadData(email, uid, status = 'open', createdAt = serverTimestamp()) {
  return {
    anchor,
    createdAt,
    createdBy: { email, name: email, uid },
    orphaned: false,
    resolvedAt: null,
    resolvedBy: null,
    status,
    updatedAt: createdAt,
  };
}

function messageData(email, uid, createdAt = serverTimestamp()) {
  return {
    agent: false,
    author: { email, name: email, uid },
    body: 'Reviewer reply',
    createdAt,
  };
}

function auth(environment, uid, email, verified = true) {
  return environment.authenticatedContext(uid, { email, email_verified: verified }).firestore();
}

test(
  'generated rules admit one exact configured domain and deny every boundary alias',
  { skip: !EMULATOR },
  async () => {
    const [host, rawPort] = EMULATOR.split(':');
    const environment = await initializeTestEnvironment({
      projectId: process.env.COMMENT_EMULATOR_PROJECT,
      firestore: { host, port: Number(rawPort) },
    });
    const admitted = auth(environment, 'domain-uid', 'person@acme.example');
    const caseVariant = auth(environment, 'case-domain-uid', 'PERSON@ACME.EXAMPLE');
    const ordinary = auth(environment, 'ordinary-uid', 'ordinary@example.test');
    const owner = auth(environment, 'owner-uid', 'owner@example.test');
    const denied = [
      environment.unauthenticatedContext().firestore(),
      auth(environment, 'unverified-uid', 'person@acme.example', false),
      auth(environment, 'subdomain-uid', 'person@sub.acme.example'),
      auth(environment, 'suffix-uid', 'person@acme.example.evil'),
      auth(environment, 'different-uid', 'person@notacme.example'),
      auth(environment, 'lookalike-uid', 'person@evilacme.example'),
    ];

    try {
      await environment.withSecurityRulesDisabled(async context => {
        const db = context.firestore();
        await Promise.all([
          setDoc(doc(db, 'allowed', 'ordinary@example.test'), { user: 'reviewer' }),
          setDoc(doc(db, 'allowed', 'owner@example.test'), { user: 'owner' }),
          setDoc(doc(db, 'prototypes', 'p', 'threads', 'seed'), threadData('owner@example.test', 'owner-uid')),
        ]);
      });

      await assertSucceeds(getDoc(doc(admitted, 'prototypes', 'p', 'threads', 'seed')));
      await assertSucceeds(getDoc(doc(caseVariant, 'prototypes', 'p', 'threads', 'seed')));
      await assertSucceeds(getDoc(doc(ordinary, 'prototypes', 'p', 'threads', 'seed')));
      for (const db of denied) {
        await assertFails(getDoc(doc(db, 'prototypes', 'p', 'threads', 'seed')));
      }

      const domainThread = doc(admitted, 'prototypes', 'p', 'threads', 'domain-created');
      await assertSucceeds(setDoc(domainThread, threadData('person@acme.example', 'domain-uid')));
      const reply = messageData('person@acme.example', 'domain-uid');
      const replyBatch = writeBatch(admitted);
      replyBatch.update(domainThread, { updatedAt: reply.createdAt });
      replyBatch.set(doc(admitted, 'prototypes', 'p', 'threads', 'domain-created', 'messages', 'reply'), reply);
      await assertSucceeds(replyBatch.commit());
      await assertSucceeds(
        updateDoc(domainThread, {
          resolvedAt: serverTimestamp(),
          resolvedBy: { email: 'person@acme.example', uid: 'domain-uid' },
          status: 'resolved',
          updatedAt: serverTimestamp(),
        })
      );

      const caseThread = doc(caseVariant, 'prototypes', 'p', 'threads', 'case-created');
      await assertSucceeds(setDoc(caseThread, threadData('PERSON@ACME.EXAMPLE', 'case-domain-uid')));
      const ordinaryThread = doc(ordinary, 'prototypes', 'p', 'threads', 'allowlist-created');
      await assertSucceeds(setDoc(ordinaryThread, threadData('ordinary@example.test', 'ordinary-uid')));

      for (const [index, db] of denied.entries()) {
        await assertFails(
          setDoc(
            doc(db, 'prototypes', 'p', 'threads', `denied-${index}`),
            threadData('person@acme.example', 'domain-uid')
          )
        );
      }

      await assertFails(getDocs(collection(admitted, 'allowed')));
      await assertFails(setDoc(doc(admitted, 'allowed', 'person@acme.example'), { user: 'owner' }));
      await assertFails(updateDoc(domainThread, { status: 'deleting', updatedAt: '2026-08-08T12:03:00.000Z' }));
      await assertFails(deleteDoc(domainThread));
      await assertFails(
        updateDoc(domainThread, {
          owner: true,
          status: 'deleting',
          updatedAt: '2026-08-08T12:03:00.000Z',
        })
      );

      const ownerThread = doc(owner, 'prototypes', 'p', 'threads', 'owner-created');
      await assertSucceeds(setDoc(ownerThread, threadData('owner@example.test', 'owner-uid')));
      await assertSucceeds(updateDoc(ownerThread, { status: 'deleting', updatedAt: serverTimestamp() }));
      await assertSucceeds(deleteDoc(ownerThread));
    } finally {
      await environment.cleanup();
    }
  }
);
