from PySide6.QtWidgets import *
from PySide6.QtGui import *
from PySide6.QtCore import *
from pathlib import Path
import sys, os
import math, copy, hashlib

# 所有素材和成品都跟随程序目录，避免依赖启动时的工作目录。
root = (
    Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
)
assets = root / "来顶帽子吧" / "内置"
home = root / "来顶帽子吧"
custom = home / "帽子"

default_dest = root / "成品"
dest = default_dest
app = QApplication(sys.argv)
try:
    custom.mkdir(parents=True, exist_ok=True)
    dest.mkdir(exist_ok=True)
except OSError:
    QMessageBox.warning(None, "目录不可写", "请将整个文件夹解压到可写目录后运行。")
    sys.exit(1)
pref = home / "folder.txt"
folder = None
memory = {}
files = []
app.setStyle("Fusion")
app.setStyleSheet("""
QScrollBar:vertical{width:6px;background:transparent} QScrollBar::handle:vertical{background:#ccd9d2;border-radius:3px;min-height:30px} QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0} QWidget{font:14px 'Microsoft YaHei UI';color:#193d38;background:transparent}
QWidget#root{background:#f4f4ee}
QFrame#card{background:white;border-radius:20px}
QLabel#title{font-size:23px;font-weight:700}
QLabel#bold{font-size:16px;font-weight:700}
QLabel#hint{color:#677d75;font-size:13px}
QPushButton{border:none;border-radius:11px;background:#eff4f0;padding:10px 13px;font-weight:600}
QPushButton:hover{background:#dbece2;color:#125747}
QPushButton:pressed{background:#bcded0}
QPushButton#go{background:#cc3545;color:white;padding:13px}
QPushButton#go:hover{background:#b22637}
QPushButton#copy{background:#fee9e6;color:#b32a35}
QPushButton#copy:hover{background:#ffd7d1}
QPushButton#del{color:#cd3c54;background:#fff0f3}
QPushButton#thumb{border:3px solid transparent;padding:3px;background:white}
QPushButton#thumb:checked{border-color:#14715b}
QPushButton#thumb:hover{background:#d9eee5}
QSlider::groove:horizontal{height:5px;background:#ecebf4;border-radius:2px}
QSlider::sub-page:horizontal{background:#19745d;border-radius:2px}
QSlider::handle:horizontal{background:white;border:3px solid #19745d;width:12px;margin:-7px 0;border-radius:9px}
QComboBox{background:#f1f5f1;border:0;border-radius:10px;padding:9px}
QComboBox::drop-down{border:none;width:28px} QComboBox QAbstractItemView{background:white;selection-background-color:#6952ee}
""")
hats = {}
names = {}


def register(path):
    im = QImage(str(path))
    if im.isNull():
        return
    key = path.name
    hats[key] = im
    names[key] = "经典绒帽" if key == "classic.png" else path.stem.split("_", 1)[-1]


if (home / "classic.png").exists():
    register(home / "classic.png")
for path in (
    sorted(custom.glob("0?_*.png"))
    + sorted(assets.glob("*.png"))
    + sorted(custom.glob("????????????????_*.png"))
):
    register(path)
if not hats:
    QMessageBox.warning(None, "缺少帽子素材", "请完整解压发行包，保留来顶帽子吧目录。")
    sys.exit(1)
firstHat = "00_经典绒帽.png" if "00_经典绒帽.png" in hats else next(iter(hats))
hat = hats[firstHat]


def img(s):
    return hats[s[5]]


def brim(key):
    return {
        "01": (0.38, 0.41),
        "02": (0.36, 0.49),
        "05": (0.36, 0.49),
        "06": (0.38, 0.41),
        "03": (0.37, 0.93),
        "04": (0.37, 0.93),
    }.get(key.split("_")[0], (0.42, 0.81))


history = {}


