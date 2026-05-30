"""Generate the app icon as a QIcon at runtime — no external image files needed."""
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QPainterPath, QLinearGradient
from PyQt6.QtCore import Qt, QRectF, QPointF


def _rrect(p: QPainter, x: float, y: float, w: float, h: float, r: float):
    path = QPainterPath()
    path.addRoundedRect(QRectF(x, y, w, h), r, r)
    p.drawPath(path)


def make_icon(size: int = 512) -> QIcon:
    """
    Kanban-board icon:
      • Dark rounded-square background with subtle gradient
      • Three wide columns (Open/gray · In Progress/blue · Finished/green)
      • Card stubs with left-strip accents inside each column
    """
    s = size
    px = QPixmap(s, s)
    px.fill(Qt.GlobalColor.transparent)

    p = QPainter(px)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(Qt.PenStyle.NoPen)

    # ── Background ────────────────────────────────────────────────────────────
    # Inset the squircle so it matches the macOS squircle footprint (which
    # clips App Store icons). Without this, our filled canvas looks larger.
    bg_pad = s * 0.04
    bg_s   = s - bg_pad * 2
    r_bg   = s * 0.22
    grad = QLinearGradient(QPointF(bg_pad, bg_pad), QPointF(bg_pad + bg_s * 0.6, bg_pad + bg_s))
    grad.setColorAt(0.0, QColor("#1e1e22"))
    grad.setColorAt(1.0, QColor("#0e0e10"))
    p.setBrush(grad)
    _rrect(p, bg_pad, bg_pad, bg_s, bg_s, r_bg)

    # ── Layout constants ──────────────────────────────────────────────────────
    margin   = s * 0.23          # outer margin — matches typical macOS icon padding
    board_x  = margin
    board_y  = margin * 1.1
    board_w  = s - margin * 2
    board_h  = s - board_y - margin * 0.9

    n   = 3
    gap = s * 0.035
    cw  = (board_w - gap * (n - 1)) / n   # column width
    ch  = board_h                           # column height
    r_c = s * 0.03                         # column corner radius (small = square-ish)

    col_accents = ["#52525b", "#3b82f6", "#22c55e"]
    col_bgs     = ["#1f1f23", "#141d2e", "#0f1e18"]

    for i, (accent, bg) in enumerate(zip(col_accents, col_bgs)):
        cx = board_x + i * (cw + gap)
        cy = board_y

        # Column body
        p.setBrush(QColor(bg))
        _rrect(p, cx, cy, cw, ch, r_c)

        # Top accent pill (only top corners rounded)
        bar_h = s * 0.032
        top_path = QPainterPath()
        top_path.addRoundedRect(QRectF(cx, cy, cw, bar_h + r_c), r_c, r_c)
        # Fill bottom half of that rounded rect to make flat bottom
        top_path.addRect(QRectF(cx, cy + bar_h, cw, r_c))
        p.setBrush(QColor(accent))
        p.drawPath(top_path)

        # Cards inside the column
        card_fracs = [0.18, 0.12, 0.15] if i == 0 else \
                     [0.22, 0.13]        if i == 1 else \
                     [0.16, 0.12, 0.10]

        strip_w  = s * 0.018
        r_card   = s * 0.025
        pad_x    = s * 0.025
        card_w   = cw - pad_x * 2
        card_y   = cy + bar_h + s * 0.03

        for frac in card_fracs:
            card_h = s * frac

            if card_y + card_h > cy + ch - pad_x:
                break

            # Card body
            p.setBrush(QColor("#27272a") if i == 0 else
                       QColor("#1e3a5f") if i == 1 else QColor("#14532d"))
            _rrect(p, cx + pad_x, card_y, card_w, card_h, r_card)

            # Left accent strip
            p.setBrush(QColor(accent))
            _rrect(p, cx + pad_x + s * 0.012, card_y + s * 0.012,
                   strip_w, card_h - s * 0.024, strip_w / 2)

            # Simulated text lines
            line_x = cx + pad_x + strip_w + s * 0.028
            line_w = card_w - strip_w - s * 0.05
            ly = card_y + s * 0.028
            for lw_frac, lh_frac in [(0.80, 0.020), (0.50, 0.014)]:
                if ly + s * lh_frac > card_y + card_h - s * 0.012:
                    break
                p.setBrush(QColor(accent + "44"))
                _rrect(p, line_x, ly, line_w * lw_frac, s * lh_frac, s * 0.007)
                ly += s * lh_frac + s * 0.014

            card_y += card_h + s * 0.022

    p.end()
    return QIcon(px)
