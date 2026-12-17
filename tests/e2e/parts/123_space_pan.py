"""Space + drag moves the view (spacepan.js), in the classic and in the new panel („✨ Neu“, ?ui=2).

In the 2D plan over a device, over a wall and with the wall tool: the plan moves, nothing is dragged, drawn or selected; without Space the
same drag moves the device as before. In 3D the camera moves along without turning, in edit mode and in the live view, where no card opens.
The hand as the cursor; a tool button clicked before is not pressed again; text fields, focused buttons and a lost keyup stay right.
"""
set0_sp = api_admin("api/settings")
set_setting("language", "de"); set_setting("units", "metric")

for ui2 in (False, True):
    panel = "✨ Neu" if ui2 else "Klassisch"
    pgP = b.new_page(viewport={"width": 1500, "height": 850}, extra_http_headers={"X-Remote-User-Name": "admin"})
    own_sp = []
    pgP.on("console", lambda m: own_sp.append(m.text) if m.type == "error" else None)
    pgP.on("pageerror", lambda e: own_sp.append("PAGEERROR " + str(e)))
    ev = pgP.evaluate

    def load_sp(mode):
        pgP.goto(BASE + f"?debug=1&mode={mode}" + ("&ui=2" if ui2 else "")); pgP.wait_for_function("window.__fp && window.__fp.ready()", timeout=60000)
        pgP.wait_for_timeout(800)
        # the camera of the 3D view, seen when it draws
        ev("""() => { const r = window.__fp.renderer, o = r.render.bind(r); r.render = (s, c) => { if (s === window.__fp.scene) window.__cam = c; return o(s, c); }; }""")
        # a floor of its own (never saved): one room with one device in its middle
        ev("""() => { const fp = window.__fp, w = (id, a, b) => ({ id, a, b, thickness: 0.2, height: 2.6, openings: [] });
          fp.layout.floors.push({ id: 'spF', name: 'Leertaste', kind: 'floor', stairs: [], blocks: [], holes: [],
            devices: [{ id: 'spD', type: 'light', name: 'Testlicht', x: 43, z: 42, rot: 0 }],
            walls: [w('spT', [40, 40], [46, 40]), w('spR', [46, 40], [46, 44]), w('spB', [46, 44], [40, 44]), w('spL', [40, 44], [40, 40])],
            rooms: [{ id: 'spRoom', name: 'Raum', color: '#8a7f70', points: [[40, 40], [46, 40], [46, 44], [40, 44]] }] });
          fp.switchFloor(fp.layout.floors.length - 1); fp.rebuild(); }""")
        pgP.wait_for_timeout(400)
    at = lambda x, z: ev(f"window.__fp.plan().toClient({x}, {z})")
    flr = lambda: ev("JSON.stringify((({ walls, devices, rooms }) => ({ walls, devices, rooms }))(window.__fp.layout.floors[window.__fp.floorIdx()]))")
    sel = lambda: ev("JSON.stringify(window.__fp.selection())")
    cls = lambda c: ev(f"document.body.classList.contains('{c}')")
    cur = lambda s: ev(f"getComputedStyle(document.querySelector('{s}')).cursor")
    cam = lambda: ev("""() => { window.__fp.frame(); const c = window.__cam, e = c.matrixWorld.elements; return [c.position.x, c.position.y, c.position.z, e[8], e[9], e[10]]; }""")

    def drag(x, y, dx, dy, space=True):
        """a left drag from a point on the screen; returns the cursor classes seen on the way (hand open, hand closed)"""
        pgP.mouse.move(x, y); pgP.wait_for_timeout(60)
        if space: pgP.keyboard.down(" ")
        seen = [cls("spacePan")]
        pgP.mouse.down(); pgP.mouse.move(x + dx / 2, y + dy / 2, steps=4); pgP.mouse.move(x + dx, y + dy, steps=4)
        seen.append(cls("spaceDrag"))
        pgP.mouse.up()
        if space: pgP.keyboard.up(" ")
        pgP.wait_for_timeout(500)
        return seen
    moved2d = lambda p0, p1, dx, dy: abs(p1[0] - p0[0] - dx) < 2 and abs(p1[1] - p0[1] - dy) < 2

    # --- the 2D plan, edit mode
    load_sp("edit")
    pgP.click("#view2d"); pgP.wait_for_timeout(400); pgP.click("#fitBtn"); pgP.wait_for_timeout(400)
    for what, spot in (("a device", (43, 42)), ("a wall", (41.5, 40)), ("a room", (41, 43))):
        f0, s0, p0 = flr(), sel(), at(*spot)
        seen = drag(*p0, 90, 60)
        p1 = at(*spot)
        check(f"{panel}: 2D, Space + drag on {what} moves the plan; nothing is dragged or selected, the cursor is a hand",
              moved2d(p0, p1, 90, 60) and flr() == f0 and sel() == s0 and seen == [True, True] and not cls("spacePan") and not cls("spaceDrag"), [p0, p1, sel(), seen])
        drag(*p1, -90, -60)
    pgP.mouse.move(*at(43, 42)); pgP.keyboard.down(" ")
    check(f"{panel}: 2D, the cursor is the open hand while Space is held", cur("#plan2d") == "grab", cur("#plan2d"))
    s0 = sel(); pgP.mouse.down(); pgP.mouse.up(); pgP.mouse.dblclick(*at(43, 42)); pgP.keyboard.up(" "); pgP.wait_for_timeout(200)
    check(f"{panel}: 2D, a click or double click with Space held does nothing", sel() == s0, sel())
    pgP.click("button[data-tool=wall]"); pgP.wait_for_timeout(200)
    f0, p0 = flr(), at(42, 41)
    pgP.mouse.click(*p0); pgP.wait_for_timeout(150)                       # the first corner of a wall
    drag(*at(43, 43), 80, -40)
    check(f"{panel}: 2D, with the wall tool Space + drag moves the plan, the tool stays and no wall is drawn",
          moved2d(p0, at(42, 41), 80, -40) and flr() == f0 and ev("document.body.dataset.tool") == "wall", [p0, at(42, 41), ev("document.body.dataset.tool")])
    pgP.mouse.click(*at(44, 41)); pgP.wait_for_timeout(200)
    n = ev("window.__fp.layout.floors[window.__fp.floorIdx()].walls.length")
    check(f"{panel}: 2D, the wall begun before goes on after it", n == 5, n)
    pgP.keyboard.press("Escape"); pgP.keyboard.press("Control+z"); pgP.wait_for_timeout(300)
    # a tool button keeps the focus after a click: Space over the plan must not press it again, beside the plan it still does
    ev("() => { window.__n = 0; document.querySelector('button[data-tool=room]').addEventListener('click', () => { window.__n += 1; }); }")
    pgP.click("button[data-tool=room]"); pgP.mouse.move(*at(43, 43)); pgP.wait_for_timeout(60); pgP.keyboard.press(" ")
    n1 = ev("window.__n"); pgP.hover("button[data-tool=room]"); pgP.keyboard.press(" "); n2 = ev("window.__n")
    check(f"{panel}: Space over the plan does not press the tool button clicked last, beside the plan it does", [n1, n2] == [1, 2], [n1, n2])
    pgP.mouse.move(*at(43, 43)); pgP.wait_for_timeout(60); pgP.keyboard.press("Tab"); pgP.keyboard.down(" "); on = cls("spacePan"); pgP.keyboard.up(" ")
    check(f"{panel}: after Tab, Space belongs to the focused button even with the pointer over the plan", not on)
    pgP.keyboard.press("Escape"); pgP.click("button[data-tool=select]"); pgP.wait_for_timeout(200)
    pgP.mouse.move(*at(43, 43)); pgP.wait_for_timeout(60)
    ev("() => { const i = Object.assign(document.createElement('input'), { id: 'spIn' }); document.body.append(i); i.focus(); }")
    pgP.keyboard.type("a b"); typed = ev("document.querySelector('#spIn').value"); ev("document.querySelector('#spIn').remove()")
    check(f"{panel}: a text field keeps its spaces", typed == "a b", typed)
    pgP.keyboard.down(" "); on = cls("spacePan"); ev("dispatchEvent(new Event('blur'))"); off = cls("spacePan"); pgP.keyboard.up(" ")
    check(f"{panel}: the window losing the keyboard lets go of the view", on and not off, [on, off])
    f0, p0 = flr(), at(43, 42)
    drag(*p0, 70, 50, space=False)
    check(f"{panel}: 2D, without Space the same drag moves the device as before, the plan stays", flr() != f0 and moved2d(p0, at(43, 42), 0, 0), [p0, at(43, 42)])
    pgP.keyboard.press("Control+z"); pgP.wait_for_timeout(300)

    # --- 3D: edit mode, then the live view
    for mode in ("edit", "live"):
        load_sp(mode)
        pgP.click("#view3d"); pgP.wait_for_timeout(800)
        ev("window.__fp.camAt(43, 9, 50, 43, 42)"); pgP.wait_for_timeout(600)
        d = ev("window.__fp.screenOf('spD')"); f0, s0, c0 = flr(), sel(), cam()
        seen = drag(d["x"], d["y"], 120, 40)
        pgP.wait_for_timeout(900); c1 = cam()
        check(f"{panel}: 3D ({mode}), Space + drag on a device moves the camera along without turning it; nothing is dragged, selected or opened",
              abs(c1[0] - c0[0]) > 0.3 and all(abs(p - q) < 0.002 for p, q in zip(c0[3:], c1[3:])) and flr() == f0 and sel() == s0 and seen == [True, True], [c0, c1, sel(), seen])
        if mode == "live":                                                # the camera has moved: where the device is now
            d1 = ev("window.__fp.screenOf('spD')"); shown = lambda: pgP.is_visible("#livePopup") or pgP.is_visible("#roomPanel")
            pgP.mouse.move(d1["x"], d1["y"]); pgP.wait_for_timeout(60); pgP.keyboard.down(" "); pgP.mouse.down(); pgP.mouse.up(); pgP.keyboard.up(" "); pgP.wait_for_timeout(500)
            with_space = shown(); pgP.mouse.click(d1["x"], d1["y"]); pgP.wait_for_timeout(700)
            check(f"{panel}: 3D (live), a click with Space held opens no card, the same click without it does", not with_space and shown(), [with_space, shown()])
            load_sp(mode); pgP.click("#view3d") if pgP.is_visible("#view3d") else None; ev("window.__fp.camAt(43, 9, 50, 43, 42)"); pgP.wait_for_timeout(800)
        pgP.mouse.move(d["x"] + 200, d["y"] + 60); pgP.wait_for_timeout(60); pgP.keyboard.down(" "); hand = cur("#view"); pgP.keyboard.up(" ")
        check(f"{panel}: 3D ({mode}), the cursor is the open hand while Space is held", hand == "grab" and cur("#view") != "grab", [hand, cur("#view")])
        c0 = cam(); drag(d["x"] + 250, d["y"] + 120, 120, 0, space=False); pgP.wait_for_timeout(900); c1 = cam()
        check(f"{panel}: 3D ({mode}), without Space the same drag turns the view as before", abs(c1[3] - c0[3]) > 0.05, [c0, c1])
    pgP.click("#view2d"); pgP.wait_for_timeout(500)
    p0 = at(43, 42); drag(*p0, 90, 60)
    check(f"{panel}: 2D in the live view, Space + drag moves the plan", moved2d(p0, at(43, 42), 90, 60), [p0, at(43, 42)])

    check(f"{panel}: Space + drag: no errors on the page", not own_sp, own_sp[:5])
    ev("() => { localStorage.removeItem('fp.ui'); localStorage.removeItem('fp.ui.open'); }")   # the next parts get the classic panel
    pgP.close()
for k in ("language", "units"):
    set_setting(k, set0_sp.get(k, ""))
