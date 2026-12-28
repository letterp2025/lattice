# Center Home and separate subjects from personal activity

**Priority 1 · Planned** · Start here before vocabulary exploration. Scope is the interactive Home screen and a reusable terminal preview.

## Current screen

The supplied Windows Terminal screenshot shows the entire menu in the upper left. The prompt asks what to learn, then lists English, History, Profile and Exit as peers. History opens saved sessions and reads like another school subject. The long controls line extends well past the menu.

## Proposed layout

Center the whole block horizontally and vertically in the available terminal cells. Keep labels left aligned within it. Use a gap and distinct headings to separate the dynamic subject list from personal actions. Keep English one click away. Use **Session history** for saved learning sessions, leaving **History** available as a future subject.

```text
LATTICE                            Home

What would you like to learn?
 > 1. English

Your activity
   2. Session history
   3. Profile

   4. Exit

Click or use ↑ ↓ and Enter · 1–4 select
Ctrl+C quits
```

Keep the selected row visible and distinguishable without color. Headings and gaps take no focus. Adapt numbering and shortcuts to the actual catalog. Recenter after resize. Wrap controls and reduce spacing on small screens before using the existing plain fallback.

## Execution and visual review

1. Capture the current screen before editing. Use the real Home menu in `vocabulary_machine/app.py` and the prompt_toolkit application in `vocabulary_machine/terminal.py`. Use a temporary profile and sample session.
2. Proposed terminal equivalent to Playwright — feed keys with prompt_toolkit pipe input, supply a configurable terminal size and capture the renderer’s screen cells and styles after each render. Save local text grids and color HTML previews, preserving blank margins. Document one repeatable preview command. Keep captures outside Git.
3. Inspect the baseline against the screenshot. Implement grouping in Home and opt into centering in the shared renderer. Keep other menus and the plain CLI usable.
4. Capture and visually inspect before and after at 160×44, 80×24 and 60×16, including resize, a longer subject list and focus on Session history. Record findings and any fixes here. Check actual mouse clicks in Windows Terminal since a simulated grid cannot establish host behavior.

## Acceptance

- [ ] Where space permits, opposite outer margins differ by at most one cell on each axis. No clipped labels, controls or selection.
- [ ] English opens its modules. Session history opens saved runs. Profile and Exit remain accessible.
- [ ] Clicks, number keys and arrows with Enter activate the same visible rows after centering and resizing. Back returns from submenus.
- [ ] Preview captures show the full viewport. Record sizes, visual issues found, corrections and outstanding limitations before closing this task.

## Implementation and preview review

Home layout implemented. Run `.venv\Scripts\python.exe preview_home.py "$env:TEMP\lattice-home-after"` from the repository root in PowerShell. Open the HTML files for color or the text grids for cell positions. The preview uses an isolated terminal and exits before accessing a profile.

Reviewed before and after grids at 160×44, 80×24 and 60×16. The original menu began at the top left. The new 36-column block starts after 62, 22 and 12 blank columns respectively. Down-arrow input highlighted Session history. Resizing the extended catalog preserved focus. Corrected an extra reserved row that removed the gap before Exit at 60×16. Native Windows Terminal mouse interaction and navigation into saved sessions remain unverified.
