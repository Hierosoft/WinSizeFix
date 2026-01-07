import wx
import platform

# Conditional import for Windows only
if platform.system() == 'Windows':
    import win32gui
    import win32con


class DragCanvas(wx.Window):
    def __init__(self, parent, status_bar):
        # Use wx.FULL_REPAINT_ON_RESIZE to ensure the entire window is repainted on resize
        super().__init__(
            parent,
            style=wx.BORDER_SUNKEN | wx.FULL_REPAINT_ON_RESIZE
        )
        self.SetBackgroundColour(wx.WHITE)
        self.SetDoubleBuffered(True)

        self.status_bar = status_bar
        self.system = platform.system()
        self.windows_support = (self.system == 'Windows')

        if self.windows_support:
            self.setStatus("Ready – drag to reposition/resize a window")
        else:
            self.setStatus(f"Window manipulation only supported on Windows (detected: {self.system})")

        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_LEFT_DOWN, self.on_left_down)
        self.Bind(wx.EVT_LEFT_UP, self.on_left_up)
        self.Bind(wx.EVT_MOUSE_CAPTURE_LOST, self.on_capture_lost)
        self.Bind(wx.EVT_MOTION, self.on_motion)

        self.drag_started = False
        self.cursor_pos = None

    def setStatus(self, message):
        if self.status_bar:
            self.status_bar.SetStatusText(message)

    def get_top_level_window(self, hwnd):
        """Climb from any child hwnd to the top-level parent window"""
        if not hwnd or hwnd == 0:
            return None
        parent = win32gui.GetParent(hwnd)
        while parent != 0:
            hwnd = parent
            parent = win32gui.GetParent(hwnd)
        return hwnd

    def on_paint(self, event):
        dc = wx.BufferedPaintDC(self)  # Use BufferedPaintDC for flicker-free painting
        w, h = self.GetClientSize()

        # Clear background explicitly (ensures no leftover artifacts on resize)
        dc.SetBackground(wx.Brush(self.GetBackgroundColour()))
        dc.Clear()

        # Base dotted blue rounded rectangle (always drawn fresh)
        dc.SetPen(wx.Pen(wx.Colour(50, 50, 200), 3, wx.PENSTYLE_DOT_DASH))
        dc.SetBrush(wx.TRANSPARENT_BRUSH)
        margin = 20
        dc.DrawRoundedRectangle(margin, margin, w - 2*margin, h - 2*margin, 10)

        # Instruction text
        dc.SetFont(wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        dc.SetTextForeground(wx.Colour(0, 0, 150))
        text = "Drag this to another window"
        tw, th = dc.GetTextExtent(text)
        dc.DrawText(text, (w - tw) // 2, (h - th) // 2 - 20)

        # Outward arrows (always visible)
        dc.SetPen(wx.Pen(wx.BLACK, 2))
        cx, cy = w // 2, h // 2 + 20
        a = 15
        dc.DrawLine(cx, cy - a, cx, cy + a)
        dc.DrawLine(cx - a, cy, cx + a, cy)
        dc.DrawLine(cx, cy - a, cx - 5, cy - a + 10)
        dc.DrawLine(cx, cy - a, cx + 5, cy - a + 10)
        dc.DrawLine(cx, cy + a, cx - 5, cy + a - 10)
        dc.DrawLine(cx, cy + a, cx + 5, cy + a - 10)
        dc.DrawLine(cx - a, cy, cx - a + 10, cy - 5)
        dc.DrawLine(cx - a, cy, cx - a + 10, cy + 5)
        dc.DrawLine(cx + a, cy, cx + a - 10, cy - 5)
        dc.DrawLine(cx + a, cy, cx + a - 10, cy + 5)

        # Live crosshairs during drag
        if self.drag_started and self.cursor_pos:
            x, y = self.cursor_pos
            dc.SetPen(wx.Pen(wx.Colour(0, 120, 255), 2))
            dc.DrawLine(0, y, w, y)
            dc.DrawLine(x, 0, x, h)
            dc.SetBrush(wx.TRANSPARENT_BRUSH)
            dc.SetPen(wx.Pen(wx.Colour(0, 120, 255), 3))
            dc.DrawCircle(x, y, 12)
            dc.SetBrush(wx.Brush(wx.Colour(0, 120, 255)))
            dc.DrawCircle(x, y, 4)

    def on_left_down(self, event):
        if not self.HasCapture():
            self.CaptureMouse()
        self.drag_started = True
        self.cursor_pos = event.GetPosition()
        self.setStatus("Dragging... release over another window")
        self.Refresh()
        event.Skip()

    def on_motion(self, event):
        if self.drag_started and event.LeftIsDown():
            new_pos = event.GetPosition()
            if new_pos != self.cursor_pos:
                self.cursor_pos = new_pos
                self.Refresh()  # Full repaint – clean and reliable

    def on_left_up(self, event):
        if not self.drag_started:
            return

        self.drag_started = False
        self.cursor_pos = None
        self.Refresh()

        if self.HasCapture():
            self.ReleaseMouse()

        if not self.windows_support:
            self.setStatus("Operation cancelled – not on Windows")
            return

        mouse_pos = wx.GetMousePosition()
        hwnd = win32gui.WindowFromPoint((mouse_pos.x, mouse_pos.y))
        our_hwnd = self.GetHandle()

        if hwnd and hwnd != our_hwnd and hwnd != 0:
            target_hwnd = self.get_top_level_window(hwnd)
            if target_hwnd and target_hwnd != our_hwnd:
                screen_w, screen_h = wx.GetDisplaySize()
                new_x = int(screen_w * 0.25)
                new_y = int(screen_h * 0.25)
                new_w = screen_w // 2
                new_h = screen_h // 2

                win32gui.MoveWindow(target_hwnd, new_x, new_y, new_w, new_h, True)
                win32gui.SetForegroundWindow(target_hwnd)

                title = win32gui.GetWindowText(target_hwnd)
                title = title if title else "Untitled window"
                self.setStatus(f"Success: Resized and moved '{title}'")
                return

        self.setStatus("No valid external top-level window detected")

    def on_capture_lost(self, event):
        self.drag_started = False
        self.cursor_pos = None
        self.Refresh()
        if self.HasCapture():
            self.ReleaseMouse()
        self.setStatus("Drag cancelled (mouse capture lost)")
        event.Skip()


class MainFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="WinSizeFix – Drag to Resize & Reposition", size=(500, 400))

        self.statusbar = self.CreateStatusBar(1)
        self.statusbar.SetStatusText("Ready")

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Instruction
        instr = wx.StaticText(panel, label="Click and drag from the box below onto any other application window")
        instr.SetFont(wx.Font(12, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        main_sizer.Add(instr, 0, wx.ALL | wx.CENTER, 15)

        # Canvas
        self.canvas = DragCanvas(panel, self.statusbar)
        main_sizer.Add(self.canvas, 1, wx.ALL | wx.EXPAND, 20)

        # Button row
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)

        cascade_btn = wx.Button(panel, label="Cascade All Windows")
        cascade_btn.SetToolTip("Arrange all top-level windows in a cascading overlap")
        cascade_btn.Bind(wx.EVT_BUTTON, self.on_cascade_windows)
        if not (platform.system() == 'Windows'):
            cascade_btn.Disable()

        btn_sizer.Add(cascade_btn, 0, wx.ALL, 10)
        btn_sizer.AddStretchSpacer()

        main_sizer.Add(btn_sizer, 0, wx.EXPAND)

        panel.SetSizer(main_sizer)
        self.Center()
        self.Show()

    def on_cascade_windows(self, event):
        if platform.system() != 'Windows':
            self.canvas.setStatus("CascadeWindows is only available on Windows")
            return

        try:
            win32gui.CascadeWindows(None, 0, None, None)
            self.canvas.setStatus("All windows cascaded")
        except Exception as e:
            self.canvas.setStatus(f"Cascade failed: {str(e)}")


def main():
    app = wx.App(False)
    frame = MainFrame()
    app.MainLoop()


if __name__ == '__main__':
    main()