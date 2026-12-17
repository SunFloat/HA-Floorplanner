// Unit tests for spacepan.js (Space + drag moves the view; run like offline.test.mjs, see there)
import test from 'node:test';
import assert from 'node:assert/strict';

const dir = process.env.STATIC_DIR || '/tmp/static';
const { takesSpace } = await import(`${dir}/spacepan.js`);

/** a key press on an element; inField: it is (in) a text field, a list or a dialog */
const press = (key, { inField = false, ...mods } = {}) => ({ key, ...mods, target: { closest: () => (inField ? {} : null) } });
const OVER = { over: true, busy: false };

test('Space takes hold of the view while the pointer is over it', () => {
  assert.equal(takesSpace(press(' '), OVER), true);
  assert.equal(takesSpace(press(' ', { shiftKey: true }), OVER), true);               // Shift is held for 45° while drawing
  assert.equal(takesSpace(press('a'), OVER), false);
});

test('anywhere else Space keeps its meaning: beside the view, in a field or a dialog, in the time travel', () => {
  assert.equal(takesSpace(press(' '), { over: false, busy: false }), false);
  assert.equal(takesSpace(press(' ', { inField: true }), OVER), false);
  assert.equal(takesSpace(press(' '), { over: true, busy: true }), false);
});

test('with Ctrl, Cmd or Alt it belongs to the system', () => {
  ['ctrlKey', 'metaKey', 'altKey'].forEach((m) => assert.equal(takesSpace(press(' ', { [m]: true }), OVER), false, m));
});
