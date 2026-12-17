/* Space held down + left mouse drag moves the view, in the 2D plan and in 3D, in edit mode and in the live view, also while a tool is
 * active or the pointer is on a wall or a device (nothing is selected, dragged or drawn then). As in drawing programs: handy on a
 * trackpad, where the right or the middle button is hard to drag.
 * Space keeps its meaning everywhere else: it only moves the view while the pointer is over one, not in a text field, a dialog or the
 * time travel (there it plays and pauses), and after Tab it belongs to the focused button again (unit test: tests/spacepan.test.mjs). */

const TYPING = 'input:not([type=range]):not([type=checkbox]), select, textarea, [contenteditable=true], dialog';

/** does this key press take hold of the view? at: { over (the pointer is over a view), busy (something else uses Space) } */
export function takesSpace(e, { over, busy }) {
  return e.key === ' ' && !e.ctrlKey && !e.metaKey && !e.altKey && over && !busy && !e.target?.closest?.(TYPING);
}

/** ctx: views (the 2D plan and the 3D canvas), controls (OrbitControls), MOUSE (of three.js), busy() */
export function initSpacePan(ctx) {
  const { views, controls, MOUSE } = ctx, cls = document.body.classList;
  let over = false, held = false;
  function hold(on) {
    held = on;
    cls.toggle('spacePan', on);
    controls.mouseButtons.LEFT = on ? MOUSE.PAN : MOUSE.ROTATE;        // read when a drag starts: a drag under way goes on as it began
  }
  addEventListener('pointermove', (e) => { over = views.some((v) => v.contains(e.target)); }, { passive: true, capture: true });
  addEventListener('keydown', (e) => {
    if (e.key === 'Tab') over = false;                                // on the way to a button with the keyboard
    if (e.key !== ' ' || (!held && !takesSpace(e, { over, busy: ctx.busy() }))) return;
    e.preventDefault();                                               // no scrolling, no second click on the tool button used last
    if (!held) hold(true);
  });
  addEventListener('keyup', (e) => { if (held && e.key === ' ') { e.preventDefault(); hold(false); } });
  addEventListener('blur', () => { if (held) hold(false); });         // the window lost the keyboard: the keyup never comes
  views.forEach((v) => v.addEventListener('pointerdown', (e) => { if (held && e.button === 0) cls.add('spaceDrag'); }));
  ['pointerup', 'pointercancel'].forEach((ev) => addEventListener(ev, () => cls.remove('spaceDrag')));
  return { held: () => held };
}
