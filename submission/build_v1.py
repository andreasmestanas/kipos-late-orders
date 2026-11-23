"""Builds Team 3's first-version PDF. Figures come from analysis/cost_benefit.md
and analysis/second_analysis_findings.md (data snapshot: 21 Nov 2026).
Run: <python with reportlab> project/submission/build_v1.py
"""
import os
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Kipos_Team3_Recommendation_v1.pdf")
F = "/System/Library/Fonts/Supplemental/"
pdfmetrics.registerFont(TTFont("A", F + "Arial.ttf"))
pdfmetrics.registerFont(TTFont("AB", F + "Arial Bold.ttf"))
pdfmetrics.registerFont(TTFont("AI", F + "Arial Italic.ttf"))
pdfmetrics.registerFontFamily("A", normal="A", bold="AB", italic="AI", boldItalic="AB")

INK, MUTED, RULE = HexColor("#1B2733"), HexColor("#566573"), HexColor("#D5DBE1")
NAVY, PALE, ORANGE, PEACH = HexColor("#1F4E79"), HexColor("#EAF1F7"), HexColor("#C2570C"), HexColor("#FCEBDD")
BAR = HexColor("#9DB7CE")
TOTAL = 5
PW, PH = A4
M = 46
W = PW - 2 * M

body = ParagraphStyle("b", fontName="A", fontSize=9.4, leading=12.7, textColor=INK)
small = ParagraphStyle("s", parent=body, fontSize=7.9, leading=10.2, textColor=MUTED)
cell = ParagraphStyle("c", parent=body, fontSize=8, leading=10)
head = ParagraphStyle("hd", parent=cell, fontName="AB", textColor=white)
h1 = ParagraphStyle("h1", parent=body, fontName="AB", fontSize=18, leading=22, textColor=NAVY)
h2 = ParagraphStyle("h2", parent=body, fontName="AB", fontSize=11, leading=14, textColor=NAVY)
bullet = ParagraphStyle("bl", parent=body, leftIndent=10, bulletIndent=0)


def para(c, text, y, style=body, x=M, w=W, after=5, bul=False):
    p = Paragraph(text, style, bulletText="•" if bul else None)
    _, h = p.wrap(w, 1000)
    p.drawOn(c, x, y - h)
    return y - h - after


