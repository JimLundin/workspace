# Window placement

Workspace gives every managed window a declared place for the connected
monitors. Windows never overlap, except in [layers](#layers). Each setup uses exactly the Windows virtual
desktops its layout names: Workspace creates any that are missing and removes
any after them, whose leftover windows fall back to the last one kept.

## Setups and layouts

`desktop_ui/window_layout.py` matches the monitors to a setup. The laptop panel
is the monitor with a built-in output technology. External screens are matched
by physical size. Any other set of monitors counts as the laptop alone.

Desktops count from the first in Task View. An app can have several places;
its windows fill them in order and any beyond the last share that place.

| Setup | Screens besides the laptop | Desktop 1 | Desktop 2 | Desktop 3 | Desktop 4 | Desktop 5 | Desktop 6 | Desktop 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Laptop only (two side by side, then layers) | None | Claude | T3 Code | Terminal | Edge | Teams | Outlook | Others |
| Home | 3840×2160 (MAIN) | Laptop: Claude. MAIN: Edge | MAIN: T3 Code. Laptop: Teams | MAIN: Terminal and others. Laptop: Outlook | | | | |
| Work | 2560×1440 (ABOVE), 1440×2560 (SIDE) | ABOVE: Edge. Laptop: Claude. SIDE: T3 Code | ABOVE: Outlook. Laptop: Teams. SIDE: Terminal and others | | | | | |

`desktop/placement.py` declares these places. Every app a layout doesn't name
goes to its place for others, where the windows of all such apps share the
region in their stable order, so an undeclared app never adds a desktop.

The installed T3 Code PWA has its own Windows app ID. Workspace uses it to
identify the window and to launch the app from Windows AppsFolder. A regular
Edge tab showing T3 Code stays with Edge. Use **Apps T** on the Charybdis or
**V + R** on the laptop to reach the PWA in any setup.

Work's two desktop shortcuts sit under the index and middle fingers:
**Apps L/U** on the Charybdis, **9/0** on the laptop's Apps layer. Home and
laptop-only retain their original desktop keys. The setup's `desktop_keys`
chooses which keyboard requests reach its desktops, and the key map and pager
hints follow that same choice when monitors change.

## Layers

A setup's layout can cap how many windows a place shows side by side
(`side_by_side` in `desktop/placement.py`): two on the laptop alone, no cap at
home or work. A place holding more windows stacks them in layers on the same
desktop, each layer sharing the whole place again: with four terminals on the
laptop, terminals 1 and 2 split the screen, and 3 and 4 lie on top of them at
the same halves. A last layer with a single window fills the place.

A layer always comes up whole: whenever Workspace focuses a window, by chord,
pager or desktop switch, or you click or Alt-Tab to one, the other windows of
its layer are raised with it.

- **Apps K** and **Apps ,** bring up the layer below or above the focused
  window's, at the same spot (or the nearest one on a shorter layer), wrapping
  round the stack.
- **Focus ↑** and **Focus ↓** step to the layer above or below where no window
  lies in that direction, without wrapping.
- An app chord cycles the app's windows as before, raising each one's layer.

Focus ←/→ and the key hints see only the layer showing in each place: the
layer of the window last in front there, or the bottom one.

## Rules

- Workspace manages resizable top-level windows of other programs. Dialogs and
  fixed-size windows keep their places.
- Nothing is ever minimized, except a window Windows lost track of (below): every app has a place in every setup, in the
  place for others if need be. A minimized window is restored into its place, on
  whichever desktop it belongs, so a change of monitors sorts every window.
  There is no minimize key.
- Several windows of one app share its region equally. Apps given the same
  region share it the same way, every window an equal part, in the layout's order.
- An app's windows keep their order while they stay open. Windows first seen
  together, as at startup, are ordered by where they sit (desktop, then left,
  then top). So a restart of Workspace, or of a program that restores its
  windows where they were, leaves every window in its place.
- Each poll moves windows that are out of place and leaves the rest alone. When
  the window in front is moved to another desktop (one just opened, such as a
  new Teams window), Workspace switches there with it. A
  dragged window snaps back when the button is released. A maximized or minimized
  window is restored and placed.
- **⌃⌥⇧ J** pauses or resumes placement, and **⌃⌥⇧ D** places every window now.
- Zoom (**⌃⌥⇧ M**) fills the monitor with the focused window until you press it
  again or focus another window.

## Navigation

`desktop_ui/navigation.py` turns each chord, pager click or toolbar click into one
effect that `application_observer.py` carries out. App chords go to the app's
desktop and cycle its windows. Focus chords move to the neighbouring placed
window and cross monitors. Desktop chords go straight to their desktop; nothing cycles desktops.

## Dark when away

`DARK_WHEN_AWAY` names the screens to darken: Home's MAIN, an OLED.
`desktop_ui/away_screens.py` turns them off over DDC/CI (VCP D6) while the
session is locked, and back on at unlock; nothing is polled, so walking away is
covered by Windows locking the session after its own timeout. Toggle it in
Workspace's controls (press its glyph on the bar).

At the same moments the Charybdis's backlight goes off over VIA, and the
laptop's own panel dims to brightness 0 over WMI (`desktop_ui/laptop_panel.py`).
Each puts back the setting the person had. The panel is an LCD, so 0 is its
darkest, not fully off: switching it off would mean turning off every display
through Windows, which on this laptop enters Modern Standby.

## Key hints

While either keyboard holds its Apps key (the Tab thumb: the laptop's V,
or the Charybdis's), Workspace draws the letters on
the desktop itself, so the chords can be learned without the mouse:

- **A keycap badge** sits inside the top-right corner of each placed window on the
  current desktop, on every monitor. It shows the app's chord letter. When an
  app has several windows, the window the next press reaches takes the accent.
- **Focus letters** appear on the windows next to the focused one, with their
  arrow: **← N**, **↓ E**, **↑ I** or **→ O**.
- **The focused window** adds Zoom (**M**) as a quiet letter.

Releasing the Apps key hides everything. Windows on other desktops get no
badge; the pager's names list the apps on other desktops.

`desktop_ui/key_hints.py` decides the hints as a pure function of the
application observer's navigation world and the window in front. Each letter's
target comes from the same navigation decision that carries the chord out, so a
hint can't name a window the chord skips. The bar owns the hints and refreshes the window in
front on each 100 ms tick while the chord is held; `desktop_ui/key_hint_overlay.py`
paints them in the bar's material and shape: 26 px capsules with 20 px keycaps
in Inter 12 medium, glass as the thicker Qt-painted veil, solid, or high
contrast. Every badge is a click-through tool window that never activates.
Badge windows are pooled, and nothing runs while the hints are hidden.

## Virtual desktop adapter

`winapi/virtual_desktops.py` binds the shell's undocumented
`IVirtualDesktopManagerInternal` and `IApplicationViewCollection` with `ctypes`,
using interface IDs for Windows build 26100. On another build it fails to
connect, and placement stops while the bar keeps working. Windows of elevated
programs can't be moved.

Explorer can stop tracking which desktop a window is on, for windows of any
program, new ones included (seen after Explorer had restarted once). Windows
shows such a window on every desktop and it can't be moved to another.
Workspace stands in for the desktop: it sizes the window while you're on its
desktop, minimizes it when you leave (unless it's in front), and an app chord
switches to its desktop first. The tray warns once for each program that has
one. Restarting the program or moving a tab to a new window doesn't help;
restarting Explorer does, since it rebuilds the list of every open window.

Key hint badges sit at each window's placed rectangle; while placement is
paused, or for a zoomed window, that can differ from where the window is.