def record(kind=""):
    import time

    past, future = history.setdefault(files[idx], ([], []))
    now = time.monotonic()
    if (
        not kind
        or not past
        or past[-1][2] != kind
        or now - past[-1][3] > 0.38
        or past[-1][1] != current[idx]
    ):
        past.append([copy.deepcopy(layers[idx]), current[idx], kind, now])
        del past[:-60]
    else:
        past[-1][3] = now
    future.clear()


def travel(back):
    a, b = history.setdefault(files[idx], ([], []))
    if not back:
        a, b = b, a
    if a:
        b.append([copy.deepcopy(layers[idx]), current[idx], "", 0])
        layers[idx], current[idx], _, _ = a.pop()
        sync()


def change(key):
    global firstHat
    if not files:
        firstHat = key
        icon.setPixmap(
            QPixmap.fromImage(hats[key]).scaled(
                164, 130, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
        )
        sync()
        return
    s = active()
    if key == s[5]:
        return
    record()

    def anchor():
        x, y = brim(s[5])
        r = rect(s)
        return transform(s).map(QPointF((x - 0.5) * r.width(), (y - 0.5) * r.height()))

    before = anchor()
    s[5] = key
    diff = before - anchor()
    s[0] += diff.x() / base.width()
    s[1] += diff.y() / base.height()
    sync()


def importHat():
    paths, _ = QFileDialog.getOpenFileNames(
        win, "添加帽子款式", str(root), "透明图片 (*.png *.webp)"
    )
    added = []
    for path in paths:
        im = read(path)
        if im.isNull() or not im.hasAlphaChannel():
            continue
        if max(im.width(), im.height()) > 2400:
            im = im.scaled(2400, 2400, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        key = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
        out = custom / (key + "_" + Path(path).stem[:32] + ".png")
        if im.save(str(out), "PNG"):
            register(out)
            added.append(out.name)
    if added:
        rebuild()
        change(added[-1])
        sc.ensureWidgetVisible(cards[added[-1]])
    if paths:
        status.setText(
            f"已载入 {len(added)} 款，跳过 {len(paths)-len(added)} 个无透明通道或不可读文件"
        )


def read(p):
    if p in memory:
        return memory[p]
    r = QImageReader(str(p))
    r.setAutoTransform(True)
    return r.read()


# 每顶帽子独立保存中心坐标、相对宽度、角度、镜像状态和款式键。
def default():
    return [0.5, 0.26, 0.59, 0, False, firstHat]


layers = [[default()] for p in files]
current = [0] * len(files)
idx = 0


def active():
    return layers[idx][current[idx]]


def rect(s):
    w = s[2] * base.width()
    h = w * img(s).height() / img(s).width()
    return QRectF(-w / 2, -h / 2, w, h)


def transform(s):
    t = QTransform()
    t.translate(s[0] * base.width(), s[1] * base.height())
    t.rotate(s[3])
    t.scale(-1 if s[4] else 1, 1)
    return t


# 预览与原尺寸导出共用绘制逻辑，选框和圆形遮罩仅在画布上叠加。
def render(p):
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    p.drawImage(0, 0, base)
    for s in layers[idx]:
        p.save()
        p.setTransform(transform(s), True)
        p.drawImage(rect(s), img(s))
        p.restore()


class Canvas(QWidget):
    wheeling = False
    point = None

    def view(self):
        k = min(
            (self.width() - 30) / base.width(), (self.height() - 30) / base.height()
        )
        return QTransform.fromTranslate(
            (self.width() - base.width() * k) / 2,
            (self.height() - base.height() * k) / 2,
        ).scale(k, k)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setTransform(self.view())
        p.setClipRect(base.rect())
        if circle.isChecked():
            path = QPainterPath()
            r = min(base.width(), base.height()) / 2
            path.addEllipse(QPointF(base.width() / 2, base.height() / 2), r, r)
            p.setClipPath(path)
        render(p)
        if not circle.isChecked() and (self.underMouse() or self.point is not None):
            p.resetTransform()
            p.setClipping(False)
            pen = QPen(QColor("#19846c"), 1.5, Qt.DashLine)
            p.setPen(pen)
            poly = self.corners()
            p.drawPolygon(poly)
            p.setBrush(QColor("white"))
            p.setPen(QPen(QColor("#18775f"), 2))
            for q in poly:
                p.drawEllipse(q, 5, 5)
        p.end()

    def corners(self):
        s = active()
        r = rect(s)
        return QPolygonF(
            [
                self.view().map(transform(s).map(q))
                for q in (r.topLeft(), r.topRight(), r.bottomRight(), r.bottomLeft())
            ]
        )

    def leaveEvent(self, e):
        self.update()

    def enterEvent(self, e):
        self.update()

    def posImage(self, e):
        return self.view().inverted()[0].map(e.position())

    def mousePressEvent(self, e):
        self.point = self.posImage(e)
        self.dragStarted = False
        self.resizeHat = not circle.isChecked() and any(
            (q - e.position()).manhattanLength() < 16 for q in self.corners()
        )
        if self.resizeHat:
            self.initial = active().copy()
            return
        for j in reversed(range(len(layers[idx]))):
            s = layers[idx][j]
            hat = img(s)
            q = transform(s).inverted()[0].map(self.point)
            r = rect(s)
            if (
                r.contains(q)
                and hat.pixelColor(
                    min(hat.width() - 1, int((q.x() / r.width() + 0.5) * hat.width())),
                    min(
                        hat.height() - 1, int((q.y() / r.height() + 0.5) * hat.height())
                    ),
                ).alpha()
                > 40
            ):
                current[idx] = j
                sync()
                break
        self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, e):
        if self.point is None:
            return
        if self.resizeHat:
            if not self.dragStarted:
                record()
                self.dragStarted = True
            s = self.initial
            c = transform(s).map(QPointF(0, 0))
            a = self.point - c
            b = self.posImage(e) - c
            zoom.setValue(
                round(
                    s[2]
                    * 100
                    * math.hypot(b.x(), b.y())
                    / max(1, math.hypot(a.x(), a.y()))
                )
            )
            angle.setValue(
                round(
                    (
                        s[3]
                        + math.degrees(
                            math.atan2(b.y(), b.x()) - math.atan2(a.y(), a.x())
                        )
                        + 180
                    )
                    % 360
                    - 180
                )
            )
            return
        if not self.dragStarted:
            record()
            self.dragStarted = True
        q = self.posImage(e)
        d = q - self.point
        self.point = q
        s = active()
        s[0] = max(0, min(1, s[0] + d.x() / base.width()))
        s[1] = max(0, min(1, s[1] + d.y() / base.height()))
        self.update()

    def mouseReleaseEvent(self, e):
        self.point = None
        self.setCursor(Qt.OpenHandCursor)

    def wheelEvent(self, e):
        record("wheel")
        self.wheeling = True
        v = e.angleDelta().y() / 120
        if e.modifiers() & Qt.ShiftModifier:
            angle.setValue(round(active()[3] + v * 2))
        else:
            zoom.setValue(round(active()[2] * 100 * 1.08**v))
        self.wheeling = False


def sync():
    if not files:
        for key, card in cards.items():
            card.setChecked(key == firstHat)
        return
    for key, card in cards.items():
        card.setChecked(key == active()[5])
    listing.blockSignals(True)
    listing.clear()
    for i, layer in enumerate(layers[idx]):
        name = names[layer[5]]
        item = QListWidgetItem(
            QIcon(
                QPixmap.fromImage(img(layer)).scaled(
                    64, 52, Qt.KeepAspectRatio, Qt.SmoothTransformation
                )
            ),
            f"圣诞帽 {i+1:02}   {name}",
        )
        item.setToolTip(name)
        item.setSizeHint(QSize(160, 35))
        listing.addItem(item)
    listing.setFixedHeight(35 * min(3, listing.count()))
    listing.setCurrentRow(current[idx])
    listing.doItemsLayout()
    listing.scrollToItem(listing.currentItem())
    listing.blockSignals(False)
    for slider, val in [(zoom, active()[2] * 100), (angle, active()[3])]:
        slider.blockSignals(True)
        slider.setValue(round(val))
        slider.blockSignals(False)
    update()


def update():
    active()[2] = zoom.value() / 100
    active()[3] = angle.value()
    zl.setText(f"大小   ·   {zoom.value()}%")
    al.setText(f"旋转   ·   {angle.value()}°")
    canvas.update()


def select(j):
    current[idx] = j
    sync()


def duplicate():
    record()
    s = active().copy()
    for k in (0, 1):
        s[k] += 0.09 if s[k] < 0.85 else -0.09
    layers[idx].append(s)
    select(len(layers[idx]) - 1)


def remove():
    if len(layers[idx]) == 1:
        status.setText("只剩一顶，点击重置可恢复默认位置")
        return
    record()
    layers[idx].pop(current[idx])
    select(min(current[idx], len(layers[idx]) - 1))


def reset():
    record()
    active()[:5] = default()[:5]
    sync()


def flip():
    record()
    active()[4] = not active()[4]
    canvas.update()


def load(j):
    global idx, base
    if not files:
        return
    j %= len(files)
    image = read(files[j])
    if image.isNull():
        status.setText("图片无法读取，请重新选择文件夹")
        return
    idx = j
    base = image
    stack.setCurrentWidget(canvas)
    panel.setEnabled(True)
    sc.setEnabled(True)
    toolsBox.setEnabled(True)
    strip.show()
    refreshThumbs()
    pathLabel.setText(
        QFontMetrics(pathLabel.font()).elidedText(
            str(folder or "单图与粘贴"), Qt.ElideMiddle, 360
        )
    )
    pathLabel.setToolTip(str(folder or "拖入或粘贴的图片"))
    count.setText(
        f"{idx+1:02}  /  {len(files):02}    ·    {base.width()} × {base.height()}"
    )
    go.setText("保存并下一张    →" if idx < len(files) - 1 else "保存图片")
    sync()


def set_output(path):
    global dest
    if not path:
        return
    dest = Path(path)
    text = "成品" if dest == default_dest else dest.name or str(dest)
    output_label.setText(
        "保存到  "
        + QFontMetrics(output_label.font()).elidedText(text, Qt.ElideMiddle, 145)
    )
    output_label.setToolTip(str(dest))
    restore.setVisible(dest != default_dest)


def choose_output():
    set_output(QFileDialog.getExistingDirectory(win, "选择成品保存位置", str(dest)))


def output():
    dest.mkdir(exist_ok=True)
    return dest


def save():
    try:
        im = QImage(base.size(), QImage.Format_ARGB32_Premultiplied)
        im.fill(Qt.transparent)
        p = QPainter(im)
        render(p)
        p.end()
        stem = files[idx].stem + "_圣诞"
        path = output() / (stem + ".png")
        n = 1
        while path.exists():
            n += 1
            path = dest / f"{stem}_{n}.png"
        f = QFile(str(path))
        if not f.open(QIODevice.NewOnly | QIODevice.WriteOnly) or not im.save(f, "PNG"):
            raise IOError(f.errorString())
        f.close()
        status.setText(f"已保存第 {idx+1} 张   ·   原图未改动")
        if idx + 1 < len(files):
            load(idx + 1)
    except Exception as ex:
        QMessageBox.warning(win, "保存失败", str(ex))


# 剪贴板原图只存内存，单图和文件夹各自保留本次会话的编辑状态。
def addImages(paths=None, image=None):
    global folder, files, layers, current, pageKey
    batch = []
    if image is not None and not image.isNull():
        p = Path(f"粘贴图片_{len(memory)+1:03}.png")
        memory[p] = image.copy()
        batch.append(p)
    for p in paths or []:
        p = Path(p).absolute()
        if p.is_dir():
            if not batch:
                openFolder(p)
                return
            continue
        if (
            p.is_file()
            and QImageReader(str(p)).canRead()
            and not read(p).isNull()
            and p not in batch
        ):
            batch.append(p)
    if not batch:
        status.setText("没有可用图片，请复制图片或拖入本地图片文件")
        return
    if files:
        cache[folder] = (dict(zip(files, zip(layers, current))), files[idx])
    old, _ = cache.get(None, ({}, None))
    folder = None
    files = list(dict.fromkeys([*old, *batch]))
    layers = [old[p][0] if p in old else [default()] for p in files]
    current = [old[p][1] if p in old else 0 for p in files]
    pageKey = None
    load(files.index(batch[0]))
    status.setText("已打开图片   ·   Ctrl + V 可继续添加")


def handle(m):
    paths = [u.toLocalFile() for u in m.urls() if u.isLocalFile()]
    if paths:
        addImages(paths)
    elif m.hasImage():
        value = m.imageData()
        addImages(image=value.toImage() if isinstance(value, QPixmap) else value)
    else:
        status.setText("剪贴板里没有图片")


def hovered():
    if not win.isVisible() or win.isMinimized() or app.activeModalWidget():
        return False
    widget = QApplication.widgetAt(QCursor.pos())
    return widget is not None and widget.window() == win


def paste():
    if not hovered():
        return

    data = app.clipboard().mimeData()
    if data is not None:
        handle(data)


def pick():
    paths, _ = QFileDialog.getOpenFileNames(
        win, "选择原图", str(folder or root), "图片 (*.png *.jpg *.jpeg *.bmp *.webp)"
    )
    if paths:
        addImages(paths)


import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32")
user32.RegisterHotKey.argtypes = [
    wintypes.HWND,
    ctypes.c_int,
    wintypes.UINT,
    wintypes.UINT,
]
user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]


