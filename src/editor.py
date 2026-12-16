"""Clicker Heroes Editor: import a save, edit it, export it."""

from __future__ import annotations

import ctypes
import json
import os
import sys
import time
import tkinter as tk
from tkinter import filedialog

if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

import customtkinter as ctk
from PIL import Image, ImageDraw

from fields import COMBAT, CURRENCIES, JSON_BLOCKS, OPTIONS, OVERVIEW, PANELS, PROGRESS, CURATED
from i18n import LANGS, text, tip
from saveio import SaveError, decode_save, encode_save

BG = "#07161c"
CARD = "#0e242e"
CARD_2 = "#0a1c24"
LINE = "#1d4654"
INK = "#e6f6f8"
MUTED = "#8eb4be"
ACCENT = "#22b8cf"
ACCENT_HOT = "#67e8f9"
SOFT = "#134e5e"
DANGER = "#fb7185"

NAV = ["overview", "currencies", "progress", "combat", "options", "collections", "all_values"]
FONT_FOR = {
    "zh": "Microsoft YaHei UI",
    "ja": "Yu Gothic UI",
    "ko": "Malgun Gothic",
    "th": "Leelawadee UI",
    "hi": "Nirmala UI",
    "bn": "Nirmala UI",
    "ar": "Segoe UI",
}


def app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def resource(name: str) -> str:
    base = getattr(sys, "_MEIPASS", app_dir()) if getattr(sys, "frozen", False) else app_dir()
    return os.path.join(base, name)


def settings_path() -> str:
    return os.path.join(app_dir(), "editor_settings.json")


def split_drop(data: str) -> list[str]:
    paths: list[str] = []
    token = ""
    braced = False
    for char in data:
        if char == "{" and not braced:
            braced = True
            token = ""
        elif char == "}" and braced:
            braced = False
            paths.append(token)
            token = ""
        elif char == " " and not braced:
            if token:
                paths.append(token)
                token = ""
        else:
            token += char
    if token:
        paths.append(token)
    return paths


