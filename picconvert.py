# -*- coding: utf-8 -*-
"""
图片格式批量转换工具
- 支持常见图片格式互转：PNG / JPG / WEBP / BMP / TIFF / GIF
- 支持 PDF 按页导出为图片（可调清晰度倍率）
- 后台线程转换，界面不卡死，带进度条与日志
"""

import os
import sys
import io
import base64
import queue
import threading
import traceback
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    from PIL import Image
except ImportError:
    Image = None

try:
    import pymupdf  # PyMuPDF 2.x
except ImportError:
    try:
        import fitz as pymupdf  # PyMuPDF 1.x 兼容
    except ImportError:
        pymupdf = None

APP_TITLE = "PicConvert · 图片格式批量转换工具"

# 窗口/任务栏图标（白底版 64px PNG，内嵌避免 exe 依赖外部文件）
ICON_B64 = (
    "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"
)
IMG_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff", ".gif"}
PDF_EXTS = {".pdf"}


FORMATS = ["JPG", "PNG", "WEBP", "BMP", "TIFF", "GIF"]
# 各格式支持的保存参数
PIL_FORMAT_MAP = {
    "PNG": "PNG",
    "JPG": "JPEG",
    "WEBP": "WEBP",
    "BMP": "BMP",
    "TIFF": "TIFF",
    "GIF": "GIF",
}


def resource_ok():
    missing = []
    if Image is None:
        missing.append("Pillow")
    if pymupdf is None:
        missing.append("PyMuPDF")
    return missing