class Window(QWidget):
    bound = False

    def releasePaste(self):
        if self.bound:
            user32.UnregisterHotKey(int(self.winId()), 0x2451)
            self.bound = False

    def checkHover(self):
        # 仅当鼠标悬停在未激活窗口时临时接管 Ctrl+V，离开即释放。
        if not self.isActiveWindow() and hovered():
            if not self.bound:
                self.bound = bool(
                    user32.RegisterHotKey(int(self.winId()), 0x2451, 0x4002, 0x56)
                )
        else:
            self.releasePaste()

    def enterEvent(self, e):
        self.checkHover()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self.releasePaste()
        super().leaveEvent(e)

    def hideEvent(self, e):
        self.releasePaste()
        super().hideEvent(e)

    def nativeEvent(self, kind, message):
        msg = wintypes.MSG.from_address(int(message))
        if msg.message == 0x312 and msg.wParam == 0x2451:
            QTimer.singleShot(0, paste)
            return True, 0
        return super().nativeEvent(kind, message)

    def dragEnterEvent(self, e):
        if e.mimeData().hasImage() or any(u.isLocalFile() for u in e.mimeData().urls()):
            e.setDropAction(Qt.CopyAction)
            e.accept()

    def dropEvent(self, e):
        e.setDropAction(Qt.CopyAction)
        e.accept()
        handle(e.mimeData())


