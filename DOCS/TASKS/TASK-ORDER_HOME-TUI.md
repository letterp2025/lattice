# Center the interactive screens throughout Lattice

**Implemented.** The original Home layout now applies across the interactive app. Native Windows Terminal interaction review remains open.

## Original Home screen

The supplied Windows Terminal screenshot shows the entire menu in the upper left. The prompt asks what to learn, then lists English, History, Profile and Exit as peers. History opens saved sessions and reads like another school subject. The long controls line extends well past the menu.

## Home layout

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
- [x] English opens its modules. Session history opens saved runs. Profile and Exit remain accessible.
- [ ] Clicks, number keys and arrows with Enter activate the same visible rows after centering and resizing. Back returns from submenus.
- [x] Preview captures show the full viewport. Record sizes, visual issues found, corrections and outstanding limitations before closing this task.

## Implementation and preview review

Home layout implemented. Run `.venv\Scripts\python.exe preview_home.py "$env:TEMP\lattice-home-after"` from the repository root in PowerShell. Open the HTML files for color or the text grids for cell positions. The preview uses an isolated terminal and exits before accessing a profile.

Reviewed before and after grids at 160×44, 80×24 and 60×16. The original menu began at the top left. The new 36-column block starts after 62, 22 and 12 blank columns respectively. Down-arrow input highlighted Session history. Resizing the extended catalog preserved focus. Corrected an extra reserved row that removed the gap before Exit at 60×16. Native Windows Terminal mouse interaction and navigation into saved sessions remain unverified.

## Shared layout and preview tour

The English menu exposed a gap in the first implementation. Only Home used the centered layout. All interactive menus, forms, answer screens and the scrolling results viewer now use the same panel in `vocabulary_machine/terminal.py`. The title sits opposite LATTICE. Each panel sizes to the content, with a maximum width of 96 cells for menus and 76 for results. Collapsible gaps give space back to content on smaller screens. Plain prompts remain available when a screen cannot fit.

Run the preview from the repository root in PowerShell.

```powershell
.\.venv\Scripts\python.exe preview_home.py "$env:TEMP\lattice-home-tour" --tour
```

Inspect the HTML previews for color and text grids for alignment. The tour uses a temporary profile and registry. It captures Home, English and Vocabulary at 60 by 16, 80 by 24 and 160 by 44. The larger two sizes also cover settings, method selection, both answer formats, self-rating, results, review, session history and profile navigation.

Reviewed the rendered grids. English now occupies a centered 36-column panel. The compact Vocabulary plan fits all seven actions at 60 by 16. Long history labels originally wrapped to the left edge. Continuation lines now align with the label. A simulated mouse click opened Vocabulary from English and keyboard input completed both sample sessions. Native terminal clicks and arbitrary window sizes remain unverified.

## Current word focus

**Implemented and previewed.** On active vocabulary questions, the target word in the heading and exact occurrences in its example sentence use a warm amber highlight. Other prompt text keeps the existing teal. The same highlight remains on the word and example during self-rating. Plain text prompts keep their existing format.

Capture the real multiple-choice screen without submitting an answer:

```powershell
.\.venv\Scripts\python.exe preview_home.py "$env:TEMP\lattice-word-focus-preview" --question-preview
```

Open `160x44-multiple-choice.html` in the output folder to inspect color and `160x44-multiple-choice.txt` to inspect spacing. The preview drives the real Vocabulary flow with temporary profile data and stops on the question screen.