class App(tk.Tk):
    # 视觉主题
    BG = "#F2F5F9"        # 窗口底色
    CARD = "#FFFFFF"      # 卡片底色
    BORDER = "#DDE4EC"    # 卡片描边
    PRIMARY = "#2563C9"   # 主色
    PRIMARY_DK = "#1B4A9C"
    TEXT = "#1F2937"
    MUTED = "#6B7280"

    QUALITY_MAP = {"高画质": 92, "标准": 80, "更小文件": 62}
    ZOOM_MAP = {"标准": 1.5, "高清": 2.0, "超清": 3.0, "原图大小": 1.0}

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("940x720")
        self.minsize(820, 640)
        self.configure(bg=self.BG)
        # 窗口/任务栏图标：--icon 只改 exe 文件图标，运行中的窗口默认
        # 显示 Tk 羽毛图标，必须用 iconphoto 显式设置
        try:
            self._win_icon = tk.PhotoImage(data=ICON_B64)
            self.iconphoto(True, self._win_icon)
        except tk.TclError:
            pass  # 图标加载失败不影响功能

        self.files = []          # 待转换文件列表
        self.converting = False  # 转换中标志
        self.cancel_flag = False
        # 后台线程只往队列投递 UI 更新，主线程统一处理（tkinter 非线程安全）
        self.ui_queue = queue.Queue()
        self.after(50, self._poll_queue)

        self._setup_style()
        self._build_ui()

    # ---------------- 主题 ----------------
    def _setup_style(self):
        self.font = ("Microsoft YaHei UI", 10)
        self.font_small = ("Microsoft YaHei UI", 9)
        self.font_bold = ("Microsoft YaHei UI", 10, "bold")

        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(".", font=self.font, background=self.BG, foreground=self.TEXT)
        style.configure("Card.TFrame", background=self.CARD)
        style.configure("Card.TLabel", background=self.CARD, foreground=self.TEXT)
        style.configure("CardTitle.TLabel", background=self.CARD,
                        foreground=self.TEXT, font=self.font_bold)
        style.configure("CardSub.TLabel", background=self.CARD,
                        foreground=self.MUTED, font=self.font_small)

        # 普通按钮
        style.configure("TButton", font=self.font, padding=(12, 5),
                        background="#FFFFFF", foreground=self.TEXT,
                        bordercolor=self.BORDER, lightcolor="#FFFFFF",
                        darkcolor="#FFFFFF", relief="flat")
        style.map("TButton",
                  background=[("active", "#EDF2F9"), ("pressed", "#E2E9F2")],
                  bordercolor=[("active", self.PRIMARY)])

        # 主操作按钮（蓝底白字）
        style.configure("Accent.TButton", font=self.font_bold, padding=(22, 6),
                        background=self.PRIMARY, foreground="#FFFFFF",
                        bordercolor=self.PRIMARY, lightcolor=self.PRIMARY,
                        darkcolor=self.PRIMARY, relief="flat")
        style.map("Accent.TButton",
                  background=[("active", self.PRIMARY_DK),
                              ("pressed", self.PRIMARY_DK),
                              ("disabled", "#9DB4D8")],
                  foreground=[("disabled", "#F0F3F8")])

        # 次强调按钮（浅蓝底蓝字）：用于"打开输出目录"等辅助操作
        style.configure("Info.TButton", font=self.font, padding=(14, 5),
                        background="#E8F0FE", foreground=self.PRIMARY,
                        bordercolor="#B9CFEE", lightcolor="#E8F0FE",
                        darkcolor="#E8F0FE", relief="flat")
        style.map("Info.TButton",
                  background=[("active", "#D6E4FA"), ("pressed", "#C4D9F6")],
                  bordercolor=[("active", self.PRIMARY)])

        # 行内紧凑次强调按钮：与输入框等高（用于"浏览…"）
        style.configure("Inline.TButton", font=self.font_small, padding=(10, 3),
                        background="#E8F0FE", foreground=self.PRIMARY,
                        bordercolor="#B9CFEE", lightcolor="#E8F0FE",
                        darkcolor="#E8F0FE", relief="flat")
        style.map("Inline.TButton",
                  background=[("active", "#D6E4FA"), ("pressed", "#C4D9F6")],
                  bordercolor=[("active", self.PRIMARY)])

        # 去掉按钮获得焦点后的虚线框（clam 主题的 Button.focus 元素）
        flat_layout = [("Button.border", {"sticky": "nswe", "border": 1,
                        "children": [("Button.padding", {"sticky": "nswe",
                        "children": [("Button.label", {"sticky": "nswe"})]})]})]
        style.layout("TButton", flat_layout)
        style.layout("Accent.TButton", flat_layout)
        style.layout("Info.TButton", flat_layout)
        style.layout("Inline.TButton", flat_layout)

        # 进度条：与按钮行同高度的柔和样式
        style.configure("Accent.Horizontal.TProgressbar",
                        troughcolor="#E8EDF4", background=self.PRIMARY,
                        bordercolor="#E8EDF4", lightcolor=self.PRIMARY,
                        darkcolor=self.PRIMARY, thickness=20)

        # 输入类
        style.configure("TCombobox", fieldbackground="#FFFFFF",
                        background="#FFFFFF", bordercolor=self.BORDER,
                        lightcolor="#FFFFFF", darkcolor="#FFFFFF",
                        arrowcolor=self.TEXT, padding=3,
                        # 框内选中文字配色：浅蓝底深字（ttk 走 style，不走 option_add）
                        selectbackground="#DCE7F8", selectforeground=self.TEXT)
        style.map("TCombobox",
                  bordercolor=[("focus", self.PRIMARY)],
                  fieldbackground=[("readonly", "#FFFFFF"), ("focus", "#FFFFFF"),
                                   ("!readonly", "#FFFFFF")],
                  selectbackground=[("readonly", "#DCE7F8"), ("focus", "#DCE7F8"),
                                    ("active", "#DCE7F8")],
                  selectforeground=[("readonly", self.TEXT), ("focus", self.TEXT),
                                    ("active", self.TEXT)])
        # 下拉列表配色
        self.option_add("*TCombobox*Listbox.background", "#FFFFFF")
        self.option_add("*TCombobox*Listbox.foreground", self.TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", "#DCE7F8")
        self.option_add("*TCombobox*Listbox.selectForeground", self.TEXT)
        # 鼠标悬停下拉选项时的高亮色（Listbox 的 active 项跟随鼠标）
        self.option_add("*TCombobox*Listbox.activeBackground", "#DCE7F8")
        self.option_add("*TCombobox*Listbox.activeForeground", self.TEXT)
        self.option_add("*TCombobox*Listbox.activeStyle", "none")
        # 注意：不要对下拉框本体 option_add selectBackground/Foreground——
        # Windows clam 主题下选中渲染不可控（实测 style/option_add 均被无视，
        # 会画成系统深蓝）。因此选定/点击后直接清除选中态：
        # 选定/点击后立即清除选中（不留全选高亮）。注意：立即清在 readonly
        # 状态会导致字段停止重绘显示空白，但本程序下拉框是 normal 状态
        # （普通 entry 渲染路径），实测无此问题；延迟清除反而会闪一下
        def _clear_sel(e):
            e.widget.selection_clear()
        self.bind_class("TCombobox", "<<ComboboxSelected>>", _clear_sel)
        self.bind_class("TCombobox", "<ButtonRelease-1>", _clear_sel)
        self.bind_class("TCombobox", "<FocusIn>", _clear_sel)
        style.configure("TEntry", fieldbackground="#FFFFFF",
                        bordercolor=self.BORDER, lightcolor="#FFFFFF",
                        darkcolor="#FFFFFF", padding=3)
        style.map("TEntry", bordercolor=[("focus", self.PRIMARY)])
        style.configure("TCheckbutton", background=self.CARD, font=self.font)
        style.map("TCheckbutton", background=[("active", self.CARD)])
        style.configure("Card.TCheckbutton", background=self.CARD, font=self.font)
        style.map("Card.TCheckbutton", background=[("active", self.CARD)])

        # 文件列表
        style.configure("Treeview", background="#FFFFFF", fieldbackground="#FFFFFF",
                        foreground=self.TEXT, rowheight=26,
                        bordercolor=self.BORDER, font=self.font_small)
        # 表头：白底无边框，与数据行融为一体（relief="flat" 时不绘制
        # 边框；raised 会画出四边框显得割裂）
        style.configure("Treeview.Heading", background="#FFFFFF",
                        foreground=self.MUTED, font=self.font_small,
                        bordercolor="#FFFFFF", relief="flat",
                        borderwidth=0, padding=(4, 3))
        style.map("Treeview",
                  background=[("selected", "#DCE7F8")],
                  foreground=[("selected", self.TEXT)])
        style.configure("Vertical.TScrollbar", background="#D7DFE9",
                        troughcolor=self.CARD, bordercolor=self.CARD,
                        arrowcolor=self.MUTED)

    # 格式徽标颜色（侧边栏小色块，参考常见 PDF 工具的文件类型图标）
    
    BADGE_COLORS = {
        "JPG": "#2563C9", "PNG": "#0E8A72", "WEBP": "#7A4FC9",
        "BMP": "#64748B", "TIFF": "#B45309", "GIF": "#C2410C",
    }

    def _make_icon(self, kind):
        """用 PIL 画 18x18 小图标，转成 PhotoImage（失败返回 None）。"""
        if Image is None:
            return None
        try:
            from PIL import ImageDraw
            img = Image.new("RGBA", (18, 18), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            if kind == "plus":      # 绿色加号：添加
                d.rectangle((7, 3, 11, 15), fill="#1FA463")
                d.rectangle((3, 7, 15, 11), fill="#1FA463")
            elif kind == "folder":  # 橙色文件夹
                d.rounded_rectangle((1, 3, 8, 6), radius=1, fill="#F0A02F")
                d.rounded_rectangle((1, 5, 17, 14), radius=2, fill="#F0A02F")
                d.rectangle((3, 8, 15, 9), fill="#FFD08A")
            elif kind == "minus":   # 红色减号：移除
                d.rectangle((3, 8, 15, 10), fill="#D64545")
            elif kind == "broom":   # 灰色叉：清空
                d.line((4, 4, 14, 14), fill="#8A94A6", width=3)
                d.line((14, 4, 4, 14), fill="#8A94A6", width=3)
            buf = io.BytesIO()
            img.save(buf, "PNG")
            return tk.PhotoImage(data=base64.b64encode(buf.getvalue()).decode())
        except Exception:
            return None

    def _setup_combo(self, cb):
        """下拉框统一处理：禁键入 + 悬停高亮 + 选中态清除。

        不用 readonly——Windows clam 主题下 readonly 的选中渲染有 bug
        （深蓝色块不可配色、清选中会导致字段停止重绘显示空白，均实测踩坑）。
        normal 状态走普通 entry 渲染路径，完全无此问题。
        """
        cb.configure(cursor="arrow", takefocus=False)  # 不变成 I 型指针、Tab 不驻留
        # ttk.Combobox 不支持 insertwidth 等选项（实测），只能移走焦点消除
        # 框内插入符：松开鼠标瞬间移走（仅按住期间会短暂显示）；
        # 点箭头打开下拉时例外——等列表关闭（Unmap）再移走，否则会弄关列表
        state = {"arrow": False}
        def _press(e):
            state["arrow"] = e.x >= cb.winfo_width() - 18
        def _release(e):
            if not state["arrow"]:
                self.focus_set()
        cb.bind("<Button-1>", _press, add="+")
        cb.bind("<ButtonRelease-1>", _release, add="+")
        cb.bind("<Key>", lambda e: "break")       # 吞掉按键，禁止键入/删除
        self._hook_combo_hover(cb)

    def _hook_combo_hover(self, cb):
        """下拉打开后给 popdown 的 Listbox 绑 <Motion>，让选中色跟随鼠标。"""
        def _bind_popdown(event=None):
            self.after(40, lambda: self._bind_list_motion(cb))
        cb.bind("<Button-1>", _bind_popdown, add="+")

    def _bind_list_motion(self, cb):
        try:
            pd = self.tk.eval("ttk::combobox::PopdownWindow %s" % cb._w)
        except tk.TclError:
            return
        p = pd + ".f.l"
        if getattr(cb, "_hover_bound", False):
            return
        cb._hover_bound = True

        def on_motion(x, y):
            try:
                self.tk.call(p, "selection", "clear", 0, "end")
                self.tk.call(p, "selection", "set", "@%s,%s" % (x, y))
            except tk.TclError:
                pass

        cmd = self.register(on_motion)
        self.tk.call("bind", p, "<Motion>", cmd + " %x %y")
        # 下拉关闭后把焦点移回主窗口，消除框内插入符。
        # 注意：bind 的单命令脚本会被 Tk 自动追加事件参数，所以包装成
        # 可变参数函数，并 after_idle 等下拉机制自身的焦点恢复完成后再移走
        self.tk.call("bind", pd, "<Unmap>",
                     self.register(lambda *args: self.after_idle(self.focus_set)))

    # ---------------- UI ----------------
    def _build_ui(self):
        body = tk.Frame(self, bg=self.BG)
        body.pack(fill="both", expand=True)

        # ===== 左侧：转换功能列表 =====
        side = tk.Frame(body, bg=self.CARD, width=190,
                        highlightbackground=self.BORDER, highlightthickness=1)
        side.pack(side="left", fill="y", padx=(12, 8), pady=10)
        side.pack_propagate(False)

        # 侧边栏头部：主色横条，白字标题
        head = tk.Frame(side, bg=self.PRIMARY)
        head.pack(fill="x")
        tk.Label(head, text="转换格式", bg=self.PRIMARY, fg="#FFFFFF",
                 font=self.font_bold).pack(fill="x", padx=14, pady=10,
                                           anchor="w")

        self._fmt_items = {}
        self._fmt_selected = None
        for fmt in FORMATS:
            item = tk.Frame(side, bg=self.CARD, cursor="hand2")
            item.pack(fill="x", pady=1)
            # 左侧选中指示条（4px，选中时变主色）
            ind = tk.Frame(item, width=4, bg=self.CARD)
            ind.pack(side="left", fill="y")
            icon = self._file_icon_canvas(item, fmt)
            icon.pack(side="left", padx=(5, 9), pady=6)
            name = tk.Label(item, text=f"转为 {fmt}", bg=self.CARD, fg=self.TEXT,
                            font=self.font, cursor="hand2")
            name.pack(side="left")
            for w in (item, icon, name):
                w.bind("<Button-1>", lambda e, f=fmt: self._select_format(f))
                w.bind("<Enter>", lambda e, f=fmt: self._fmt_hover(f, True))
                w.bind("<Leave>", lambda e, f=fmt: self._fmt_hover(f, False))
            self._fmt_items[fmt] = (item, name, icon, ind)

        self.fmt_var = tk.StringVar(value="JPG")
        self._select_format("JPG")

        # 格式列表结束：分隔横线区分区域
        tk.Frame(side, bg=self.BORDER, height=1).pack(
            fill="x", padx=10, pady=(14, 0))

        mid = tk.Frame(side, bg=self.CARD)
        mid.pack(fill="both", expand=True)

        # 侧边栏底部：小提示卡
        bottom = tk.Frame(side, bg=self.CARD)
        bottom.pack(side="bottom", fill="x")
        tip = tk.Frame(bottom, bg="#F3F7FC",
                       highlightbackground=self.BORDER, highlightthickness=1)
        tip.pack(fill="x", padx=10, pady=(6, 12))
        tk.Label(tip, text="功能介绍", bg="#F3F7FC", fg=self.PRIMARY,
                 font=self.font_bold).pack(fill="x", padx=10, pady=(8, 2),
                                           anchor="w")
        tk.Label(tip, text="支持 PNG / JPG / WEBP / BMP / TIFF / GIF 常见图片格式互转，PDF 可按页导出为图片；支持批量处理。",
                 bg="#F3F7FC", fg=self.MUTED, font=self.font_small,
                 wraplength=148, justify="left").pack(fill="x", padx=10,
                                                      pady=(0, 8), anchor="w")

        # ===== 右侧：主区域 =====
        main = tk.Frame(body, bg=self.CARD,
                        highlightthickness=0)  # 去掉外围细边框
        main.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=10)

        # 工具栏
        bar = ttk.Frame(main, style="Card.TFrame")
        bar.pack(fill="x", padx=12, pady=(10, 6))
        self._icons = {k: self._make_icon(k)
                       for k in ("plus", "folder", "minus", "broom")}
        self._icon_refs = list(self._icons.values())  # 防 GC
        b1 = ttk.Button(bar, text="添加文件…", command=self.add_files,
                        image=self._icons["plus"], compound="left")
        b1.pack(side="left", padx=(0, 6))
        b2 = ttk.Button(bar, text="添加文件夹…", command=self.add_folder,
                        image=self._icons["folder"], compound="left")
        b2.pack(side="left", padx=6)
        b3 = ttk.Button(bar, text="移除选中", command=self.remove_selected,
                        image=self._icons["minus"], compound="left")
        b3.pack(side="left", padx=6)
        b4 = ttk.Button(bar, text="清空列表", command=self.clear_list,
                        image=self._icons["broom"], compound="left")
        b4.pack(side="left", padx=6)
        self.count_label = ttk.Label(bar, text="共 0 个文件", style="CardSub.TLabel")
        self.count_label.pack(side="right")

        # 文件表格：名称 / 类型 / 大小 / 页数 / 路径
        table_wrap = tk.Frame(main, bg=self.CARD)
        table_wrap.pack(fill="both", expand=True, padx=12)
        cols = ("name", "type", "size", "pages", "path")
        self.tree = ttk.Treeview(table_wrap, columns=cols, show="headings",
                                 height=9, takefocus=False)
        for cid, text, width, stretch in (
                ("name", "名称", 170, True), ("type", "类型", 60, False),
                ("size", "大小", 80, False), ("pages", "页数", 50, False),
                ("path", "路径", 240, True)):
            # 表头与数据一样左对齐（默认居中，会显得上下错位）
            self.tree.heading(cid, text=text, anchor="w")
            self.tree.column(cid, width=width, stretch=stretch)
        self.tree.tag_configure("odd", background="#F7F9FC")
        vsb = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="left", fill="y")

        # 转换进度行：平时隐藏，转换时插到文件列表末尾显示（百分比放右侧）
        self.progress_row = tk.Frame(main, bg=self.CARD)
        self.pct_label = ttk.Label(self.progress_row, text="", style="Card.TLabel",
                                   width=5, anchor="e")
        self.pct_label.pack(side="right", padx=(4, 0))
        self.progress = ttk.Progressbar(self.progress_row, mode="determinate",
                                        style="Accent.Horizontal.TProgressbar")
        self.progress.pack(side="left", fill="x", expand=True)

        # 转换设置
        sep = tk.Frame(main, bg=self.BORDER, height=1)
        self._sep = sep  # start() 用 before=sep 把进度行插到它上面
        sep.pack(fill="x", padx=12, pady=(10, 4))
        row1 = ttk.Frame(main, style="Card.TFrame")
        row1.pack(fill="x", padx=12, pady=5)
        ttk.Label(row1, text="输出目录：", style="Card.TLabel").pack(side="left")
        self.out_var = tk.StringVar(value="")
        ttk.Entry(row1, textvariable=self.out_var).pack(side="left", fill="x",
                                                        expand=True, padx=(2, 6))
        ttk.Button(row1, text="浏览…", style="Inline.TButton",
                   command=self.choose_outdir).pack(side="left")
        ttk.Label(row1, text="留空 = 源文件旁 converted 文件夹",
                  style="CardSub.TLabel").pack(side="left", padx=8)

        row2 = ttk.Frame(main, style="Card.TFrame")
        row2.pack(fill="x", padx=12, pady=5)
        ttk.Label(row2, text="画质（JPG/WEBP 用）：", style="Card.TLabel").pack(side="left")
        self.quality_var = tk.StringVar(value="高画质")
        self.combos = []
        c1 = ttk.Combobox(row2, textvariable=self.quality_var, width=10,
                          values=["高画质", "标准", "更小文件"])
        c1.pack(side="left", padx=(2, 18))
        self.combos.append(c1)

        ttk.Label(row2, text="PDF 转图片清晰度：", style="Card.TLabel").pack(side="left")
        self.zoom_var = tk.StringVar(value="高清")
        c2 = ttk.Combobox(row2, textvariable=self.zoom_var, width=10,
                          values=["标准", "高清", "超清", "原图大小"])
        c2.pack(side="left", padx=2)
        self.combos.append(c2)

        ttk.Label(row2, text="PDF 导出：", style="Card.TLabel").pack(side="left", padx=(18, 0))
        self.pdf_range_var = tk.StringVar(value="每一页都导出")
        c3 = ttk.Combobox(row2, textvariable=self.pdf_range_var, width=14,
                          values=["每一页都导出", "只导出第 1 页"])
        c3.pack(side="left", padx=2)
        self.combos.append(c3)
        for c in self.combos:
            self._setup_combo(c)

        self.overwrite_var = tk.BooleanVar(value=False)
        # 经典 tk.Checkbutton：勾选框是原生小方框，避免 clam 主题的怪异指示符
        cb = tk.Checkbutton(main, text="覆盖同名文件（不勾选则自动改名保存）",
                            variable=self.overwrite_var,
                            bg=self.CARD, fg=self.TEXT,
                            activebackground=self.CARD, activeforeground=self.TEXT,
                            selectcolor="#FFFFFF", highlightthickness=0,
                            bd=0, font=self.font, takefocus=False,
                            cursor="hand2")
        # 不用 fill="x"：填充整行会让 Checkbutton 内部文字居中漂移
        cb.pack(anchor="w", padx=12, pady=(6, 8))

        # 开始转换
        run = ttk.Frame(main, style="Card.TFrame")
        run.pack(fill="x", padx=12, pady=(2, 6))
        self.start_btn = ttk.Button(run, text="开始转换", style="Accent.TButton",
                                    command=self.start)
        self.start_btn.pack(side="left")
        self.stop_btn = ttk.Button(run, text="取消", command=self.cancel,
                                   state="disabled")
        self.stop_btn.pack(side="left", padx=8)
        self.open_btn = ttk.Button(run, text="打开输出目录", style="Info.TButton",
                                   command=self.open_outdir)
        self.open_btn.pack(side="left", padx=2)

        # 日志
        # highlightcolor 决定聚焦时的边框色：不设会默认变黑线，这里设为
        # 与平时一致的浅灰，点击日志框不会再出现黑框
        self.log_text = tk.Text(main, height=6, state="disabled", wrap="none",
                                bg="#FAFBFD", fg=self.TEXT, relief="flat",
                                font=("Microsoft YaHei UI", 9),
                                highlightbackground=self.BORDER,
                                highlightcolor=self.BORDER,
                                highlightthickness=1)
        self.log_text.tag_configure("ok", foreground="#14704B")
        self.log_text.tag_configure("err", foreground="#B4232A")
        self.log_text.tag_configure("dim", foreground=self.MUTED)
        self.log_text.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # 底部页脚：文字署名（侧边栏已有大 logo，页脚不再重复放图）
        footer = tk.Frame(self, bg=self.BG)
        footer.pack(fill="x", padx=14, pady=(0, 8))
        sign = tk.Frame(footer, bg=self.BG)
        sign.pack(side="right")
        tk.Label(sign, text="by 安徽公司信息部", bg=self.BG,
                 fg=self.MUTED, font=self.font_small).pack(side="left")

    def _lighten(self, hex_color, f):
        """颜色向白色混合 f 比例，返回 hex。"""
        r = int(hex_color[1:3], 16); g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)
        r = round(r + (255 - r) * f); g = round(g + (255 - g) * f)
        b = round(b + (255 - b) * f)
        return f"#{r:02X}{g:02X}{b:02X}"

    def _file_icon_canvas(self, parent, fmt):
        """文件形状小图标：带折角的纸张 + 格式缩写（参照常见 PDF 工具）。"""
        color = self.BADGE_COLORS[fmt]
        light = self._lighten(color, 0.45)
        c = tk.Canvas(parent, width=24, height=27, bg=parent["bg"],
                      highlightthickness=0)
        # 纸张主体（右上折角）
        c.create_polygon(3, 2, 14, 2, 21, 9, 21, 25, 3, 25,
                         fill=color, outline="")
        # 折角
        c.create_polygon(14, 2, 21, 9, 14, 9, fill=light, outline="")
        # 格式缩写
        c.create_text(12, 17, text=fmt, fill="#FFFFFF",
                      font=("Segoe UI", 6, "bold"))
        return c

    def _fmt_bg(self, fmt, hovered):
        if fmt == self._fmt_selected:
            return "#E8F0FE"          # 选中：浅蓝底
        return "#F1F5FB" if hovered else self.CARD  # 悬停：浅灰底

    def _fmt_hover(self, fmt, on):
        """侧边栏悬停效果（未选中项浅灰底，选中项保持浅蓝底）。"""
        if fmt not in self._fmt_items:
            return
        bg = self._fmt_bg(fmt, on)
        item, name, icon, ind = self._fmt_items[fmt]
        item.config(bg=bg)
        name.config(bg=bg)
        icon.config(bg=bg)
        ind.config(bg=self.PRIMARY if fmt == self._fmt_selected else bg)

    def _select_format(self, fmt):
        """侧边栏选中目标格式：高亮该项 + 左侧主色指示条，其余恢复。"""
        self.fmt_var.set(fmt)
        self._fmt_selected = fmt
        for f, (item, name, icon, ind) in self._fmt_items.items():
            sel = (f == fmt)
            bg = "#E8F0FE" if sel else self.CARD
            item.config(bg=bg)
            name.config(bg=bg, fg=self.PRIMARY if sel else self.TEXT,
                        font=self.font_bold if sel else self.font)
            icon.config(bg=bg)
            ind.config(bg=self.PRIMARY if sel else bg)

    # ---------------- 列表操作 ----------------
    def add_files(self):
        types = [
            ("图片和 PDF", "*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff *.gif *.pdf"),
            ("图片", "*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff *.gif"),
            ("PDF", "*.pdf"),
            ("所有文件", "*.*"),
        ]
        paths = filedialog.askopenfilenames(title="选择文件", filetypes=types)
        self._add_paths(paths)

    def add_folder(self):
        d = filedialog.askdirectory(title="选择文件夹（含子文件夹）")
        if not d:
            return
        found = []
        for root, _dirs, files in os.walk(d):
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in IMG_EXTS or ext in PDF_EXTS:
                    found.append(os.path.join(root, f))
        self._add_paths(found)

    def _pdf_pages(self, path):
        """读取 PDF 页数（失败返回空串）。"""
        if pymupdf is None:
            return ""
        try:
            doc = pymupdf.open(path)
            n = doc.page_count
            doc.close()
            return str(n)
        except Exception:
            return ""

    def _add_paths(self, paths):
        added = 0
        existing = set(self.files)
        for p in paths:
            p = os.path.normpath(os.path.abspath(p))
            if p in existing:
                continue
            self.files.append(p)
            existing.add(p)
            ext = os.path.splitext(p)[1].lower()
            ftype = "JPG" if ext in (".jpg", ".jpeg") else ext.lstrip(".").upper()
            try:
                size = os.path.getsize(p)
                size_text = (f"{size/1e6:.1f} MB" if size >= 1e6
                             else f"{size/1e3:.0f} KB")
            except OSError:
                size_text = ""
            pages = self._pdf_pages(p) if ext in PDF_EXTS else ""
            tag = ("odd",) if len(self.files) % 2 == 0 else ()
            self.tree.insert("", "end", tags=tag, values=(
                os.path.basename(p), ftype, size_text, pages, p))
            added += 1
        self._update_count()
        self.log(f"已添加 {added} 个文件")

    def remove_selected(self):
        for item in self.tree.selection():
            path = self.tree.item(item, "values")[4]
            if path in self.files:
                self.files.remove(path)
            self.tree.delete(item)
        self._update_count()

    def clear_list(self):
        self.files.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._update_count()

    def _update_count(self):
        self.count_label.config(text=f"共 {len(self.files)} 个文件")

    # ---------------- 输出目录 ----------------
    def choose_outdir(self):
        d = filedialog.askdirectory(title="选择输出目录")
        if d:
            self.out_var.set(os.path.normpath(d))

    def open_outdir(self):
        d = self.out_var.get().strip()
        if not d and self.files:
            # 留空时默认存源文件旁 converted 文件夹，取第一个源文件的
            d = os.path.join(os.path.dirname(self.files[0]), "converted")
        if d and os.path.isdir(d):
            os.startfile(d)
        else:
            messagebox.showinfo(APP_TITLE, "输出目录尚未生成，先转换一次即可。")

    # ---------------- 转换 ----------------
    def start(self):
        if self.converting:
            return
        missing = resource_ok()
        if missing:
            messagebox.showerror(APP_TITLE,
                "缺少依赖库：%s\n请先安装：pip install %s" % (
                    "、".join(missing), " ".join(m.lower() for m in missing)))
            return
        if not self.files:
            messagebox.showwarning(APP_TITLE, "请先添加要转换的文件。")
            return
        self.converting = True
        self.cancel_flag = False
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.progress.config(value=0)
        self.pct_label.config(text="0%")
        # 进度行出现在文件列表末尾（分隔线上方）
        self.progress_row.pack(fill="x", padx=12, pady=(6, 0), before=self._sep)
        # 关键：tkinter 变量只能在主线程读，先取值再传给后台线程
        settings = {
            "fmt": self.fmt_var.get(),
            "quality": self.QUALITY_MAP[self.quality_var.get()],
            "zoom": self.ZOOM_MAP[self.zoom_var.get()],
            "overwrite": self.overwrite_var.get(),
            "pdf_each": self.pdf_range_var.get() == "每一页都导出",
            "out_dir": self.out_var.get().strip() or None,
            "files": list(self.files),
        }
        threading.Thread(target=self._convert_worker, args=(settings,),
                         daemon=True).start()

    def cancel(self):
        self.cancel_flag = True
        self.log("已请求取消，等待当前文件处理完成…")

    def _convert_worker(self, settings):
        try:
            fmt = settings["fmt"]
            quality = settings["quality"]
            zoom = settings["zoom"]
            overwrite = settings["overwrite"]
            pdf_each = settings["pdf_each"]
            out_dir = settings["out_dir"]

            total = len(settings["files"])
            ok = fail = skip = 0
            for i, path in enumerate(settings["files"], 1):
                if self.cancel_flag:
                    self.log("已取消。")
                    break
                try:
                    n = self._convert_one(path, fmt, quality, zoom,
                                          overwrite, pdf_each, out_dir)
                    if n == 0:
                        skip += 1
                        self.log(f"[跳过] {path}（类型不支持或无输出）")
                    else:
                        ok += 1
                        self.log(f"[完成] {os.path.basename(path)} → 导出 {n} 个文件")
                except Exception as e:
                    fail += 1
                    self.log(f"[失败] {os.path.basename(path)}：{e}")
                self._set_progress(i * 100 // total, f"{i * 100 // total}%")

            self.log(f"—— 结束：成功 {ok}，失败 {fail}，跳过 {skip} ——")
        except Exception:
            self.log("发生未预期的错误：\n" + traceback.format_exc())
        finally:
            self.converting = False
            self.ui_queue.put(("done",))

    def _poll_queue(self):
        """主线程轮询队列，应用后台线程的 UI 更新。"""
        try:
            while True:
                item = self.ui_queue.get_nowait()
                kind = item[0]
                if kind == "log":
                    self._append_log(item[1])
                elif kind == "progress":
                    self.progress.config(value=item[1])
                    self.pct_label.config(text=item[2])
                elif kind == "done":
                    self.start_btn.config(state="normal")
                    self.stop_btn.config(state="disabled")
                    self.progress.config(value=0)
                    self.pct_label.config(text="")
                    self.progress_row.pack_forget()  # 结束后隐藏进度行
        except queue.Empty:
            pass
        self.after(50, self._poll_queue)

    def _set_progress(self, val, text):
        self.ui_queue.put(("progress", val, text))

    def _out_dir_for(self, src, out_dir):
        if out_dir:
            return out_dir
        return os.path.join(os.path.dirname(src), "converted")

    def _unique_path(self, directory, stem, ext, overwrite):
        """overwrite=False 时自动加序号，避免覆盖。"""
        path = os.path.join(directory, f"{stem}.{ext}")
        if overwrite or not os.path.exists(path):
            return path
        i = 1
        while True:
            path = os.path.join(directory, f"{stem}_{i}.{ext}")
            if not os.path.exists(path):
                return path
            i += 1

    def _convert_one(self, path, fmt, quality, zoom, overwrite, pdf_each, out_dir):
        """转换单个文件，返回导出的文件数（0 表示不支持的类型）。"""
        ext = os.path.splitext(path)[1].lower()
        directory = self._out_dir_for(path, out_dir)
        stem = os.path.splitext(os.path.basename(path))[0]
        os.makedirs(directory, exist_ok=True)

        if ext in PDF_EXTS:
            return self._convert_pdf(path, directory, stem, fmt, zoom,
                                     overwrite, pdf_each)
        if ext in IMG_EXTS:
            self._convert_image(path, directory, stem, fmt, quality, overwrite)
            return 1
        return 0

    def _convert_image(self, path, directory, stem, fmt, quality, overwrite):
        pil_fmt = PIL_FORMAT_MAP[fmt]
        with Image.open(path) as im:
            # JPEG/BMP/GIF 不支持透明通道，铺白底
            if fmt in ("JPG", "BMP", "GIF") and im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                bg = Image.new("RGB", im.size, (255, 255, 255))
                bg.paste(im, mask=im.split()[-1])
                im = bg
            elif fmt == "GIF" and im.mode != "P":
                im = im.convert("P", palette=Image.ADAPTIVE)
            else:
                im = im.copy()

            kwargs = {}
            if fmt in ("JPG", "WEBP"):
                kwargs["quality"] = quality
            if fmt == "PNG":
                kwargs["optimize"] = True

            out = self._unique_path(directory, stem, fmt.lower(), overwrite)
            im.save(out, pil_fmt, **kwargs)

    def _convert_pdf(self, path, directory, stem, fmt, zoom, overwrite, pdf_each):
        pil_fmt = PIL_FORMAT_MAP[fmt]
        count = 0
        doc = pymupdf.open(path)
        try:
            pages = range(doc.page_count) if pdf_each else [0]
            for idx in pages:
                page = doc[idx]
                pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                name = f"{stem}_p{idx + 1}" if pdf_each else stem
                kwargs = {}
                if fmt in ("JPG", "WEBP"):
                    kwargs["quality"] = 90
                out = self._unique_path(directory, name, fmt.lower(), overwrite)
                img.save(out, pil_fmt, **kwargs)
                count += 1
        finally:
            doc.close()
        return count

    # ---------------- 日志 ----------------
    def log(self, msg):
        """线程安全：仅投递到队列，由主线程 _poll_queue 写入。"""
        self.ui_queue.put(("log", msg))

    def _append_log(self, msg):
        if msg.startswith("[完成]"):
            tag = "ok"
        elif msg.startswith("[失败]"):
            tag = "err"
        elif msg.startswith("[跳过]") or msg.startswith("——"):
            tag = "dim"
        else:
            tag = None
        self.log_text.config(state="normal")
        self.log_text.insert("end", msg + "\n", tag)
        self.log_text.see("end")
        self.log_text.config(state="disabled")


def main():
    missing = resource_ok()
    if missing:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(APP_TITLE,
            "缺少依赖库：%s\n请先安装：pip install %s" % (
                "、".join(missing), " ".join(m.lower() for m in missing)))
        root.destroy()
        return
    App().mainloop()


if __name__ == "__main__":
    main()