win = Window()
monitor = QTimer(win)
monitor.timeout.connect(win.checkHover)
monitor.start(80)
app.aboutToQuit.connect(win.releasePaste)
win.setAcceptDrops(True)
win.setObjectName("root")
win.setWindowTitle("来顶帽子吧")
win.setWindowIcon(QIcon(QPixmap.fromImage(hat)))


def row(parent):
    h = QHBoxLayout()
    parent.addLayout(h)
    h.setSpacing(10)
    return h


def label(h, t, style=""):
    l = QLabel(t)
    l.setObjectName(style)
    h.addWidget(l)
    return l


def button(h, t, fn, style=""):
    b = QPushButton(t)
    b.setObjectName(style)
    b.setCursor(Qt.PointingHandCursor)
    b.clicked.connect(lambda: fn())
    h.addWidget(b)
    return b


layout = QVBoxLayout(win)
layout.setContentsMargins(24, 18, 24, 18)
layout.setSpacing(14)
top = row(layout)
label(top, "").setPixmap(
    QPixmap.fromImage(hat).scaledToWidth(44, Qt.SmoothTransformation)
)
label(top, "来顶帽子吧", "title")
top.addStretch()
count = label(top, "", "hint")
button(top, "打开图片", pick)
button(top, "选择文件夹", lambda: choose(), "copy")
button(top, "打开成品文件夹", lambda: os.startfile(output()))
mid = row(layout)
layout.setStretch(1, 1)
rack = QFrame()
rack.setObjectName("card")
rack.setFixedWidth(234)
mid.addWidget(rack)
left = QVBoxLayout(rack)
left.setContentsMargins(14, 17, 14, 14)
left.setSpacing(10)
head = row(left)
label(head, "帽子款式", "bold")
head.addStretch()
total = label(head, "", "hint")
label(left, "点击款式，替换选中的帽子", "hint")
sc = QScrollArea()
sc.setWidgetResizable(True)
sc.setFrameShape(QFrame.NoFrame)
sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
box = QWidget()
grid = QGridLayout(box)
grid.setContentsMargins(0, 2, 4, 2)
grid.setSpacing(6)
grid.setAlignment(Qt.AlignTop)
left.addWidget(sc, 1)
sc.setWidget(box)
cards = {}


