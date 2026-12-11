"""교사 할 일 목록 - 파이썬 tkinter만 쓰는 한 파일 앱.

할 일은 %APPDATA%\\TeacherTodo\\todo.json 에 저장된다.
"""
import ctypes
import json
import os
import re
import uuid
from datetime import date, datetime, timedelta
import tkinter as tk
from tkinter import messagebox, ttk

APP_TITLE = "교사 할 일 목록"
FONT = "맑은 고딕"
CATEGORIES = ["수업", "업무", "담임"]
ALL_CATEGORIES = "모든 분류"
WEEKDAYS = "월화수목금토일"

# 색: 바탕, 글자, 포인트(파랑) 한 가지. 빨강은 마감 지난 일 표시에만 쓴다.
BG = "#F5F6F8"
SURFACE = "#FFFFFF"
TEXT = "#1F2328"
SUBTLE = "#6A737D"
ACCENT = "#2F5D9B"
ACCENT_DARK = "#244A7C"
TINT = "#E8EEF7"
TINT_DARK = "#D5E0F0"
LINE = "#E3E6EA"
OVERDUE = "#C62828"
DONE = "#A0A6AD"

VIEWS = [("today", "오늘"), ("week", "이번 주"), ("all", "전체")]


# ---------------- 저장 ----------------
def data_path():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    folder = os.path.join(base, "TeacherTodo")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "todo.json")


def new_task(text, due, category, done=False):
    return {
        "id": uuid.uuid4().hex,
        "text": text,
        "due": due.isoformat(),
        "category": category,
        "done": done,
    }


def sample_tasks(today):
    """처음 켰을 때 보여 줄 가상 예시 (개인정보 없음)."""
    return [
        new_task("학년 협의회 회의록 제출", today - timedelta(days=1), "업무"),
        new_task("가정통신문 회신서 걷기", today, "담임"),
        new_task("2단원 형성평가 문항 만들기", today + timedelta(days=2), "수업"),
    ]


def normalize(item):
    try:
        text = str(item["text"]).strip()
        due = date.fromisoformat(str(item["due"]))
    except (KeyError, TypeError, ValueError):
        return None
    if not text:
        return None
    category = item.get("category")
    if category not in CATEGORIES:
        category = CATEGORIES[0]
    return {
        "id": str(item.get("id") or uuid.uuid4().hex),
        "text": text,
        "due": due.isoformat(),
        "category": category,
        "done": bool(item.get("done", False)),
    }


def load_tasks(today):
    """(할 일 목록, 알림 문구, 새로 만든 목록인지) 를 돌려준다."""
    path = data_path()
    if not os.path.exists(path):
        return sample_tasks(today), None, True
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        items = raw.get("tasks", []) if isinstance(raw, dict) else raw
        if not isinstance(items, list):
            raise ValueError("목록 형식이 아님")
        tasks = [t for t in (normalize(i) for i in items) if t]
        return tasks, None, False
    except (OSError, ValueError, AttributeError):
        backup = path + ".broken-" + datetime.now().strftime("%Y%m%d-%H%M%S")
        try:
            os.replace(path, backup)
            note = ("저장된 할 일 파일을 읽지 못해 빈 목록으로 시작합니다.\n"
                    f"원래 파일은 다음 이름으로 남겨 두었습니다.\n{backup}")
        except OSError:
            note = "저장된 할 일 파일을 읽지 못해 빈 목록으로 시작합니다."
        return [], note, False


def save_tasks(tasks):
    path = data_path()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "tasks": tasks}, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


# ---------------- 날짜 ----------------
def parse_due(text, today):
    """2026-12-18, 2026.12.18, 20261218, 12-18, 12/18, 12월 18일, 1218 을 알아본다."""
    s = text.strip().replace(" ", "").rstrip(".")
    if not s:
        return None
    patterns = [
        (r"(\d{4})[-./년](\d{1,2})[-./월](\d{1,2})일?", True),
        (r"(\d{4})(\d{2})(\d{2})", True),
        (r"(\d{1,2})[-./월](\d{1,2})일?", False),
        (r"(\d{2})(\d{2})", False),
    ]
    for pattern, has_year in patterns:
        m = re.fullmatch(pattern, s)
        if not m:
            continue
        nums = [int(n) for n in m.groups()]
        try:
            if has_year:
                return date(*nums)
            result = date(today.year, *nums)
            # 연도를 빼고 적었는데 반년 넘게 지난 날이면 내년으로 본다 (12월에 1-5 입력 등)
            if result < today - timedelta(days=180):
                result = date(today.year + 1, *nums)
            return result
        except ValueError:
            return None
    return None