def table(c, rows, widths, y, x=M, highlight=()):
    data = [[Paragraph(str(v), head if r == 0 else cell) for v in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths)
    st = [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("LINEBELOW", (0, 1), (-1, -1), .4, RULE), ("TOPPADDING", (0, 0), (-1, -1), 2.6),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8), ("LEFTPADDING", (0, 0), (-1, -1), 4),
          ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    st += [("BACKGROUND", (0, r), (-1, r), PALE) for r in highlight]
    t.setStyle(TableStyle(st))
    _, h = t.wrap(sum(widths), 1000)
    t.drawOn(c, x, y - h)
    return y - h - 8


def footer(c, n, width=PW):
    c.setFont("A", 7.4)
    c.setFillColor(MUTED)
    c.drawString(M if width == PW else 24, 22, "Kipos Home late orders · Team 3, ΔΕΔ347 · Version 1, 24 Nov 2026 · Data: 1 Sep to 21 Nov 2026")
    c.drawRightString(width - (M if width == PW else 24), 22, f"Page {n} of {TOTAL}")


def stat(c, x, y, w, big, label):
    c.setFillColor(PALE)
    c.roundRect(x, y - 54, w, 54, 4, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.setFont("AB", 14.5)
    c.drawString(x + 7, y - 21, big)
    p = Paragraph(label, ParagraphStyle("x", parent=small, fontSize=7.5, leading=9.2))
    _, h = p.wrap(w - 13, 40)
    p.drawOn(c, x + 7, y - 27 - h)


def cause_chart(c, y):
    rows = [("Bank transfer wait", 42.1), ("Slow courier trip", 15.6), ("Missed 15:00 pickup", 13.1),
            ("Big items (transport company)", 12.6), ("Other failed delivery", 8.2),
            ("Slow phone or Viber entry", 4.5), ("Wrong phone number", 4.0)]
    x0, maxw, rh = M + 142, W - 142 - 38, 16.5
    for i, (name, v) in enumerate(rows):
        yy = y - i * rh - 12
        c.setFillColor(INK)
        c.setFont("A", 8.4)
        c.drawRightString(x0 - 7, yy + 1, name)
        c.setFillColor(NAVY if i == 0 else BAR)
        c.roundRect(x0, yy - 2.5, maxw * v / 42.1, 11, 2, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("AB" if i == 0 else "A", 8.4)
        c.drawString(x0 + maxw * v / 42.1 + 5, yy + 1, f"{v:.1f}%")
    return y - len(rows) * rh - 5


def page1(c):
    y = PH - 42
    y = para(c, "Late orders at Kipos Home: recommendation", y, h1, after=2)
    y = para(c, "<b>From:</b> Team 3, ΔΕΔ347 &nbsp;·&nbsp; <b>First version:</b> 24 November 2026 &nbsp;·&nbsp; <b>Data:</b> 1 Sep to 21 Nov 2026", y, small, after=9)
    box = Paragraph("<b>Our recommendation:</b> make three small process changes now. <b>Check the bank at 14:00</b>, <b>read phone numbers back</b>, and <b>show honest delivery times for big items</b>. Do not pay for the 17:00 pickup or a van yet.", ParagraphStyle("r", parent=body, fontSize=10.3, leading=14, textColor=INK))
    _, h = box.wrap(W - 22, 200)
    c.setFillColor(PEACH)
    c.roundRect(M, y - h - 14, W, h + 14, 4, stroke=0, fill=1)
    c.setFillColor(ORANGE)
    c.rect(M, y - h - 14, 3, h + 14, stroke=0, fill=1)
    box.drawOn(c, M + 12, y - h - 7)
    y -= h + 23
    gap, sw = 7, (W - 21) / 4
    stat(c, M, y, sw, "19.9% → 14.4%", "October late share if the changes had been in place")
    stat(c, M + sw + gap, y, sw, "about 65", "fewer late orders a month (likely 47 to 85)")
    stat(c, M + 2 * (sw + gap), y, sw, "€27.50", "monthly cost, with about €27.30 saved in repeat deliveries")
    stat(c, M + 3 * (sw + gap), y, sw, "+€924", "estimated gain in year 1 (likely €248 to €1,686)")
    y -= 68
    y = para(c, "The problem", y, h2, after=3)
    y = para(c, "The website promises <b>delivery in 1–2 working days anywhere in Cyprus</b>. In October, <b>239 of 1,203 delivered orders (19.9%) missed that promise</b>. September was 17.4%. For orders placed on 1–11 November the figure is about 25%, but this is provisional (likely 22–29%). About 79% of the rise since September comes from more bank transfer and big-item orders, which are late far more often (61% and 100% in October, against 7.5% for other orders).", y)
    y = para(c, "Doing nothing costs an estimated <b>€4,460 a year</b> (likely €2,230 to €6,970) in repeat deliveries, staff time and lost future orders.", y, after=9)
    y = para(c, "Why orders are late", y, h2, after=2)
    y = para(c, "<b>Share of October's 239 late orders by cause.</b> When an order had several causes, its credit was shared between them.", y, small, after=2)
    y = cause_chart(c, y)
    y -= 4
    y = para(c, "<b>Bank transfers miss the truck.</b> The courier collects at about 15:09, but accounts confirms transfers at about 16:19. All 612 confirmations came after 15:00, so a paid order normally waits until the next day.", y, bullet, bul=True, after=3)
    y = para(c, "<b>Big items cannot meet the promise.</b> The transport company collects only on Tuesdays and Thursdays, and these orders take 3 to 7 working days. The website does not warn customers.", y, bullet, bul=True, after=3)
    y = para(c, "<b>Wrong numbers come only from typed orders.</b> All 33 corrected numbers were on phone or Viber orders, and 25 of the 29 delivered were late.", y, bullet, bul=True, after=3)
    y = para(c, "<b>The courier is part of the story, but not the main part.</b> Slow trips and other failed deliveries are up to about 24% of October lateness. Slow trips cluster in seven remote towns, where 67% of parcels are slow, against 3.6% elsewhere.", y, bullet, bul=True, after=3)
    footer(c, 1)
    c.showPage()


def page2(c):
    y = PH - 42
    y = para(c, "What we recommend", y, h2, after=4)
    y = table(c, [["Change", "Who", "What happens", "Late orders avoided a month", "Cost a month"],
                  ["1. Bank check at 14:00", "Accounts", "Confirm transfers before the 15:00 pickup, so paid orders can be packed the same day.", "59", "€0 if it fits existing hours"],
                  ["2. Read phone numbers back", "Phone and Viber desk", "Repeat the delivery number to the customer before saving the order.", "6", "€20, saves €27.30"],
                  ["3. Honest big-item times", "Web developer", "Show 3–7 working days on the 9 big products.", "0 real, but the promise becomes true", "€7.50 (€90 once, over 12 months)"]],
              [112, 68, 180, 73, 70], y, highlight=(1, 2, 3))
    y = para(c, "Options we considered", y, h2, after=4)
    y = table(c, [["Option", "Late orders avoided a month", "Cost a month", "Decision"],
                  ["<b>The three changes above</b>", "<b>65</b>", "<b>€27.50</b>", "<b>Do now</b>"],
                  ["Retail card payment link", "5 more (about 22 on its own)", "€29", "Backup if 14:00 is impossible"],
                  ["Phone and Viber order form", "5 more", "€37.50 in year 1", "Wait"],
                  ["17:00 courier pickup", "23 more", "€180", "Wait: needs 1 kept order per 2 late orders prevented"],
                  ["Van for Limassol and Nicosia", "about 50 on its own", "€2,550, less €4.50 per parcel carried", "Wait: breaks even at 567 parcels a month (28 a working day), so test a real route first"]],
              [150, 110, 105, 138], y, highlight=(1,))
    y = para(c, "The money", y, h2, after=3)
    y = para(c, "On cash alone the three changes roughly <b>pay for themselves</b>. The rest of the gain depends on customers staying, which is our least certain number.", y, after=4)
    y = table(c, [["Year 1 estimate", "Amount", "How sure are we?"],
                  ["Fewer repeat deliveries", "+€328", "Fairly sure: uses the €3 cost from accounts"],
                  ["Less staff time on complaints", "+€250", "Medium: assumes 3 minutes a chat at €10 an hour"],
                  ["Sales kept from returning customers", "+€676", "Least sure: 0.055 future orders lost per late order (range 0 to 0.117)"],
                  ["Cost of the three changes", "−€330", "Read-back and wording costs are our assumptions"],
                  ["<b>Net gain, year 1</b>", "<b>+€924</b>", "<b>Likely €248 to €1,686. About €1,014 a year after that</b>"]],
              [185, 58, 260], y, highlight=(5,))
    y = para(c, "What could change our answer", y, h2, after=3)
    y = para(c, "<b>Accounts' hours.</b> The log only shows accounts working from about 15:40 to 17:00. We assume a 14:00 check fits the existing 20 hours. If it needs €100 a month extra pay, year 1 falls to about −€276. The retail card link (€29 a month) is the backup.", y, bullet, bul=True, after=3)
    y = para(c, "<b>When bank payments arrive.</b> The data does not show this, so the 14:00 benefit in October could be anywhere from 39 to 72 orders.", y, bullet, bul=True, after=3)
    y = para(c, "<b>The value of a kept customer.</b> If a late order loses more future sales than we estimate, the larger options start to pay back.", y, bullet, bul=True, after=8)
    y = para(c, "How to start and how to know it worked", y, h2, after=3)
    y = para(c, "<b>Week 1:</b> move the bank check and start read-back. <b>Week 2:</b> update the big-item wording. <b>After four weeks:</b> compare the late share, the transfers handed to the courier on the day they are confirmed (today 0 of the 235 packed in time that day), and the wrong-number fixes. If transfers have not improved, add the retail card link next.", y)
    footer(c, 2)
    c.showPage()


LANES = ["Customer", "Phone and\nViber desk", "Shop\nsystem", "Accounts", "Warehouse", "Transport\ncompany", "Akti\nCourier"]
LW, LX, LT, LH, COLW = 58, 24, 534, 65, (842 - 48 - 58) / 9
BW, BH = 72, 37


def cx(col): return LX + LW + COLW * (col + .5)
def cy(lane): return LT - LH * (lane + .5)


def lanes(c, title, sub):
    c.setFillColor(NAVY)
    c.setFont("AB", 15)
    c.drawString(24, 563, title)
    c.setFillColor(MUTED)
    c.setFont("A", 8.8)
    c.drawString(24, 548, sub)
    for i, name in enumerate(LANES):
        y = LT - LH * (i + 1)
        c.setFillColor(HexColor("#F7F9FA") if i % 2 == 0 else white)
        c.rect(LX, y, 842 - 48, LH, stroke=0, fill=1)
        c.setFillColor(NAVY)
        c.rect(LX, y, LW, LH, stroke=0, fill=1)
        c.setStrokeColor(white)
        c.line(LX, y, LX + LW, y)
        c.setFillColor(white)
        c.setFont("AB", 7.6)
        parts = name.split("\n")
        for j, part in enumerate(parts):
            c.drawCentredString(LX + LW / 2, y + LH / 2 - 3 + (len(parts) - 1) * 4.5 - j * 9, part)
    c.setStrokeColor(RULE)
    c.rect(LX, LT - LH * len(LANES), 842 - 48, LH * len(LANES), stroke=1, fill=0)


def node(c, col, lane, text, hot=False, new=False):
    x, y = cx(col) - BW / 2, cy(lane) - BH / 2
    c.setFillColor(PEACH if hot or new else white)
    c.setStrokeColor(ORANGE if hot or new else NAVY)
    c.setLineWidth(1.5 if hot or new else .8)
    c.roundRect(x, y, BW, BH, 4, stroke=1, fill=1)
    st = ParagraphStyle("n", fontName="A", fontSize=6.7, leading=7.9, alignment=TA_CENTER, textColor=INK)
    p = Paragraph(text, st)
    _, h = p.wrap(BW - 5, BH)
    p.drawOn(c, x + 2.5, cy(lane) - h / 2)


def gate(c, col, lane, text):
    x, y, r = cx(col), cy(lane), 24
    path = c.beginPath()
    path.moveTo(x, y + r); path.lineTo(x + r + 8, y); path.lineTo(x, y - r); path.lineTo(x - r - 8, y); path.close()
    c.setFillColor(white); c.setStrokeColor(NAVY); c.setLineWidth(.8)
    c.drawPath(path, stroke=1, fill=1)
    p = Paragraph(text, ParagraphStyle("g", fontName="AB", fontSize=6.4, leading=7.4, alignment=TA_CENTER, textColor=INK))
    _, h = p.wrap(42, 30)
    p.drawOn(c, x - 21, y - h / 2)


def arrow(c, pts, label=None, lp=None):
    c.setStrokeColor(MUTED); c.setFillColor(MUTED); c.setLineWidth(.8)
    for a, b in zip(pts, pts[1:]):
        c.line(a[0], a[1], b[0], b[1])
    (a, b), s = (pts[-2], pts[-1]), 4
    dx, dy = (b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1])
    path = c.beginPath()
    path.moveTo(b[0], b[1])
    path.lineTo(b[0] - dx * s * 1.5 - dy * s * .8, b[1] - dy * s * 1.5 - dx * s * .8)
    path.lineTo(b[0] - dx * s * 1.5 + dy * s * .8, b[1] - dy * s * 1.5 + dx * s * .8)
    path.close()
    c.drawPath(path, stroke=0, fill=1)
    if label:
        tw = pdfmetrics.stringWidth(label, "AI", 6.5)
        c.setFillColor(white); c.rect(lp[0] - 1.5, lp[1] - 1.7, tw + 3, 8.2, stroke=0, fill=1)
        c.setFillColor(MUTED); c.setFont("AI", 6.5); c.drawString(lp[0], lp[1], label)


def badge(c, col, lane, n):
    x, y = cx(col) + BW / 2 - 1, cy(lane) + BH / 2 - 1
    c.setFillColor(ORANGE); c.setStrokeColor(white); c.setLineWidth(1)
    c.circle(x, y, 6.2, stroke=1, fill=1)
    c.setFillColor(white); c.setFont("AB", 7.2); c.drawCentredString(x, y - 2.5, str(n))


def flow(c):
    h, v = BW / 2, BH / 2
    arrow(c, [(cx(0), cy(0) - v), (cx(0), cy(2)), (cx(2) - 32, cy(2))])
    arrow(c, [(cx(1), cy(0) - v), (cx(1), cy(1) + v)])
    arrow(c, [(cx(1), cy(1) - v), (cx(1), cy(2) + .1), (cx(2) - 32, cy(2) + .1)])
    arrow(c, [(cx(2) + 32, cy(2)), (cx(3), cy(2)), (cx(3), cy(0) - v)], "transfer", (cx(2) + 35, cy(2) + 3))
    arrow(c, [(cx(3) + h, cy(0)), (cx(4), cy(0)), (cx(4), cy(3) + v)])
    arrow(c, [(cx(2), cy(2) - 24), (cx(2), cy(4)), (cx(4) - h, cy(4))], "card or cash on delivery", (cx(2) + 4, cy(4) + 3))
    arrow(c, [(cx(4), cy(3) - v), (cx(4), cy(4) + v)])
    arrow(c, [(cx(4) + h, cy(4)), (cx(5) - h, cy(4))])
    arrow(c, [(cx(5) + h, cy(4)), (cx(6) - 32, cy(4))])
    arrow(c, [(cx(6) + 32, cy(4)), (cx(7), cy(4)), (cx(7), cy(5) + v)], "big item", (cx(6) + 34, cy(4) + 3))
    arrow(c, [(cx(6), cy(4) - 24), (cx(6), cy(6) + v)], "normal", (cx(6) + 3, cy(5) + 8))
    arrow(c, [(cx(6) + h, cy(6)), (cx(7) - h, cy(6))])
    arrow(c, [(cx(7) + h, cy(6)), (cx(8) - 32, cy(6))])
    arrow(c, [(cx(7) + h, cy(5)), (cx(8), cy(5))])
    arrow(c, [(cx(8), cy(6) + 24), (cx(8), cy(0) - v)], "delivered", (cx(8) + 3, cy(3)))
    yb = cy(6) - 29
    c.setStrokeColor(MUTED); c.setLineWidth(.8)
    arrow(c, [(cx(8), cy(6) - 24), (cx(8), yb), (cx(7), yb), (cx(7), cy(6) - v)], "failed: try again or return", (cx(7) + 5, yb + 2))


def page3(c):
    c.setPageSize(landscape(A4))
    lanes(c, "Appendix A. How an order moves today", "Current process, drawn from the event log (21 Nov 2026). Orange boxes with numbers are where orders lose time.")
    node(c, 0, 0, "Orders on the website")
    node(c, 1, 0, "Orders by phone or Viber")
    node(c, 3, 0, "Pays by bank transfer")
    node(c, 8, 0, "<b>Receives order</b>")
    node(c, 1, 1, "Types order in<br/>(2.5 h phone, 15.5 h Viber)", hot=True)
    gate(c, 2, 2, "How is it paid?")
    node(c, 4, 3, "Checks bank and confirms at about <b>16:19</b>", hot=True)
    node(c, 4, 4, "Picks items")
    node(c, 5, 4, "Packs parcel")
    gate(c, 6, 4, "Big item?")
    node(c, 7, 5, "Collects Tue and Thu, 3–7 working days", hot=True)
    node(c, 6, 6, "Collects at about <b>15:09</b>", hot=True)
    node(c, 7, 6, "Out for delivery")
    gate(c, 8, 6, "Delivered?")
    flow(c)
    badge(c, 1, 1, 1); badge(c, 4, 3, 2); badge(c, 6, 6, 3); badge(c, 7, 5, 4)
    y = 62
    c.setFillColor(INK); c.setFont("A", 7.7)
    c.drawString(24, y, "1  Slow entry and wrong numbers (33 orders needed a fix).    2  Transfers are confirmed after the courier has left.    3  Anything packed after about 14:46 waits a day.")
    c.drawString(24, y - 11, "4  Big items cannot meet the 1–2 day promise.    Failed deliveries: 164 orders (4.9%); 80.5% of those delivered were late, against 14.6% of courier orders with no failure.")
    footer(c, 3, 842)
    c.showPage()


def page4(c):
    c.setPageSize(landscape(A4))
    lanes(c, "Appendix B. How an order would move after the three changes", "Proposed process. Only the three numbered orange boxes are different, so no new staff, vehicle or courier contract is needed.")
    node(c, 0, 0, "Orders on website, <b>sees 3–7 days for big items</b>", new=True)
    node(c, 1, 0, "Orders by phone or Viber")
    node(c, 3, 0, "Pays by bank transfer")
    node(c, 8, 0, "<b>Receives order</b>")
    node(c, 1, 1, "Types order in and <b>reads phone number back</b>", new=True)
    gate(c, 2, 2, "How is it paid?")
    node(c, 4, 3, "<b>Checks bank at 14:00</b> and confirms what has landed", new=True)
    node(c, 4, 4, "Picks items")
    node(c, 5, 4, "Packs parcel")
    gate(c, 6, 4, "Big item?")
    node(c, 7, 5, "Collects Tue and Thu, 3–7 working days")
    node(c, 6, 6, "Collects at about 15:09")
    node(c, 7, 6, "Out for delivery")
    gate(c, 8, 6, "Delivered?")
    flow(c)
    for col, lane, n in ((0, 0, 3), (1, 1, 2), (4, 3, 1)):
        badge(c, col, lane, n)
    y = 62
    c.setFillColor(INK); c.setFont("A", 7.7)
    c.drawString(24, y, "CHANGED:  1  Bank check moves to 14:00.    2  Phone number is read back.    3  Website shows the real time for big items.")
    c.drawString(24, y - 11, "Money that lands after the 14:00 check is confirmed at the next check, so those orders still leave a day later. This is one reason the estimate is about 65 fewer late orders a month, not all of them.")
    footer(c, 4, 842)
    c.showPage()


def page5(c):
    c.setPageSize(A4)
    y = PH - 42
    y = para(c, "Appendix C. Method, assumptions and open points", y, ParagraphStyle("a", parent=h1, fontSize=15, leading=19), after=7)
    y = para(c, "How we measured", y, h2, after=3)
    y = para(c, "An order is <b>late</b> if it is delivered after the end of the 2nd working day following the order date. Times are in Cyprus time. Working days are Monday to Friday, except the 1 and 28 October holidays. We count delivered orders only and exclude the test customer. The data covers 1 September to 21 November 2026: 3,375 orders, of which 3,084 were delivered and 598 late. The benefit figures replay the real September and October orders with each change applied, counting each order once.", y, after=9)
    y = para(c, "Assumptions", y, h2, after=4)
    y = table(c, [["Assumption", "Value", "Source", "If it is wrong"],
                  ["14:00 check fits existing hours", "€0 extra", "Our assumption", "At €100 a month, year 1 is about −€276"],
                  ["When bank money lands", "Evenly through banking hours", "Our assumption", "October benefit is 39 to 72 orders"],
                  ["Read-back success", "70% of wrong numbers", "Our assumption", "Fewer repeat deliveries saved"],
                  ["Read-back cost", "€20 a month", "Our assumption", "Small effect on the result"],
                  ["Big-item wording", "€90 once (2 developer hours)", "€45 an hour from accounts; hours assumed", "Small effect on the result"],
                  ["Profit per kept order", "€15.80 (€20.30 margin less €4.50 courier)", "Accounts' note", "At €20.30, the gain is larger"],
                  ["Future orders lost per late order", "0.055 within 30 days (0 to 0.117)", "Estimated from repeat orders", "Largest uncertainty; about zero at 45 days"],
                  ["Staff time per complaint chat", "3 minutes at €10 an hour", "Time assumed; rate from accounts", "Changes the €250 staff saving"]],
              [140, 130, 110, 123], y)
    y = para(c, "Open points the data cannot settle", y, h2, after=3)
    y = para(c, "<b>57 orders have no delivery record</b> 10 to 78 days after going out (€4,204, of which €3,798 was prepaid). We left them out of the late share. If all were late, October would be 22.0%. The shop should ask the courier for proof of delivery.", y, bullet, bul=True, after=3)
    y = para(c, "<b>13 of those are cash on delivery</b> (€406). The data cannot show whether the courier handed that cash over.", y, bullet, bul=True, after=3)
    y = para(c, "<b>10 pairs of orders share a tracking number.</b> In 5 pairs a transfer was confirmed on both, so the shop should check for double payment.", y, bullet, bul=True, after=3)
    y = para(c, "<b>Phone recordings are a sample.</b> Only 281 calls have recordings, so we use them for reasons and examples, not for totals.", y, bullet, bul=True, after=9)
    y = para(c, "What we will review before the final version", y, h2, after=3)
    y = para(c, "This first version is our baseline for the final presentation on 4 December.", y, after=3)
    y = para(c, "Re-measure November, because many of its orders had not been delivered by 21 November.", y, bullet, bul=True, after=2)
    y = para(c, "Update the dashboard submitted with this version so it shows the newest data.", y, bullet, bul=True, after=2)
    y = para(c, "Update these diagrams and record any figure that changes, with the reason.", y, bullet, bul=True, after=2)
    footer(c, 5)
    c.showPage()


c = canvas.Canvas(OUT, pagesize=A4)
c.setTitle("Late orders at Kipos Home: recommendation (version 1)")
c.setAuthor("Team 3, ΔΕΔ347")
page1(c); page2(c); page3(c); page4(c); page5(c)
c.save()
print(OUT, os.path.getsize(OUT))