def rebuild():
    while grid.count():
        grid.takeAt(0).widget().deleteLater()
    cards.clear()
    for i, (key, im) in enumerate(hats.items()):
        b = QToolButton()
        b.setText(QFontMetrics(b.font()).elidedText(names[key], Qt.ElideRight, 78))
        b.setToolTip(names[key])
        b.setCheckable(True)
        b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        b.setIcon(QIcon(QPixmap.fromImage(im)))
        b.setIconSize(QSize(70, 60))
        b.setFixedSize(90, 96)
        b.setCursor(Qt.PointingHandCursor)
        b.clicked.connect(lambda checked=False, k=key: (change(k), sync()))
        cards[key] = b
        grid.addWidget(b, i // 2, i % 2)
    total.setText(f"{len(cards)} 款")


box.setStyleSheet(
    "QToolButton{background:#f6f6f1;border:2px solid transparent;border-radius:13px;font-size:13px} QToolButton:hover{background:#e8f1eb} QToolButton:checked{border-color:#19745d;background:#e6f3eb;color:#155d49;font-weight:600}"
)
rebuild()
button(left, "＋  添加自己的帽子", importHat, "copy")
center = QVBoxLayout()
mid.addLayout(center, 1)
toolsBox = QWidget()
center.addWidget(toolsBox)
tools = QHBoxLayout(toolsBox)
tools.setContentsMargins(0, 0, 0, 0)
button(tools, "↶ 撤销", lambda: travel(True))
button(tools, "↷ 重做", lambda: travel(False))
tools.addStretch()
circle = button(tools, "圆形预览", lambda: canvas.update())
circle.setCheckable(True)
circle.setStyleSheet("QPushButton:checked{background:#19745d;color:white}")

canvas = Canvas()
canvas.setCursor(Qt.OpenHandCursor)
canvas.setMinimumSize(320, 290)
canvas.setStyleSheet("background:white;border-radius:20px")
canvas.setAttribute(Qt.WA_StyledBackground)
stack = QStackedWidget()
center.addWidget(stack, 1)
empty = QFrame()
empty.setObjectName("card")
blank = QVBoxLayout(empty)
blank.setContentsMargins(30, 20, 30, 20)
blank.addStretch()
icon = label(blank, "")
icon.setPixmap(QPixmap.fromImage(hat).scaledToWidth(154, Qt.SmoothTransformation))
icon.setAlignment(Qt.AlignCenter)
label(blank, "把头像拖到这里", "title").setAlignment(Qt.AlignCenter)
label(blank, "也可以按 Ctrl + V 粘贴图片，或一次打开多张", "hint").setAlignment(
    Qt.AlignCenter
)
blank.addSpacing(14)
actions = row(blank)
actions.addStretch()
button(actions, "打开图片", pick, "go")
button(actions, "选择文件夹", lambda: choose())
actions.addStretch()
blank.addStretch()
stack.addWidget(empty)
stack.addWidget(canvas)

panel = QFrame()
panel.setObjectName("card")
panel.setFixedWidth(246)
mid.addWidget(panel)
side = QVBoxLayout(panel)
side.setContentsMargins(21, 18, 21, 18)
side.setSpacing(7)
label(side, "当前帽子", "bold")
listing = QListWidget()
listing.setFrameShape(QFrame.NoFrame)
listing.setFocusPolicy(Qt.NoFocus)
listing.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
listing.setVerticalScrollMode(QAbstractItemView.ScrollPerItem)
listing.setIconSize(QSize(28, 24))
listing.setFixedHeight(35)
listing.setStyleSheet(
    "QListWidget{border:0;font-size:12px;background:#f4f7f4;border-radius:8px} QListWidget::item{border-radius:7px;padding-left:4px} QListWidget::item:selected{background:#d1ebdd;color:#115841} QListWidget::item:hover{background:#e1eee7}"
)
listing.currentRowChanged.connect(lambda j: select(j) if j >= 0 else None)
side.addWidget(listing)
h = row(side)
button(h, "＋ 复制帽子", duplicate, "copy")
button(h, "删除", remove, "del")


def slider(a, b):
    l = label(side, "")
    s = QSlider(Qt.Horizontal)
    s.setRange(a, b)
    s.setMinimumHeight(21)
    side.addWidget(s)
    s.valueChanged.connect(
        lambda: (
            record("slider") if canvas.point is None and not canvas.wheeling else None,
            update(),
        )
    )
    return l, s


zl, zoom = slider(3, 300)
al, angle = slider(-180, 180)
h = row(side)
button(h, "水平翻转", flip)
button(h, "重置", reset)
side.addStretch()
label(side, "拖动四角缩放和旋转\n滚轮缩放，Shift + 滚轮旋转", "hint")
go = button(side, "", save, "go")
strip = QWidget()
layout.addWidget(strip)
bottom = QHBoxLayout(strip)
bottom.setContentsMargins(0, 0, 0, 0)
group = QButtonGroup(win)
thumbs = []
cache = {}
pageKey = None
for slot in range(6):
    b = button(bottom, "", lambda k=slot: load(idx // 6 * 6 + k), "thumb")
    b.setCheckable(True)
    group.addButton(b)
    thumbs.append(b)
    b.setIconSize(QSize(50, 50))


def refreshThumbs():
    global pageKey
    backButton.setVisible(folder is not None and None in cache)
    start = idx // 6 * 6
    prevpage.setVisible(start > 0)
    nextpage.setVisible(start + 6 < len(files))
    if pageKey != start:
        for k, b in enumerate(thumbs):
            j = start + k
            b.setVisible(j < len(files))
            if j >= len(files):
                continue
            if files[j] in memory:
                b.setIcon(
                    QIcon(
                        QPixmap.fromImage(memory[files[j]]).scaled(
                            90, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation
                        )
                    )
                )
                b.setToolTip(files[j].name)
                continue
            r = QImageReader(str(files[j]))
            r.setAutoTransform(True)
            if r.size().isValid():
                r.setScaledSize(r.size().scaled(80, 80, Qt.KeepAspectRatio))
            b.setIcon(QIcon(QPixmap.fromImage(r.read())))
            b.setToolTip(files[j].name)
        pageKey = start
    thumbs[idx % 6].setChecked(True)


def switch(directory):
    global folder, files, layers, current, pageKey
    directory = Path(directory)
    try:
        found = sorted(
            f
            for f in directory.iterdir()
            if f.is_file()
            and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp")
            and QImageReader(str(f)).canRead()
        )
    except OSError as err:
        status.setText("无法打开文件夹  " + str(err))
        return False
    first = next((j for j, f in enumerate(found) if not read(f).isNull()), None)
    if first is None:
        status.setText("所选文件夹没有可读图片，请选择含 JPG、PNG、WebP 或 BMP 的目录")
        return False
    if files:
        cache[folder] = (dict(zip(files, zip(layers, current))), files[idx])
    old, last = cache.get(directory, ({}, None))
    folder = directory

    files = found
    pageKey = None
    layers = [old[f][0] if f in old else [default()] for f in files]
    current = [old[f][1] if f in old else 0 for f in files]
    load(files.index(last) if last in files and not read(last).isNull() else first)
    status.setText(f"共 {len(files)} 张   ·   按 Enter 保存")
    return True


def openFolder(d):
    if switch(d):
        pref.write_text(str(d), encoding="utf8")


def choose():
    start = folder or (Path(pref.read_text(encoding="utf8")) if pref.exists() else root)
    d = QFileDialog.getExistingDirectory(win, "选择头像文件夹", str(start))
    if d:
        openFolder(d)


def backToImages():
    if folder is not None and None in cache:
        addImagesFromMemory()
    else:
        pick()


def addImagesFromMemory():
    global folder, files, layers, current, pageKey
    cache[folder] = (dict(zip(files, zip(layers, current))), files[idx])
    old, last = cache[None]
    folder = None
    files = list(old)
    layers = [old[f][0] for f in files]
    current = [old[f][1] for f in files]
    pageKey = None
    load(files.index(last))
    status.setText("已返回单图与粘贴")


backButton = button(bottom, "返回单图", backToImages)
prevpage = button(bottom, "上一页", lambda: load(max(0, idx // 6 * 6 - 6)))
nextpage = button(bottom, "下一页", lambda: load(min(len(files) - 1, idx // 6 * 6 + 6)))
bottom.addStretch()
button(bottom, "←  上一张", lambda: load(idx - 1))
button(bottom, "下一张  →", lambda: load(idx + 1))
status = label(
    layout,
    "Ctrl + D 复制帽子     ·     Delete 删除选中帽子     ·     Enter 保存",
    "hint",
)
for key, fn in [
    ("Ctrl+Z", lambda: travel(True)),
    ("Ctrl+Y", lambda: travel(False)),
    ("Ctrl+Shift+Z", lambda: travel(False)),
    ("Ctrl+D", duplicate),
    ("Delete", remove),
    ("Return", save),
    ("Enter", save),
]:
    QShortcut(QKeySequence(key), win, activated=lambda fn=fn: fn() if files else None)
foot = row(layout)
layout.removeWidget(status)
pathLabel = label(foot, "", "hint")
foot.addStretch()
foot.addWidget(status)
output_label = label(foot, "", "hint")
button(foot, "更改保存位置", choose_output)
restore = button(foot, "恢复默认", lambda: set_output(default_dest))
set_output(default_dest)
pasteKey = QShortcut(QKeySequence("Ctrl+V"), win, activated=paste)
pasteKey.setAutoRepeat(False)
QShortcut(QKeySequence("Ctrl+O"), win, activated=pick)
strip.hide()
panel.setEnabled(False)
sync()
toolsBox.setEnabled(False)
go.setText("保存图片")
zl.setText("大小")
al.setText("旋转")
status.setText("按 Enter 保存")
screen = app.primaryScreen().availableGeometry()
win.resize(min(1190, screen.width() - 40), min(860, screen.height() - 60))
if __name__ == "__main__":
    win.show()
    sys.exit(app.exec())