def fmt_date(d):
    return f"{d.month}월 {d.day}일({WEEKDAYS[d.weekday()]})"


def week_range(today):
    start = today - timedelta(days=today.weekday())
    return start, start + timedelta(days=6)


def due_status(d, today, done):
    if done:
        return "끝남"
    diff = (d - today).days
    if diff < 0:
        return f"{-diff}일 지남"
    if diff == 0:
        return "오늘까지"
    if diff == 1:
        return "내일까지"
    return f"{diff}일 남음"


def in_view(task, view, today):
    d = date.fromisoformat(task["due"])
    if view == "today":
        return d == today or (d < today and not task["done"])
    if view == "week":
        start, end = week_range(today)
        return start <= d <= end or (d < start and not task["done"])
    return True


def visible_tasks(tasks, view, category, today):
    result = [
        t for t in tasks
        if (category == ALL_CATEGORIES or t["category"] == category)
        and in_view(t, view, today)
    ]
    result.sort(key=lambda t: (t["done"], t["due"], CATEGORIES.index(t["category"]), t["text"]))
    return result


# ---------------- 화면 ----------------
def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.today = date.today()
        self.view = "today"
        self.text_labels = []
        self.row_vars = []

        self.scale = max(1.0, root.winfo_fpixels("1i") / 96)
        self.col_check = self.px(44)
        self.col_category = self.px(64)
        self.col_due = self.px(120)
        self.col_left = self.px(84)
        self.text_wrap = self.px(380)

        self.f_title = (FONT, 16, "bold")
        self.f_body = (FONT, 11)
        self.f_bold = (FONT, 11, "bold")
        self.f_head = (FONT, 10, "bold")
        self.f_small = (FONT, 9)
        self.f_done = (FONT, 11, "overstrike")

        root.title(APP_TITLE)
        root.geometry(f"{self.px(820)}x{self.px(660)}")
        root.minsize(self.px(680), self.px(500))
        root.configure(bg=BG)
        root.option_add("*TCombobox*Listbox.font", self.f_body)
        style = ttk.Style(root)
        style.configure("TCombobox", padding=self.px(3))

        self.tasks, note, is_new = load_tasks(self.today)
        if is_new:
            self.save()

        self.build_header()
        self.build_input()
        self.build_toolbar()
        self.build_list()
        self.build_footer()
        self.render(reset_scroll=True)

        root.bind_all("<MouseWheel>", self.on_wheel)
        root.after(60_000, self.tick)
        if note:
            root.after(300, lambda: messagebox.showwarning(APP_TITLE, note, parent=root))
        self.entry_text.focus_set()

    def px(self, n):
        return int(round(n * self.scale))

    # ----- 공통 단추 -----
    def make_button(self, parent, text, command, primary=False):
        if primary:
            colors = dict(bg=ACCENT, fg="#FFFFFF", activebackground=ACCENT_DARK,
                          activeforeground="#FFFFFF")
            font = self.f_bold
        else:
            colors = dict(bg=TINT, fg=ACCENT, activebackground=TINT_DARK,
                          activeforeground=ACCENT)
            font = self.f_body
        return tk.Button(parent, text=text, command=command, font=font, relief="flat",
                         bd=0, padx=self.px(14), pady=self.px(4), cursor="hand2", **colors)

    def make_entry(self, parent, width):
        return tk.Entry(parent, font=self.f_body, width=width, relief="flat", bg=SURFACE,
                        fg=TEXT, insertbackground=TEXT, highlightthickness=1,
                        highlightbackground=LINE, highlightcolor=ACCENT)

    # ----- 위쪽 제목 -----
    def build_header(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=self.px(20), pady=(self.px(16), self.px(8)))
        tk.Label(top, text=APP_TITLE, font=self.f_title, fg=TEXT, bg=BG).pack(side="left")
        self.date_label = tk.Label(top, font=self.f_body, fg=SUBTLE, bg=BG)
        self.date_label.pack(side="right")

        summary = tk.Frame(self.root, bg=BG)
        summary.pack(fill="x", padx=self.px(20), pady=(0, self.px(10)))
        self.summary_label = tk.Label(summary, font=self.f_body, fg=SUBTLE, bg=BG)
        self.summary_label.pack(side="left")
        self.overdue_label = tk.Label(summary, font=self.f_bold, fg=OVERDUE, bg=BG)
        self.overdue_label.pack(side="left", padx=(self.px(10), 0))

    # ----- 입력 칸 -----
    def build_input(self):
        card = tk.Frame(self.root, bg=SURFACE, highlightthickness=1, highlightbackground=LINE)
        card.pack(fill="x", padx=self.px(20), pady=(0, self.px(12)))
        inner = tk.Frame(card, bg=SURFACE)
        inner.pack(fill="x", padx=self.px(14), pady=self.px(12))
        inner.grid_columnconfigure(1, weight=1)

        tk.Label(inner, text="할 일", font=self.f_bold, fg=TEXT, bg=SURFACE).grid(
            row=0, column=0, sticky="w", padx=(0, self.px(10)))
        self.entry_text = self.make_entry(inner, 40)
        self.entry_text.grid(row=0, column=1, sticky="ew", ipady=self.px(4))
        self.entry_text.bind("<Return>", self.add_task)

        line2 = tk.Frame(inner, bg=SURFACE)
        line2.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(self.px(10), 0))

        tk.Label(line2, text="마감일", font=self.f_bold, fg=TEXT, bg=SURFACE).pack(side="left")
        self.entry_due = self.make_entry(line2, 12)
        self.entry_due.pack(side="left", padx=(self.px(10), self.px(6)), ipady=self.px(4))
        self.entry_due.insert(0, self.today.isoformat())
        self.entry_due.bind("<Return>", self.add_task)
        self.make_button(line2, "오늘", lambda: self.set_due(0)).pack(side="left")
        self.make_button(line2, "내일", lambda: self.set_due(1)).pack(
            side="left", padx=(self.px(4), 0))

        tk.Label(line2, text="분류", font=self.f_bold, fg=TEXT, bg=SURFACE).pack(
            side="left", padx=(self.px(20), self.px(10)))
        self.cat_var = tk.StringVar(value=CATEGORIES[0])
        ttk.Combobox(line2, textvariable=self.cat_var, values=CATEGORIES, state="readonly",
                     width=6, font=self.f_body).pack(side="left")

        self.make_button(line2, "추가", self.add_task, primary=True).pack(side="right")

        example = self.today + timedelta(days=7)
        tk.Label(inner, font=self.f_small, fg=SUBTLE, bg=SURFACE,
                 text=(f"마감일은 {example.isoformat()}, {example.month}-{example.day}, "
                       f"{example.month}월 {example.day}일처럼 적어도 됩니다.")
                 ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(self.px(8), 0))

    # ----- 보기 바꾸기 -----
    def build_toolbar(self):
        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=self.px(20), pady=(0, self.px(8)))
        self.tab_buttons = {}
        for key, label in VIEWS:
            btn = self.make_button(bar, label, lambda k=key: self.set_view(k))
            btn.configure(font=self.f_bold, padx=self.px(18))
            btn.pack(side="left", padx=(0, self.px(4)))
            self.tab_buttons[key] = btn
        self.range_label = tk.Label(bar, font=self.f_body, fg=SUBTLE, bg=BG)
        self.range_label.pack(side="left", padx=(self.px(12), 0))

        self.filter_var = tk.StringVar(value=ALL_CATEGORIES)
        combo = ttk.Combobox(bar, textvariable=self.filter_var, state="readonly", width=8,
                             values=[ALL_CATEGORIES] + CATEGORIES, font=self.f_body)
        combo.pack(side="right")
        combo.bind("<<ComboboxSelected>>", lambda e: self.render(reset_scroll=True))
        tk.Label(bar, text="분류", font=self.f_body, fg=SUBTLE, bg=BG).pack(
            side="right", padx=(0, self.px(8)))

    # ----- 목록 -----
    def build_list(self):
        box = tk.Frame(self.root, bg=SURFACE, highlightthickness=1, highlightbackground=LINE)
        box.pack(fill="both", expand=True, padx=self.px(20))

        head = tk.Frame(box, bg=SURFACE)
        head.pack(fill="x", padx=(self.px(8), self.px(8) + self.px(17)))
        self.config_columns(head)
        for col, text in enumerate(["끝남", "할 일", "분류", "마감일", "남은 날"]):
            tk.Label(head, text=text, font=self.f_head, fg=SUBTLE, bg=SURFACE,
                     anchor="w").grid(row=0, column=col, sticky="w", pady=self.px(8),
                                      padx=(self.px(4), 0))
        tk.Frame(box, bg=LINE, height=1).pack(fill="x")

        body = tk.Frame(box, bg=SURFACE)
        body.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(body, bg=SURFACE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True, padx=(self.px(8), 0))
        self.inner = tk.Frame(self.canvas, bg=SURFACE)
        self.inner_id = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.update_scroll())
        self.canvas.bind("<Configure>", self.on_canvas_resize)

    def config_columns(self, frame):
        frame.grid_columnconfigure(0, minsize=self.col_check)
        frame.grid_columnconfigure(1, weight=1)
        frame.grid_columnconfigure(2, minsize=self.col_category)
        frame.grid_columnconfigure(3, minsize=self.col_due)
        frame.grid_columnconfigure(4, minsize=self.col_left)

    def build_footer(self):
        foot = tk.Frame(self.root, bg=BG)
        foot.pack(fill="x", padx=self.px(20), pady=self.px(12))
        self.status_label = tk.Label(foot, font=self.f_body, fg=SUBTLE, bg=BG, anchor="w")
        self.status_label.pack(side="left", fill="x", expand=True)
        self.make_button(foot, "체크한 일 지우기", self.delete_done, primary=True).pack(side="right")

    # ----- 그리기 -----
    def render(self, reset_scroll=False):
        for w in self.inner.winfo_children():
            w.destroy()
        self.text_labels = []
        self.row_vars = []

        items = visible_tasks(self.tasks, self.view, self.filter_var.get(), self.today)
        if not items:
            tk.Label(self.inner, text="이 보기에 할 일이 없습니다.", font=self.f_body,
                     fg=SUBTLE, bg=SURFACE).pack(pady=self.px(30))
        for task in items:
            self.build_row(task)

        self.update_texts()
        self.root.update_idletasks()
        self.update_scroll()
        if reset_scroll:
            self.canvas.yview_moveto(0)

    def build_row(self, task):
        d = date.fromisoformat(task["due"])
        done = task["done"]
        overdue = not done and d < self.today
        fg = DONE if done else (OVERDUE if overdue else TEXT)

        row = tk.Frame(self.inner, bg=SURFACE)
        row.pack(fill="x")
        self.config_columns(row)

        var = tk.BooleanVar(value=done)
        self.row_vars.append(var)
        tk.Checkbutton(row, variable=var, bg=SURFACE, activebackground=SURFACE,
                       cursor="hand2",
                       command=lambda: self.toggle(task["id"], var.get())
                       ).grid(row=0, column=0, sticky="w", pady=self.px(6))

        text_font = self.f_done if done else (self.f_bold if overdue else self.f_body)
        label = tk.Label(row, text=task["text"], font=text_font, fg=fg, bg=SURFACE,
                         anchor="w", justify="left", wraplength=self.text_wrap, cursor="hand2")
        label.grid(row=0, column=1, sticky="w", padx=(self.px(4), self.px(8)), pady=self.px(6))
        label.bind("<Button-1>", lambda e: self.toggle(task["id"], not task["done"]))
        self.text_labels.append(label)

        for col, text in ((2, task["category"]), (3, fmt_date(d)),
                          (4, due_status(d, self.today, done))):
            tk.Label(row, text=text, font=self.f_bold if overdue else self.f_body, fg=fg,
                     bg=SURFACE, anchor="w").grid(row=0, column=col, sticky="w",
                                                  padx=(self.px(4), 0))

        tk.Frame(self.inner, bg=LINE, height=1).pack(fill="x")

    def update_texts(self):
        self.date_label.configure(text=f"{self.today.year}년 {fmt_date(self.today)}")

        start, end = week_range(self.today)
        open_tasks = [t for t in self.tasks if not t["done"]]
        n_today = sum(1 for t in open_tasks if in_view(t, "today", self.today))
        n_week = sum(1 for t in open_tasks if in_view(t, "week", self.today))
        n_over = sum(1 for t in open_tasks if date.fromisoformat(t["due"]) < self.today)
        self.summary_label.configure(
            text=f"남은 일  오늘 {n_today}건,  이번 주 {n_week}건,  전체 {len(open_tasks)}건")
        self.overdue_label.configure(text=f"마감 지남 {n_over}건" if n_over else "")

        ranges = {
            "today": f"{fmt_date(self.today)} 마감과 마감 지난 일",
            "week": f"{fmt_date(start)} ~ {fmt_date(end)}, 마감 지난 일 포함",
            "all": "마감일이 빠른 순서",
        }
        self.range_label.configure(text=ranges[self.view])

        for key, btn in self.tab_buttons.items():
            if key == self.view:
                btn.configure(bg=ACCENT, fg="#FFFFFF", activebackground=ACCENT_DARK,
                              activeforeground="#FFFFFF")
            else:
                btn.configure(bg=TINT, fg=ACCENT, activebackground=TINT_DARK,
                              activeforeground=ACCENT)

    # ----- 스크롤 -----
    def update_scroll(self):
        height = max(self.inner.winfo_reqheight(), self.canvas.winfo_height())
        self.canvas.configure(scrollregion=(0, 0, self.canvas.winfo_width(), height))

    def on_canvas_resize(self, event):
        self.canvas.itemconfigure(self.inner_id, width=event.width)
        fixed = self.col_check + self.col_category + self.col_due + self.col_left
        self.text_wrap = max(self.px(150), event.width - fixed - self.px(40))
        for label in self.text_labels:
            label.configure(wraplength=self.text_wrap)
        self.update_scroll()

    def on_wheel(self, event):
        try:
            widget = self.root.winfo_containing(event.x_root, event.y_root)
        except (KeyError, tk.TclError):
            return
        if widget is None or not str(widget).startswith(str(self.canvas)):
            return
        if self.inner.winfo_reqheight() <= self.canvas.winfo_height():
            return
        step = int(-event.delta / 120) or (-1 if event.delta > 0 else 1)
        self.canvas.yview_scroll(step, "units")

    # ----- 동작 -----
    def save(self):
        try:
            save_tasks(self.tasks)
        except OSError as e:
            messagebox.showerror(APP_TITLE, f"할 일을 저장하지 못했습니다.\n{e}", parent=self.root)

    def set_due(self, days):
        self.entry_due.delete(0, "end")
        self.entry_due.insert(0, (self.today + timedelta(days=days)).isoformat())

    def set_view(self, view):
        self.view = view
        self.render(reset_scroll=True)

    def add_task(self, event=None):
        text = self.entry_text.get().strip()
        if not text:
            messagebox.showwarning(APP_TITLE, "할 일을 적어 주세요.", parent=self.root)
            self.entry_text.focus_set()
            return
        due = parse_due(self.entry_due.get(), self.today)
        if due is None:
            messagebox.showwarning(
                APP_TITLE,
                "마감일을 알아볼 수 없습니다.\n2026-12-18 또는 12-18처럼 적어 주세요.",
                parent=self.root)
            self.entry_due.focus_set()
            return

        task = new_task(text, due, self.cat_var.get())
        self.tasks.append(task)
        self.save()
        self.entry_text.delete(0, "end")
        self.entry_due.delete(0, "end")
        self.entry_due.insert(0, due.isoformat())

        moved = ""
        if self.filter_var.get() not in (ALL_CATEGORIES, task["category"]):
            self.filter_var.set(ALL_CATEGORIES)
        if not in_view(task, self.view, self.today):
            self.view = "all"
            moved = " 지금 보기에는 없는 날짜라 전체 보기로 바꿨습니다."
        self.render()
        self.status_label.configure(text=f"추가했습니다: {text} ({fmt_date(due)} 마감).{moved}")
        self.entry_text.focus_set()

    def toggle(self, task_id, done):
        for task in self.tasks:
            if task["id"] == task_id:
                task["done"] = done
                self.status_label.configure(
                    text=(f"끝난 일로 표시했습니다: {task['text']}" if done
                          else f"다시 할 일로 돌렸습니다: {task['text']}"))
                break
        self.save()
        self.render()

    def delete_done(self):
        done = [t for t in self.tasks if t["done"]]
        if not done:
            messagebox.showinfo(
                APP_TITLE,
                "체크한 할 일이 없습니다.\n끝난 일 앞의 네모 칸을 먼저 눌러 주세요.",
                parent=self.root)
            return
        if not messagebox.askyesno(
                APP_TITLE,
                f"체크한 할 일 {len(done)}건을 지울까요?\n지운 뒤에는 되돌릴 수 없습니다.",
                parent=self.root):
            return
        self.tasks = [t for t in self.tasks if not t["done"]]
        self.save()
        self.render()
        self.status_label.configure(text=f"체크한 할 일 {len(done)}건을 지웠습니다.")

    def tick(self):
        # 자정이 지나면 오늘, 이번 주, 마감 지남 표시를 새 날짜로 다시 계산한다.
        if date.today() != self.today:
            self.today = date.today()
            self.render()
        self.root.after(60_000, self.tick)


def main():
    enable_dpi_awareness()
    root = tk.Tk()
    TodoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
