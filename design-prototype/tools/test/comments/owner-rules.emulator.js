'use strict';

const test = require('node:test');
const { assertFails, assertSucceeds, initializeTestEnvironment } = require('@firebase/rules-unit-testing');
const {
  collection,
  deleteDoc,
  doc,
  getDoc,
  getDocs,
  limit,
  onSnapshot,
  orderBy,
  query,
  serverTimestamp,
  setDoc,
  startAfter,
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

function messageData(email, uid, overrides = {}) {
  return {
    agent: false,
    author: { email, name: email, uid },
    body: 'Message',
    createdAt: serverTimestamp(),
    ...overrides,
  };
}

function writeMessage(db, threadId, messageId, data) {
  const batch = writeBatch(db);
  batch.update(doc(db, 'prototypes', 'p', 'threads', threadId), { updatedAt: serverTimestamp() });
  batch.set(doc(db, 'prototypes', 'p', 'threads', threadId, 'messages', messageId), data);
  return batch.commit();
}

function auth(environment, uid, email, verified = true) {
  return environment.authenticatedContext(uid, { email, email_verified: verified }).firestore();
}

test('owner authorization and deletion matrix is enforced server-side', { skip: !EMULATOR }, async () => {
  const [host, rawPort] = EMULATOR.split(':');
  const environment = await initializeTestEnvironment({
    projectId: process.env.COMMENT_EMULATOR_PROJECT,
    firestore: { host, port: Number(rawPort) },
  });
  const ownerEmail = 'owner@example.test';
  const ownerDb = auth(environment, 'owner-uid', ownerEmail);
  const ordinaryDb = auth(environment, 'ordinary-uid', 'ordinary@example.test');
  const malformedDb = auth(environment, 'malformed-uid', 'malformed@example.test');
  const domainDb = auth(environment, 'domain-uid', 'person@acme.example');
  const authorDb = auth(environment, 'author-uid', 'author@example.test');
  const unverifiedDb = auth(environment, 'owner-uid', ownerEmail, false);
  const wrongCaseDb = auth(environment, 'case-uid', 'Owner@example.test');
  const anonymousDb = environment.unauthenticatedContext().firestore();

  try {
    await environment.withSecurityRulesDisabled(async context => {
      const db = context.firestore();
      await Promise.all([
        setDoc(doc(db, 'allowed', ownerEmail), { user: 'owner' }),
        setDoc(doc(db, 'allowed', 'ordinary@example.test'), { user: 'reviewer' }),
        setDoc(doc(db, 'allowed', 'malformed@example.test'), { user: 'Owner' }),
        setDoc(doc(db, 'allowed', 'author@example.test'), { user: 'reviewer' }),
      ]);
    });

    await assertSucceeds(getDoc(doc(ownerDb, 'allowed', ownerEmail)));
    await assertFails(getDoc(doc(ownerDb, 'allowed', 'ordinary@example.test')));
    await assertFails(getDocs(collection(ownerDb, 'allowed')));
    await assertFails(setDoc(doc(ownerDb, 'allowed', 'new@example.test'), { user: 'owner' }));
    await assertFails(updateDoc(doc(ownerDb, 'allowed', ownerEmail), { user: 'reviewer' }));
    await assertFails(deleteDoc(doc(ownerDb, 'allowed', ownerEmail)));

    const thread = doc(ownerDb, 'prototypes', 'p', 'threads', 'delete-me');
    const ownerMessage = doc(ownerDb, 'prototypes', 'p', 'threads', 'delete-me', 'messages', 'm1');
    await assertSucceeds(setDoc(thread, threadData(ownerEmail, 'owner-uid')));
    await assertSucceeds(writeMessage(ownerDb, 'delete-me', 'm1', messageData(ownerEmail, 'owner-uid')));

    const alternatives = [anonymousDb, unverifiedDb, domainDb, ordinaryDb, malformedDb, authorDb, wrongCaseDb];
    for (const db of alternatives) {
      const ref = doc(db, 'prototypes', 'p', 'threads', 'delete-me');
      await assertFails(updateDoc(ref, { status: 'deleting', updatedAt: '2026-08-07T12:01:00.000Z' }));
      await assertFails(deleteDoc(ref));
    }
    await assertFails(
      updateDoc(doc(ordinaryDb, 'prototypes', 'p', 'threads', 'delete-me'), {
        owner: true,
        status: 'deleting',
        updatedAt: '2026-08-07T12:01:00.000Z',
      }),
      'a forged payload is not authority'
    );

    await assertSucceeds(updateDoc(thread, { status: 'deleting', updatedAt: serverTimestamp() }));
    await assertFails(updateDoc(thread, { status: 'open', updatedAt: '2026-08-07T12:02:00.000Z' }));
    await assertFails(
      setDoc(
        doc(ordinaryDb, 'prototypes', 'p', 'threads', 'delete-me', 'messages', 'late'),
        messageData('ordinary@example.test', 'ordinary-uid')
      )
    );
    await assertFails(
      updateDoc(doc(ordinaryDb, 'prototypes', 'p', 'threads', 'delete-me'), {
        status: 'resolved',
        resolvedAt: '2026-08-07T12:02:00.000Z',
        resolvedBy: {},
        updatedAt: '2026-08-07T12:02:00.000Z',
      })
    );
    await assertFails(deleteDoc(doc(ordinaryDb, 'prototypes', 'p', 'threads', 'delete-me', 'messages', 'm1')));
    await assertSucceeds(deleteDoc(ownerMessage));
    await assertSucceeds(deleteDoc(thread));
  } finally {
    await environment.cleanup();
  }
});

test(
  'a second authenticated client drops a beyond-page-one thread only on document nonexistence',
  {
    skip: !EMULATOR,
  },
  async () => {
    const [host, rawPort] = EMULATOR.split(':');
    const environment = await initializeTestEnvironment({
      projectId: process.env.COMMENT_EMULATOR_PROJECT,
      firestore: { host, port: Number(rawPort) },
    });
    const ownerDb = auth(environment, 'owner-uid', 'owner@example.test');
    const reviewerDb = auth(environment, 'reviewer-uid', 'reviewer@example.test');
    try {
      await environment.withSecurityRulesDisabled(async context => {
        const db = context.firestore();
        await setDoc(doc(db, 'allowed', 'owner@example.test'), { user: 'owner' });
        await setDoc(doc(db, 'allowed', 'reviewer@example.test'), { user: 'reviewer' });
        const writes = [];
        for (let index = 0; index < 51; index += 1) {
          const id = `thread-${String(index).padStart(2, '0')}`;
          writes.push(
            setDoc(
              doc(db, 'prototypes', 'p', 'threads', id),
              threadData(
                'owner@example.test',
                'owner-uid',
                'open',
                `2026-08-07T12:00:${String(index).padStart(2, '0')}.000Z`
              )
            )
          );
        }
        await Promise.all(writes);
      });

      const threads = collection(reviewerDb, 'prototypes', 'p', 'threads');
      const first = await getDocs(query(threads, orderBy('createdAt'), orderBy('__name__'), limit(50)));
      const second = await getDocs(
        query(threads, orderBy('createdAt'), orderBy('__name__'), startAfter(first.docs[49]), limit(50))
      );
      const beyond = second.docs[0];
      const nonexistence = new Promise((resolve, reject) => {
        const stop = onSnapshot(
          doc(reviewerDb, beyond.ref.path),
          snapshot => {
            if (!snapshot.exists()) {
              stop();
              resolve();
            }
          },
          reject
        );
      });
      const ownerRef = doc(ownerDb, beyond.ref.path);
      await assertSucceeds(updateDoc(ownerRef, { status: 'deleting', updatedAt: serverTimestamp() }));
      await assertSucceeds(deleteDoc(ownerRef));
      await nonexistence;
    } finally {
      await environment.cleanup();
    }
  }
);

test('message schema, body, and chronological boundaries are enforced server-side', { skip: !EMULATOR }, async () => {
  const [host, rawPort] = EMULATOR.split(':');
  const environment = await initializeTestEnvironment({
    projectId: process.env.COMMENT_EMULATOR_PROJECT,
    firestore: { host, port: Number(rawPort) },
  });
  const reviewerEmail = 'reviewer@example.test';
  const reviewerUid = 'reviewer-uid';
  const reviewerDb = auth(environment, reviewerUid, reviewerEmail);

  async function createThread(threadId) {
    await assertSucceeds(
      setDoc(doc(reviewerDb, 'prototypes', 'p', 'threads', threadId), threadData(reviewerEmail, reviewerUid, 'open'))
    );
  }

  try {
    await environment.withSecurityRulesDisabled(async context => {
      await setDoc(doc(context.firestore(), 'allowed', reviewerEmail), { user: 'reviewer' });
    });

    const flowThread = doc(reviewerDb, 'prototypes', 'p', 'threads', 'full-flow');
    const create = writeBatch(reviewerDb);
    create.set(flowThread, threadData(reviewerEmail, reviewerUid));
    create.set(
      doc(reviewerDb, 'prototypes', 'p', 'threads', 'full-flow', 'messages', 'initial'),
      messageData(reviewerEmail, reviewerUid, { body: 'Initial' })
    );
    await assertSucceeds(create.commit());
    await assertSucceeds(
      writeMessage(reviewerDb, 'full-flow', 'reply', messageData(reviewerEmail, reviewerUid, { body: 'Reply' }))
    );
    await assertSucceeds(
      updateDoc(flowThread, {
        resolvedAt: serverTimestamp(),
        resolvedBy: { email: reviewerEmail, uid: reviewerUid },
        status: 'resolved',
        updatedAt: serverTimestamp(),
      })
    );

    await createThread('schema');
    const schemaPayload = messageData(reviewerEmail, reviewerUid);
    await assertFails(writeMessage(reviewerDb, 'schema', 'extra', { ...schemaPayload, extra: 1 }));
    await assertSucceeds(writeMessage(reviewerDb, 'schema', 'exact', schemaPayload));
    await assertFails(
      updateDoc(doc(reviewerDb, 'prototypes', 'p', 'threads', 'schema', 'messages', 'exact'), { extra: 1 })
    );

    await createThread('body-bound');
    await assertSucceeds(
      writeMessage(
        reviewerDb,
        'body-bound',
        'exact-bound',
        messageData(reviewerEmail, reviewerUid, {
          body: 'x'.repeat(4000),
        })
      )
    );
    await assertFails(
      writeMessage(
        reviewerDb,
        'body-bound',
        'over-bound',
        messageData(reviewerEmail, reviewerUid, {
          body: 'x'.repeat(4001),
        })
      )
    );

    await createThread('short-body');
    await assertSucceeds(
      writeMessage(reviewerDb, 'short-body', 'one-character', messageData(reviewerEmail, reviewerUid, { body: 'x' }))
    );
    await createThread('empty-body');
    await assertFails(
      writeMessage(reviewerDb, 'empty-body', 'empty', messageData(reviewerEmail, reviewerUid, { body: '' }))
    );
    await assertFails(
      writeMessage(reviewerDb, 'empty-body', 'whitespace', messageData(reviewerEmail, reviewerUid, { body: '   ' }))
    );

    await environment.withSecurityRulesDisabled(async context => {
      await setDoc(
        doc(context.firestore(), 'prototypes', 'p', 'threads', 'deleting'),
        threadData(reviewerEmail, reviewerUid, 'deleting')
      );
    });
    await assertFails(writeMessage(reviewerDb, 'deleting', 'refused', messageData(reviewerEmail, reviewerUid)));

    await createThread('chronology');
    await assertFails(
      writeMessage(
        reviewerDb,
        'chronology',
        'forged-earlier',
        messageData(reviewerEmail, reviewerUid, { createdAt: '2026-08-07T12:59:59.999Z' })
      )
    );
    await assertFails(
      writeMessage(
        reviewerDb,
        'chronology',
        'malformed-time',
        messageData(reviewerEmail, reviewerUid, { createdAt: '2026-08-07 13:00:01Z' })
      )
    );

    await environment.withSecurityRulesDisabled(async context => {
      const db = context.firestore();
      await setDoc(
        doc(db, 'prototypes', 'p', 'threads', 'chronology', 'messages', 'agent'),
        messageData('agent@prototype.local', 'design-prototype-agent', {
          agent: true,
          body: 'Trusted agent reply',
          createdAt: '2026-08-07T13:00:01.000Z',
        })
      );
    });
    await assertSucceeds(getDoc(doc(reviewerDb, 'prototypes', 'p', 'threads', 'chronology', 'messages', 'agent')));
  } finally {
    await environment.cleanup();
  }
});