def show_value(value) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def glyph(kind: str, color: str) -> Image.Image:
    rgb = tuple(int(color.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    image = Image.new("RGBA", (18, 18), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    ink = rgb + (255,)
    if kind == "overview":
        draw.rounded_rectangle((3, 3, 7, 7), radius=1, fill=ink)
        draw.rounded_rectangle((10, 3, 15, 7), radius=1, fill=ink)
        draw.rounded_rectangle((3, 10, 7, 15), radius=1, fill=ink)
        draw.rounded_rectangle((10, 10, 15, 15), radius=1, fill=ink)
    elif kind == "currencies":
        draw.ellipse((2, 2, 15, 15), outline=ink, width=2)
        draw.line((5, 9, 13, 9), fill=ink, width=2)
    elif kind == "progress":
        draw.polygon([(3, 14), (9, 3), (15, 14)], outline=ink)
    elif kind == "combat":
        draw.polygon([(9, 1), (11, 7), (17, 7), (12, 11), (14, 17), (9, 13), (4, 17), (6, 11), (1, 7), (7, 7)], fill=ink)
    elif kind == "options":
        draw.ellipse((2, 2, 15, 15), outline=ink, width=2)
        draw.ellipse((7, 7, 11, 11), fill=ink)
    elif kind == "collections":
        draw.rectangle((3, 4, 15, 14), outline=ink, width=2)
        draw.line((3, 8, 15, 8), fill=ink, width=2)
    else:
        draw.line((3, 5, 15, 5), fill=ink, width=2)
        draw.line((3, 9, 15, 9), fill=ink, width=2)
        draw.line((3, 13, 12, 13), fill=ink, width=2)
    return image


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Motion:
    def __init__(self):
        self.token = 0

    def stop(self) -> None:
        self.token += 1

    def play(self, widget, start: float, end: float, ms: int, on_step=None, on_done=None) -> None:
        self.token += 1
        token = self.token
        steps = max(1, int(ms / 16))

        def frame(i: int) -> None:
            if token != self.token:
                return
            try:
                if not widget.winfo_exists():
                    return
                t = smooth(i / steps)
                widget.attributes("-alpha", start + (end - start) * t)
            except tk.TclError:
                if i == 0 and on_done:
                    on_done()
                return
            if on_step:
                on_step(t)
            if i < steps:
                widget.after(16, lambda: frame(i + 1))
            elif on_done:
                on_done()

        frame(0)


class Tip:
    window = None
    label = None
    motion = Motion()
    generation = 0

    def __init__(self, widget, get_text, get_font=None):
        self.widget = widget
        self.get_text = get_text
        self.get_font = get_font
        self._after = None
        try:
            widget.bind("<Enter>", self._schedule, add="+")
            widget.bind("<Leave>", self._dismiss, add="+")
            widget.bind("<ButtonPress-1>", self._dismiss, add="+")
        except Exception:
            return

    def _schedule(self, _event=None) -> None:
        Tip.generation += 1
        generation = Tip.generation
        self._cancel()
        try:
            self._after = self.widget.after(220, lambda: self._open(generation))
        except tk.TclError:
            return

    def _cancel(self) -> None:
        if self._after is None:
            return
        try:
            self.widget.after_cancel(self._after)
        except tk.TclError:
            pass
        self._after = None

    def _dismiss(self, _event=None) -> None:
        self._cancel()
        Tip.generation += 1
        generation = Tip.generation
        if Tip.window is None or not Tip.window.winfo_exists():
            return
        try:
            current = float(Tip.window.attributes("-alpha"))
        except tk.TclError:
            current = 1

        def done() -> None:
            if generation != Tip.generation:
                return
            if Tip.window is not None and Tip.window.winfo_exists():
                Tip.window.withdraw()

        Tip.motion.play(Tip.window, current, 0, 120, on_done=done)

    def _ensure(self) -> None:
        if Tip.window is not None and Tip.window.winfo_exists():
            return
        tip = tk.Toplevel(self.widget.winfo_toplevel())
        tip.overrideredirect(True)
        tip.attributes("-topmost", True)
        tip.configure(bg=ACCENT)
        label = tk.Label(tip, justify="left", wraplength=420, padx=10, pady=7)
        label.pack(padx=1, pady=1)
        Tip.window = tip
        Tip.label = label

    def _open(self, generation: int) -> None:
        self._after = None
        if generation != Tip.generation:
            return
        self._ensure()
        family = self.get_font() if self.get_font else ("Segoe UI", 10)
        Tip.label.configure(text=self.get_text(), bg=CARD, fg=INK, font=family)
        Tip.window.configure(bg=ACCENT)
        Tip.window.update_idletasks()
        width = Tip.window.winfo_width()
        height = Tip.window.winfo_height()
        x = self.widget.winfo_rootx()
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 8
        screen_w = self.widget.winfo_screenwidth()
        screen_h = self.widget.winfo_screenheight()
        if y + height > screen_h - 8:
            y = self.widget.winfo_rooty() - height - 8
        x = max(8, min(x, screen_w - width - 8))
        rest_y = y

        def place(t: float) -> None:
            if generation != Tip.generation:
                return
            Tip.window.geometry(f"+{x}+{rest_y + int((1 - t) * 8)}")

        try:
            Tip.window.attributes("-alpha", 0)
        except tk.TclError:
            Tip.window.geometry(f"+{x}+{rest_y}")
            Tip.window.deiconify()
            return
        Tip.window.deiconify()
        Tip.window.lift()
        Tip.motion.play(Tip.window, 0, 1, 150, on_step=place)


class Editor(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.withdraw()
        self._alpha_ok = True
        try:
            self.attributes("-alpha", 0)
        except tk.TclError:
            self._alpha_ok = False
        self.lang = self._load_lang()
        self.data: dict | None = None
        self.marker = "7e8bb5a89f2842ac4af01b3b7e228592"
        self.path: str | None = None
        self.dirty = False
        self.section = "overview"
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self.nav_marks: dict[str, ctk.CTkFrame] = {}
        self._icons: dict[str, ctk.CTkImage] = {}
        self.search_var = tk.StringVar()
        self._opened = False
        self._window_motion = Motion()
        self._stage_motion = Motion()
        self._stage_veil = None
        self._busy_token = 0
        self._busy = None
        self._busy_motion = Motion()
        self._card_motion = Motion()

        self.title(text(self.lang, "app"))
        self.configure(fg_color=BG)
        self.geometry("1080x720")
        self.minsize(960, 640)
        icon = resource("icon.ico")
        if os.path.exists(icon):
            try:
                self.iconbitmap(icon)
            except Exception:
                pass
        self._build()
        self._apply_chrome()
        self._show_section("overview", animate=False)
        self._try_drop()
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.after(30, self._fade_window)

    def _font(self, size: int, weight: str = "normal") -> ctk.CTkFont:
        family = FONT_FOR.get(self.lang, "Segoe UI")
        return ctk.CTkFont(family=family, size=size, weight=weight)

    def _load_lang(self) -> str:
        try:
            with open(settings_path(), encoding="utf-8") as handle:
                stored = json.load(handle)
            code = stored.get("lang", "en")
        except (OSError, json.JSONDecodeError):
            code = "en"
        if code not in {item[0] for item in LANGS}:
            return "en"
        return code

    def _save_lang(self) -> None:
        try:
            with open(settings_path(), "w", encoding="utf-8") as handle:
                json.dump({"lang": self.lang}, handle)
        except OSError:
            pass

    def _t(self, key: str) -> str:
        return text(self.lang, key)

    def _tip_font(self):
        return (FONT_FOR.get(self.lang, "Segoe UI"), 10)

    def _tip(self, widget, key: str) -> None:
        Tip(widget, lambda key=key: self._t(key), self._tip_font)

    def _field_tip(self, widget, field: str) -> None:
        Tip(widget, lambda field=field: tip(self.lang, field), self._tip_font)

    def _build(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(14, 6))
        logo = self._logo()
        ctk.CTkLabel(header, text="", image=logo).pack(side="left")
        titles = ctk.CTkFrame(header, fg_color="transparent")
        titles.pack(side="left", padx=(10, 0))
        self.title_label = ctk.CTkLabel(titles, text="", font=self._font(22, "bold"), text_color=INK, anchor="w")
        self.title_label.pack(anchor="w")
        self.subtitle_label = ctk.CTkLabel(titles, text="", font=self._font(12), text_color=MUTED, anchor="w")
        self.subtitle_label.pack(anchor="w")
        self.lang_menu = ctk.CTkOptionMenu(
            header,
            values=[name for _code, name in LANGS],
            command=self._on_language,
            fg_color=CARD,
            button_color=SOFT,
            button_hover_color=ACCENT,
            dropdown_fg_color=CARD,
            dropdown_hover_color=SOFT,
            text_color=INK,
            width=180,
        )
        self.lang_menu.pack(side="right")
        self._tip(self.lang_menu, "tip_lang")

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=18, pady=(0, 8))
        self.import_btn = self._action(actions, "import", self._import, "tip_import")
        self.export_btn = self._action(actions, "export", self._export, "tip_export")
        self.save_btn = self._action(actions, "save", self._save, "tip_save")
        self.drop_label = ctk.CTkLabel(actions, text="", text_color=MUTED, font=self._font(12), anchor="w")
        self.drop_label.pack(side="left", padx=(16, 0))
        self._tip(self.drop_label, "tip_drop")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=(0, 8))
        side = ctk.CTkFrame(body, fg_color=CARD, corner_radius=14, border_width=1, border_color=LINE, width=210)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self.side = side
        for key in NAV:
            holder = ctk.CTkFrame(side, fg_color="transparent", height=42)
            holder.pack(fill="x", padx=8, pady=2)
            holder.pack_propagate(False)
            button = ctk.CTkButton(
                holder,
                text="",
                anchor="w",
                height=36,
                corner_radius=8,
                hover=False,
                font=self._font(13, "bold"),
                command=lambda key=key: self._show_section(key),
            )
            button.pack(fill="x")
            mark = ctk.CTkFrame(holder, width=3, height=36, corner_radius=2, fg_color=BG)
            mark.place(x=0, y=3)
            self.nav_buttons[key] = button
            self.nav_marks[key] = mark
            Tip(button, lambda key=key: self._t("tip_" + key), self._tip_font)

        self.stage = ctk.CTkScrollableFrame(
            body,
            fg_color="transparent",
            scrollbar_fg_color=BG,
            scrollbar_button_color=LINE,
            scrollbar_button_hover_color=ACCENT,
        )
        self.stage.pack(side="left", fill="both", expand=True, padx=(12, 0))

        footer = ctk.CTkFrame(self, fg_color=CARD, corner_radius=12, border_width=1, border_color=LINE, height=42)
        footer.pack(fill="x", padx=18, pady=(0, 14))
        footer.pack_propagate(False)
        self.status_label = ctk.CTkLabel(footer, text="", text_color=MUTED, font=self._font(12), anchor="w")
        self.status_label.pack(side="left", padx=14)

    def _logo(self) -> ctk.CTkImage:
        path = resource("icon.png")
        if os.path.exists(path):
            image = Image.open(path).resize((36, 36), Image.Resampling.LANCZOS)
        else:
            image = glyph("overview", ACCENT).resize((36, 36))
        self._logo_ref = ctk.CTkImage(light_image=image, dark_image=image, size=(36, 36))
        return self._logo_ref

    def _action(self, parent, key: str, command, tip_key: str) -> ctk.CTkButton:
        button = ctk.CTkButton(
            parent,
            text="",
            command=command,
            width=120,
            height=34,
            corner_radius=8,
            fg_color=SOFT,
            hover_color=ACCENT,
            text_color=INK,
            font=self._font(13, "bold"),
        )
        button.pack(side="left", padx=(0, 8))
        self._tip(button, tip_key)
        return button

    def _apply_chrome(self) -> None:
        family = self._font(13)
        self.title_label.configure(text=self._t("app"), font=self._font(22, "bold"))
        self.subtitle_label.configure(text=self._t("subtitle"), font=self._font(12))
        self.import_btn.configure(text=self._t("import"), font=self._font(13, "bold"))
        self.export_btn.configure(text=self._t("export"), font=self._font(13, "bold"))
        self.save_btn.configure(text=self._t("save"), font=self._font(13, "bold"))
        self.drop_label.configure(text=self._t("drop"), font=self._font(12))
        self.lang_menu.set(dict(LANGS)[self.lang])
        self.lang_menu.configure(font=family)
        for key, button in self.nav_buttons.items():
            image = glyph(key, INK if key == self.section else MUTED)
            photo = ctk.CTkImage(light_image=image, dark_image=image, size=(16, 16))
            self._icons[key] = photo
            selected = key == self.section
            button.configure(
                text="  " + self._t(key),
                image=photo,
                font=self._font(13, "bold"),
                fg_color=SOFT if selected else "transparent",
                text_color=INK if selected else MUTED,
            )
            self.nav_marks[key].configure(fg_color=ACCENT if selected else BG)
        self._set_status(self._t("ready") if self.data is None else self._t("dirty" if self.dirty else "loaded"))

    def _fade_window(self) -> None:
        self.update_idletasks()
        self.deiconify()
        self.lift()
        if not self._alpha_ok:
            self._opened = True
            return

        def done() -> None:
            self._opened = True

        self._window_motion.play(self, 0, 1, 320, on_done=done)

    def _drop_veil(self) -> None:
        self._stage_motion.stop()
        veil = self._stage_veil
        self._stage_veil = None
        if veil is not None:
            try:
                veil.destroy()
            except tk.TclError:
                pass

    def _box(self, widget) -> tuple[int, int, int, int] | None:
        try:
            widget.update_idletasks()
            width = widget.winfo_width()
            height = widget.winfo_height()
            if width < 40 or height < 40:
                return None
            return widget.winfo_rootx(), widget.winfo_rooty(), width, height
        except tk.TclError:
            return None

    def _cover_stage(self):
        if not self._opened:
            return None
        self._drop_veil()
        box = self._box(self.stage)
        if box is None:
            return None
        x, y, width, height = box
        veil = tk.Toplevel(self)
        veil.overrideredirect(True)
        veil.transient(self)
        veil.configure(bg=BG)
        veil.geometry(f"{width}x{height}+{x}+{y}")
        try:
            veil.attributes("-alpha", 1)
            veil.attributes("-topmost", True)
        except tk.TclError:
            veil.destroy()
            return None
        veil.lift()
        self._stage_veil = veil
        return veil

    def _reveal_stage(self, veil) -> None:
        if veil is None or self._stage_veil is not veil:
            return

        def place(_t: float) -> None:
            current = self._box(self.stage)
            if current is None or not veil.winfo_exists():
                return
            vx, vy, vw, vh = current
            veil.geometry(f"{vw}x{vh}+{vx}+{vy}")

        def done() -> None:
            if self._stage_veil is veil:
                self._stage_veil = None
            try:
                veil.destroy()
            except tk.TclError:
                pass

        self._stage_motion.play(veil, 1, 0, 260, on_step=place, on_done=done)

    def _show_section(self, key: str, animate: bool = True) -> None:
        veil = self._cover_stage() if animate else None
        self.section = key
        self._apply_chrome()
        for child in self.stage.winfo_children():
            child.destroy()
        card = ctk.CTkFrame(self.stage, fg_color=CARD, corner_radius=14, border_width=1, border_color=LINE)
        card.pack(fill="x", padx=4, pady=4)
        title = ctk.CTkLabel(card, text=self._t(key), text_color=INK, font=self._font(18, "bold"), anchor="w")
        title.pack(anchor="w", padx=16, pady=(14, 2))
        blurb = ctk.CTkLabel(
            card,
            text=self._t("tip_" + key),
            text_color=MUTED,
            font=self._font(12),
            anchor="w",
            justify="left",
            wraplength=720,
        )
        blurb.pack(anchor="w", padx=16, pady=(0, 10))
        Tip(title, lambda key=key: self._t("tip_" + key), self._tip_font)
        if self.data is None:
            empty = ctk.CTkLabel(card, text=self._t("ready"), text_color=MUTED, font=self._font(13))
            empty.pack(anchor="w", padx=16, pady=(0, 16))
        elif key == "collections":
            self._build_json(card)
        elif key == "all_values":
            self._build_search(card)
            self._build_scalars(card, self._remaining_keys(), searchable=True)
        else:
            keys = dict(PANELS)[key]
            self._build_scalars(card, [name for name in keys if name in self.data])
        self._scroll_top()
        if veil is not None:
            self.after(20, lambda: self._reveal_stage(veil))

    def _scroll_top(self) -> None:
        canvas = getattr(self.stage, "_parent_canvas", None)
        if canvas is None:
            return
        try:
            canvas.update_idletasks()
            canvas.yview_moveto(0)
        except tk.TclError:
            pass

    def _remaining_keys(self) -> list[str]:
        keys = []
        for name, value in self.data.items():
            if name in CURATED or isinstance(value, (dict, list)):
                continue
            keys.append(name)
        return keys

    def _build_search(self, parent) -> None:
        box = ctk.CTkEntry(
            parent,
            textvariable=self.search_var,
            height=34,
            corner_radius=8,
            fg_color=CARD_2,
            border_color=LINE,
            text_color=INK,
            placeholder_text=self._t("search"),
            font=self._font(13),
        )
        box.pack(fill="x", padx=16, pady=(0, 8))
        self._tip(box, "tip_search")
        box.bind("<KeyRelease>", lambda _event: self._filter_rows())

    def _build_scalars(self, parent, keys: list[str], searchable: bool = False) -> None:
        query = self.search_var.get().casefold().strip() if searchable else ""
        self._rows = []
        for key in keys:
            if query and query not in key.casefold() and query not in tip(self.lang, key).casefold():
                continue
            value = self.data[key]
            row = ctk.CTkFrame(parent, fg_color=CARD_2, corner_radius=10)
            row.pack(fill="x", padx=16, pady=4)
            name = ctk.CTkLabel(row, text=key, text_color=INK, font=self._font(13, "bold"), anchor="w")
            name.pack(anchor="w", padx=12, pady=(8, 0))
            explain = ctk.CTkLabel(
                row, text=tip(self.lang, key), text_color=MUTED, font=self._font(12), anchor="w", justify="left", wraplength=760
            )
            explain.pack(anchor="w", padx=12, pady=(0, 4))
            if isinstance(value, bool):
                switch = ctk.CTkSwitch(row, text=self._t("on") if value else self._t("off"), progress_color=ACCENT, font=self._font(12))
                if value:
                    switch.select()
                switch.configure(command=lambda key=key, switch=switch: self._set_bool(key, switch))
                switch.pack(anchor="w", padx=12, pady=(0, 10))
                self._field_tip(switch, key)
            else:
                entry = ctk.CTkEntry(
                    row, height=32, corner_radius=8, fg_color=BG, border_color=LINE, text_color=INK, font=self._font(13)
                )
                entry.insert(0, show_value(value))
                entry.pack(fill="x", padx=12, pady=(0, 10))
                entry.bind("<FocusOut>", lambda _event, key=key, entry=entry: self._set_text(key, entry))
                entry.bind("<Return>", lambda _event, key=key, entry=entry: self._set_text(key, entry))
                self._field_tip(entry, key)
            self._field_tip(name, key)
            self._rows.append((key, row))

    def _filter_rows(self) -> None:
        if self.section != "all_values" or self.data is None:
            return
        self._show_section("all_values", animate=False)

    def _build_json(self, parent) -> None:
        for label_key, field in JSON_BLOCKS:
            if field not in self.data:
                continue
            block = ctk.CTkFrame(parent, fg_color=CARD_2, corner_radius=10)
            block.pack(fill="x", padx=16, pady=6)
            name = ctk.CTkLabel(block, text=self._t(label_key), text_color=INK, font=self._font(14, "bold"), anchor="w")
            name.pack(anchor="w", padx=12, pady=(8, 0))
            explain = ctk.CTkLabel(block, text=tip(self.lang, field), text_color=MUTED, font=self._font(12), anchor="w", justify="left", wraplength=760)
            explain.pack(anchor="w", padx=12)
            editor = ctk.CTkTextbox(
                block, height=140, fg_color=BG, border_color=LINE, border_width=1, text_color=INK, font=self._font(12)
            )
            editor.pack(fill="x", padx=12, pady=6)
            editor.insert("1.0", json.dumps(self.data[field], ensure_ascii=False, indent=2))
            button = ctk.CTkButton(
                block,
                text=self._t("apply"),
                width=140,
                height=32,
                fg_color=ACCENT,
                hover_color=ACCENT_HOT,
                text_color="#042226",
                font=self._font(13, "bold"),
                command=lambda field=field, editor=editor: self._apply_json(field, editor),
            )
            button.pack(anchor="w", padx=12, pady=(0, 10))
            self._field_tip(name, field)
            Tip(button, lambda field=field: tip(self.lang, field), self._tip_font)
            Tip(editor, lambda field=field: tip(self.lang, field), self._tip_font)

    def _set_bool(self, key: str, switch) -> None:
        value = bool(switch.get())
        self.data[key] = value
        switch.configure(text=self._t("on") if value else self._t("off"))
        self._mark_dirty()

    def _set_text(self, key: str, entry) -> None:
        raw = entry.get().strip()
        old = self.data[key]
        try:
            if isinstance(old, bool):
                return
            if isinstance(old, int) and not isinstance(old, bool):
                value = int(raw)
            elif isinstance(old, float):
                value = float(raw)
            else:
                value = raw
        except ValueError:
            self._set_status(self._t("bad_number"), bad=True)
            entry.delete(0, "end")
            entry.insert(0, show_value(old))
            return
        self.data[key] = value
        self._mark_dirty()

    def _apply_json(self, field: str, editor) -> None:
        raw = editor.get("1.0", "end").strip()
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            self._set_status(self._t("bad_json"), bad=True)
            return
        self.data[field] = value
        self._mark_dirty()

    def _mark_dirty(self) -> None:
        self.dirty = True
        self._set_status(self._t("dirty"))

    def _set_status(self, message: str, bad: bool = False) -> None:
        self.status_label.configure(text=message, text_color=DANGER if bad else MUTED, font=self._font(12))

    def _on_language(self, name: str) -> None:
        for code, label in LANGS:
            if label == name:
                self.lang = code
                break
        self._save_lang()
        self._show_section(self.section)

    def _try_drop(self) -> None:
        try:
            from tkinterdnd2 import DND_FILES, TkinterDnD
        except Exception:
            return
        try:
            self.TkdndVersion = TkinterDnD._require(self)
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            return

    def _on_drop(self, event) -> None:
        paths = split_drop(event.data)
        if paths:
            self._load_path(paths[0])

    def _import(self) -> None:
        path = filedialog.askopenfilename(
            title=self._t("open_title"),
            filetypes=[("Text", "*.txt"), ("All files", "*.*")],
        )
        if path:
            self._load_path(path)

    def _load_path(self, path: str) -> None:
        if self._busy is not None:
            return
        self._show_busy(self._t("loading"), os.path.basename(path))
        self.after(40, lambda: self._load_now(path))

    def _load_now(self, path: str) -> None:
        try:
            raw = open(path, encoding="utf-8").read()
            data, marker = decode_save(raw)
        except (OSError, SaveError):
            self._hide_busy(lambda: self._set_status(self._t("bad_file"), bad=True), hold=180)
            return
        self.data = data
        self.marker = marker
        self.path = path
        self.dirty = False
        self._show_section(self.section, animate=False)
        self._hide_busy(lambda: self._set_status(self._t("loaded")), hold=520)

    def _export(self) -> None:
        if self.data is None:
            self._set_status(self._t("ready"))
            return
        path = filedialog.asksaveasfilename(
            title=self._t("save_title"),
            defaultextension=".txt",
            initialfile="clickerHeroSave.txt",
            filetypes=[("Text", "*.txt")],
        )
        if not path:
            return
        self._write_async(path, "exported")

    def _save(self) -> None:
        if self.data is None:
            self._set_status(self._t("ready"))
            return
        if not self.path:
            self._set_status(self._t("no_file"), bad=True)
            return
        self._write_async(self.path, "saved", clear_dirty=True)

    def _write_async(self, path: str, status_key: str, clear_dirty: bool = False) -> None:
        if self._busy is not None:
            return
        self._show_busy(self._t("saving"), os.path.basename(path))

        def work() -> None:
            try:
                payload = encode_save(self.data, self.marker)
                with open(path, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(payload)
            except OSError:
                self._hide_busy(lambda: self._set_status(self._t("bad_write"), bad=True), hold=180)
                return
            if clear_dirty:
                self.dirty = False
            self._hide_busy(lambda: self._set_status(self._t(status_key)), hold=380)

        self.after(40, work)

    def _show_busy(self, message: str, detail: str) -> None:
        self._clear_busy()
        self._busy_token += 1
        token = self._busy_token
        dim = tk.Toplevel(self)
        dim.overrideredirect(True)
        dim.configure(bg="#02090c")
        card = tk.Toplevel(self)
        card.overrideredirect(True)
        card.configure(bg=ACCENT)
        inner = tk.Frame(card, bg=CARD)
        inner.pack(padx=1, pady=1)
        accent = tk.Frame(inner, bg=ACCENT, height=3)
        accent.pack(fill="x")
        body = tk.Frame(inner, bg=CARD)
        body.pack(padx=18, pady=16)
        canvas = tk.Canvas(body, width=44, height=44, bg=CARD, highlightthickness=0)
        canvas.pack(side="left", padx=(0, 14))
        words = tk.Frame(body, bg=CARD)
        words.pack(side="left")
        family = FONT_FOR.get(self.lang, "Segoe UI")
        tk.Label(words, text=message, bg=CARD, fg=INK, font=(family, 13, "bold"), anchor="w").pack(anchor="w")
        tk.Label(words, text=detail, bg=CARD, fg=MUTED, font=(family, 11), anchor="w", wraplength=240, justify="left").pack(anchor="w", pady=(2, 0))
        self._busy = {"dim": dim, "card": card, "canvas": canvas, "angle": 0, "shown": time.perf_counter()}
        try:
            dim.attributes("-alpha", 0)
            dim.attributes("-topmost", True)
            card.attributes("-alpha", 0)
            card.attributes("-topmost", True)
        except tk.TclError:
            pass
        self._place_busy()
        dim.deiconify()
        card.deiconify()
        self._busy_motion.play(dim, 0, 0.55, 180)
        self._card_motion.play(card, 0, 1, 200)
        self._spin(token)

    def _place_busy(self) -> None:
        if not self._busy:
            return
        box = self._box(self)
        if box is None:
            return
        x, y, width, height = box
        dim = self._busy["dim"]
        card = self._busy["card"]
        try:
            dim.geometry(f"{width}x{height}+{x}+{y}")
            card.update_idletasks()
            cw = max(card.winfo_reqwidth(), 280)
            ch = max(card.winfo_reqheight(), 78)
            card.geometry(f"{cw}x{ch}+{x + (width - cw) // 2}+{y + (height - ch) // 2}")
            card.lift()
        except tk.TclError:
            pass

    def _spin(self, token: int) -> None:
        if token != self._busy_token or not self._busy:
            return
        canvas = self._busy["canvas"]
        try:
            if not canvas.winfo_exists():
                return
        except tk.TclError:
            return
        angle = (self._busy["angle"] + 8) % 360
        self._busy["angle"] = angle
        canvas.delete("all")
        canvas.create_oval(5, 5, 39, 39, outline=LINE, width=3)
        canvas.create_arc(5, 5, 39, 39, start=angle, extent=108, style=tk.ARC, outline=ACCENT, width=3)
        self._place_busy()
        canvas.after(16, lambda: self._spin(token))

    def _hide_busy(self, then=None, hold: int = 480) -> None:
        if not self._busy:
            if then:
                then()
            return
        elapsed = (time.perf_counter() - self._busy["shown"]) * 1000
        wait = max(0, int(hold - elapsed))
        token = self._busy_token

        def fade() -> None:
            if token != self._busy_token or not self._busy:
                return
            dim = self._busy["dim"]
            card = self._busy["card"]

            def finish() -> None:
                if token != self._busy_token:
                    return
                self._clear_busy()
                if then:
                    then()

            try:
                dim_alpha = float(dim.attributes("-alpha"))
                card_alpha = float(card.attributes("-alpha"))
            except tk.TclError:
                finish()
                return
            self._busy_motion.play(dim, dim_alpha, 0, 180)
            self._card_motion.play(card, card_alpha, 0, 160, on_done=finish)

        self.after(wait, fade)

    def _clear_busy(self) -> None:
        self._busy_token += 1
        self._busy_motion.stop()
        self._card_motion.stop()
        busy = self._busy
        self._busy = None
        if not busy:
            return
        for window in (busy["card"], busy["dim"]):
            try:
                window.destroy()
            except tk.TclError:
                pass

    def _close(self) -> None:
        self._busy_token += 1
        self._drop_veil()
        self._clear_busy()
        self._save_lang()
        self.destroy()


def main() -> None:
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("ClickerHeroes.Editor")
    except Exception:
        pass
    app = Editor()
    app.mainloop()


if __name__ == "__main__":
    main()
