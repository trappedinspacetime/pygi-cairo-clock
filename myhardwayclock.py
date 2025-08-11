#!/usr/bin/env python3
"""
whiteclock with improved position saving using a manual drag implementation.
"""
import math
from datetime import datetime
import cairo
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib 
import signal
import os
FPS = 4

# Global window reference for signal handlers
global_window = None
CONFIG_FILE = os.path.join(os.path.expanduser("~/.config"), "whiteclock.ini")

# --- YENİ: Manuel Sürükleme için Durum Değişkenleri ---
# Bu değişkenleri bir class içinde self.drag_active gibi tutmak yerine,
# doğrudan pencere nesnesine (win) özellik olarak ekleyeceğiz. Bu, global
# değişken kullanmaktan daha temiz bir yöntemdir.


def ensure_config_directory():
    """Ensure the ~/.config directory exists."""
    config_dir = os.path.expanduser("~/.config")
    try:
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
            print(f"Created config directory: {config_dir}")
        return True
    except Exception as e:
        print(f"Error creating config directory {config_dir}: {e}")
        return False

def update_input_region(window, da):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 200, 200)
    ctx = cairo.Context(surface)
    ctx.set_source_rgba(0, 0, 0, 0)
    ctx.set_operator(cairo.OPERATOR_SOURCE)
    ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER)
    hands(ctx)
    circle(ctx)
    ticks(ctx)
    face(ctx)
    region = Gdk.cairo_region_create_from_surface(surface)
    window.input_shape_combine_region(region)

# --- KALDIRILDI: Bu fonksiyonlar artık kullanılmıyor ---
# def _drag_callback(widget, event, window):
# def _drag_end_callback(widget, event, window):

# --- YENİ: Manuel Sürükleme Fonksiyonları ---

def on_button_press_manual(widget, event, window):
    """Fare düğmesine basıldığında çağrılır ve sürüklemeyi başlatır."""
    if event.button == 1:  # Sol fare tuşu
        # Sürüklemenin aktif olduğunu ve başlangıç koordinatlarını pencereye kaydet
        window.drag_active = True
        window.drag_start_x = event.x
        window.drag_start_y = event.y
        print("Manual drag started.")
        return True
    return False

def on_button_release_manual(widget, event, window):
    """Fare düğmesi bırakıldığında çağrılır, sürüklemeyi bitirir ve konumu kaydeder."""
    if event.button == 1:
        window.drag_active = False
        print("Manual drag ended. Saving position.")
        # Sürükleme bittiği için pozisyonu kaydet
        save_position(window)
        return True
    return False

def on_motion_notify_manual(widget, event, window):
    """Fare hareket ettiğinde çağrılır ve pencereyi taşır."""
    # Sadece sürükleme aktifken işlem yap
    if getattr(window, 'drag_active', False):
        # Pencerenin mevcut ekran konumunu al
        x, y = window.get_position()

        # Yeni konumu hesapla:
        # Mevcut pozisyon + (farenin pencere içindeki yeni konumu - farenin pencere içindeki eski konumu)
        new_x = x + (event.x - window.drag_start_x)
        new_y = y + (event.y - window.drag_start_y)

        # Pencereyi yeni konuma taşı (integer değerler beklenir)
        window.move(int(new_x), int(new_y))
        return True
    return False

# --- Çizim ve diğer yardımcı fonksiyonlar (Değişiklik yok) ---
def ticks(ctx):
    ctx.set_source_rgb(1, 1, 1)
    ctx.save()
    ctx.translate(100, 100)
    ctx.rotate(math.pi/12)
    for i in range(1, 13):
        ctx.set_line_width(1)
        for j in range(4):
            ctx.rotate(math.pi/30)
            ctx.move_to(50, 50)
            ctx.rel_line_to(2, 2)
            ctx.stroke()
        
        ctx.set_line_width(3)
        ctx.rotate(math.pi/30)
        ctx.move_to(50, 50)
        ctx.rel_line_to(2, 2)
        ctx.stroke()
    ctx.restore()

