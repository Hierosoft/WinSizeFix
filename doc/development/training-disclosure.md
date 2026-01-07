# Training Disclosure for WinSizeFix
This Training Disclosure, which may be more specifically titled above here (and in this document possibly referred to as "this disclosure"), is based on **Training Disclosure version 1.1.4** at https://github.com/Hierosoft/training-disclosure by Jake Gustafson. Jake Gustafson is probably *not* an author of the project unless listed as a project author, nor necessarily the disclosure editor(s) of this copy of the disclosure unless this copy is the original which among other places I, Jake Gustafson, state IANAL. The original disclosure is released under the [CC0](https://creativecommons.org/public-domain/cc0/) license, but regarding any text that differs from the original:

This disclosure also functions as a claim of copyright to the scope described in the paragraph below since potentially in some jurisdictions output not of direct human origin, by certain means of generation at least, may not be copyrightable (again, IANAL):

Various author(s) may make claims of authorship to content in the project not mentioned in this disclosure, which this disclosure by way of omission unless stated elsewhere implies is of direct human origin unless stated elsewhere. Such statements elsewhere are present and complete if applicable to the best of the disclosure editor(s) ability. Additionally, the project author(s) hereby claim copyright and claim direct human origin to any and all content in the subsections of this disclosure itself, where scope is defined to the best of the ability of the disclosure editor(s), including the subsection names themselves, unless where stated, and unless implied such as by context, being copyrighted or trademarked elsewhere, or other means of statement or implication according to law in applicable jurisdiction(s).

Disclosure editor(s): Hierosoft LLC

Project author: Hierosoft LLC

This disclosure is a voluntary of how and where content in or used by this project was produced by LLM(s) or any tools that are "trained" in any way.

The main section of this disclosure lists such tools. For each, the version, install location, and a scope of their training sources in a way that is specific as possible.

Subsections of this disclosure contain prompts used to generate content, in a way that is complete to the best ability of the disclosure editor(s).

tool(s) used:
- Grok

Scope of use: code described in subsections--typically modified by hand to improve logic, variable naming, integration, etc, but in this commit, unmodified.

# winsizefix.py, readme.md, pyproject.toml
- 2026-01-07 https://grok.com/share/c2hhcmQtMg_a66c8254-8c88-49f0-b04f-cee0c48756b1

Make a wxPython program where you drag a shape out of the window to another window, and the window handle of the other program is obtained, and the other window is placed at int(screen_width*.25), int(screen_height)*.25, and the size is set to screen_width//2,screen_height//2. Focus on Window compatibility, but check platform.system() and do other methods in those cases. Do not import any windows-only modules if system is not "Windows".

I said drag from the window, not to the window. Make a canvas and draw crosshairs on it or whatever works. Add a label that says "Drag this to another window" No crosshairs if that's not feasible.

Dragging to meld causes:

```
wx._core.wxAssertionError: C++ assertion ""Assert failure"" failed at ..\..\src\common\wincmn.cpp(3454) in DoNotifyWindowAboutCaptureLost(): window that captured the mouse didn't process wxEVT_MOUSE_CAPTURE_LOST
Traceback (most recent call last):
  File "c:/Users/first/git/winsizefix/winsizefix.py", line 80, in on_motion
    self.drag_source.DoDragDrop(wx.Drag_DefaultMove)
wx._core.wxAssertionError: C++ assertion ""Assert failure"" failed at ..\..\src\common\wincmn.cpp(3454) in DoNotifyWindowAboutCaptureLost(): window that captured the mouse didn't process wxEVT_MOUSE_CAPTURE_LOST
```

Traceback (most recent call last):
  File "c:/Users/first/git/winsizefix/[winsizefix.py](http://winsizefix.py)", line 81, in on_motion
    drag_source.DoDragDrop(flags=wx.Drag_DefaultMove)
wx._core.wxAssertionError: C++ assertion ""Assert failure"" failed at ..\..\src\common\wincmn.cpp(3454) in DoNotifyWindowAboutCaptureLost(): window that captured the mouse didn't process wxEVT_MOUSE_CAPTURE_LOST

Add visual drag feedback

whenever the mouse button is down (and started being down in the window) move the crosshairs to the cursor, instead of doing that big flashing rectangle and "DRAGGING" silliness.

You're getting there, but there is a trail while dragging and each previous blue crosshairs aren't erased until release.

Cross-platform drag implementation

add a status bar and show messages there instead of in the console. Make a setStatus method to do so.

It can move and resize Meld and Thunderbird, but dragging to Windows Explorer or Chromium results in "No valid external window detected".  Is there a way to deal with that?

The script is called [winsizefix.py](http://winsizefix.py) in the root of the repo https://github.com/Hierosoft/WinSizeFix. Author Jake Gustafson <7557867+Poikilos@users.noreply.github.com>, Python 3.8 compatible or higher, requires pywin32 and wxPython (unless there is a way to only require pywin32 when using windows, but keep it as standard pyproject.toml notation).


Add the main function. Add a button to call win32gui.CascadeWindows. Here is the signature:
```
def CascadeWindows(
    hwndObject: _win32typing.PyHANDLE | int | None,
    how: int,
    rectObject: _win32typing.PyRECT | tuple[int, int, int, int] | int | None = None,
    childrenObject: tuple[_win32typing.PyHANDLE | int, ...] | None = None,
    /,
)
```
- pasted from pywin32\win32\win32gui.pyi

win32con has no attribute MDICASCADE

win32gui.CascadeWindows(None, 0, None, None) works. Use that. Now lets fix a graphical glitch resizing the window. Multiple copies of the dotted blue outline are created and get partially erased. The outline is only intact when the application first launches. This is not an expensive draw, so focus on reliability rather than weird optimizations, just avoid flicker as much as possible.
