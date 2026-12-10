# Code volume

Written by `python -m scripts.volume --write docs/volume.md` on every commit (`.githooks/pre-commit`);
CI fails when it is stale. Nodes are syntax nodes (layout, comments and docstrings don't count);
lines are code lines. Product code averages 4.2 nodes a line.

| | nodes | lines |
|---|---:|---:|
| **product** | 103,608 | 24,662 |
| **support** | 65,906 | 14,408 |

| area | nodes | lines |
|---|---:|---:|
| desktop_ui | 58,572 | 13,245 |
| tests | 48,961 | 10,321 |
| winapi | 21,923 | 5,688 |
| scripts | 12,816 | 2,986 |
| keyboard | 8,759 | 1,888 |
| assistant | 6,743 | 1,611 |
| typings | 4,129 | 1,101 |
| desktop | 2,556 | 1,122 |
| (top level) | 1,525 | 331 |
| contracts | 1,521 | 363 |
| settings | 1,032 | 172 |
| gateway | 977 | 242 |

The 25 largest files:

| file | nodes | lines |
|---|---:|---:|
| `desktop_ui/island_surface.py` | 8,711 | 1,811 |
| `tests/test_keyboard_hook.py` | 4,006 | 736 |
| `keyboard/win.py` | 3,764 | 854 |
| `tests/test_engine.py` | 3,464 | 641 |
| `desktop_ui/island_menu.py` | 3,265 | 740 |
| `tests/test_meetings.py` | 3,106 | 680 |
| `desktop_ui/island_layout.py` | 2,852 | 639 |
| `desktop_ui/bar_events.py` | 2,759 | 669 |
| `desktop_ui/keymap_views.py` | 2,748 | 585 |
| `desktop_ui/desktop_bar.py` | 2,740 | 693 |
| `assistant/meetings.py` | 2,717 | 658 |
| `desktop_ui/desktop_app.py` | 2,656 | 634 |
| `desktop_ui/application_observer.py` | 2,613 | 622 |
| `desktop_ui/desktop_control.py` | 2,384 | 612 |
| `desktop_ui/marker_window.py` | 2,248 | 456 |
| `keyboard/engine.py` | 2,224 | 472 |
| `tests/test_island_menu.py` | 2,187 | 560 |
| `desktop_ui/shell_surface.py` | 2,108 | 423 |
| `desktop_ui/island_model.py` | 2,001 | 473 |
| `winapi/composition.py` | 1,860 | 441 |
| `winapi/audio.py` | 1,805 | 443 |
| `tests/test_meeting_audio.py` | 1,795 | 304 |
| `tests/test_features.py` | 1,781 | 349 |
| `tests/test_island_layout.py` | 1,755 | 323 |
| `winapi/recording.py` | 1,696 | 430 |