def face(ctx):
    ctx.translate(100, 100)
    for i in range(1, 13):
        ctx.move_to(58 * math.cos(2 * (i - 7.5) * 0.75 * math.pi / 9 + (0.75 * math.pi)) - 5, 
                    58 * math.sin(2 * (i - 7.5) * 0.75 * math.pi / 9 + (0.75 * math.pi)) + 5)
        ctx.set_line_width(1)
        ctx.select_font_face("Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(12)
        ctx.set_source_rgb(1, 1, 1)
        ctx.show_text(str(i))

def hands(ctx):
    ctx.save()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.0)
    ctx.set_operator(cairo.OPERATOR_SOURCE)
    ctx.paint()
    ctx.set_operator(cairo.OPERATOR_CLEAR)
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.translate(50, 50)
    ctx.scale(100, 100)
    curtime = datetime.now()
    h = float(curtime.hour)
    m = float(curtime.minute)
    s = float(curtime.second)
    m += s / 60
    h += m / 60
    h = (h % 12) / 6 * math.pi
    m = m / 30 * math.pi
    s = s / 30 * math.pi

    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0.5, 0.5)
    ctx.line_to(0.5 + 0.3 * math.sin(h), 0.5 - 0.3 * math.cos(h))
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.8)
    ctx.set_line_width(0.075)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 1.0)
    ctx.set_line_width(0.05)
    ctx.stroke()
    ctx.move_to(0.5, 0.5)
    ctx.line_to(0.5 + 0.35 * math.sin(m), 0.5 - 0.35 * math.cos(m))
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.8)
    ctx.set_line_width(0.065)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 1.0)
    ctx.set_line_width(0.04)
    ctx.stroke()
    ctx.move_to(0.5, 0.5)
    ctx.line_to(0.5 + 0.4 * math.sin(s), 0.5 - 0.4 * math.cos(s))
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.8)
    ctx.set_line_width(0.055)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 1.0)
    ctx.set_line_width(0.03)
    ctx.stroke()
    ctx.move_to(0.55, 0.5)
    ctx.arc(0.5, 0.5, 0.05, 0, 2 * math.pi)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 1.0)
    ctx.fill_preserve()
    ctx.set_line_width(0.015)
    ctx.set_source_rgba(0.0, 0.0, 0.0, 1.0)
    ctx.stroke()
    ctx.restore()

def circle(ctx):
    ctx.arc(100, 100, 75, 0, 4 * math.pi/2)

def draw(da, ctx):
    ctx.set_tolerance(0.1)
    ctx.save()
    ctx.new_path()
    hands(ctx)
    ctx.restore()
    circle(ctx)
    ticks(ctx)
    face(ctx)
    ctx.stroke()
    GLib.idle_add(update_input_region, da.get_toplevel(), da)

def on_timeout(widget):
    widget.queue_draw()
    return True

def save_position(window):
    """Save window position to config.ini with error handling"""
    try:
        pos_x, pos_y = window.get_position()
        print(f"Saving position: {pos_x}, {pos_y}")
        
        if ensure_config_directory():
            with open(CONFIG_FILE, "w") as f:
                f.write(f"pos_x={pos_x}\n")
                f.write(f"pos_y={pos_y}\n")
                f.flush()
                os.fsync(f.fileno())
            print(f"Position saved to {CONFIG_FILE}")
            return True
        else:
            print(f"Failed to ensure config directory for {CONFIG_FILE}")
            return False
    except Exception as e:
        print(f"Error saving position: {e}")
        return False

def load_position(window):
    """Load window position from config.ini with error handling"""
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r") as f:
                pos_x, pos_y = None, None
                for line in f:
                    key, value = line.strip().split("=")
                    if key == "pos_x":
                        pos_x = int(value)
                    elif key == "pos_y":
                        pos_y = int(value)
                if pos_x is not None and pos_y is not None:
                    window.move(pos_x, pos_y)
                    print(f"Position loaded: {pos_x}, {pos_y}")
                else:
                    print("Incomplete position data in config file")
        else:
            print(f"Config file {CONFIG_FILE} does not exist, using default position")
            save_position(window)
    except Exception as e:
        print(f"Position load error: {e}")

def on_close(window, event):
    print("Window close event triggered")
    save_position(window)
    Gtk.main_quit()
    return False

def on_sigterm(signum, frame):
    print(f"Received signal {signum}, saving position")
    if global_window:
        save_position(global_window)
    Gtk.main_quit()

def main():
    global global_window
    win = Gtk.Window(title="Hayriye Saati")
    global_window = win
    
    # Pencereye sürükleme durumu için özellikler ekle
    win.drag_active = False
    win.drag_start_x = 0
    win.drag_start_y = 0
    
    load_position(win)
    win.connect("delete-event", on_close)
    win.connect('destroy', lambda w: Gtk.main_quit())
    
    screen = win.get_screen()
    rgba = screen.get_rgba_visual()
    if rgba and screen.is_composited():
        win.set_visual(rgba)
    
    win.set_app_paintable(True)
    win.set_decorated(False)
    win.set_skip_taskbar_hint(True)
    win.set_keep_below(True)
    win.set_accept_focus(False)
    
    drawingarea = Gtk.DrawingArea()
    win.add(drawingarea)
    drawingarea.connect('draw', draw)
    GLib.timeout_add(1000 // FPS, on_timeout, win)
    
    # --- DEĞİŞİKLİK: Manuel sürükleme için olayları ve maskeleri ayarla ---
    drawingarea.add_events(
        Gdk.EventMask.BUTTON_PRESS_MASK | 
        Gdk.EventMask.BUTTON_RELEASE_MASK |
        Gdk.EventMask.POINTER_MOTION_MASK
    )
    # Eski _drag_callback yerine yeni manuel fonksiyonları bağla
    drawingarea.connect('button-press-event', on_button_press_manual, win)
    drawingarea.connect('button-release-event', on_button_release_manual, win)
    drawingarea.connect('motion-notify-event', on_motion_notify_manual, win)
    
    signal.signal(signal.SIGTERM, on_sigterm)
    signal.signal(signal.SIGINT, on_sigterm)
    
    win.show_all()
    print("Window shown, starting main loop")
    Gtk.main()

if __name__ == '__main__':
    main()
