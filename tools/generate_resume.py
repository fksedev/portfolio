#!/usr/bin/env python3
"""Generate a modern client-ready resume PDF for Faizan Khaliq."""

from pathlib import Path

from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    HRFlowable,
    KeepTogether,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# ── Brand (aligned with portfolio) ──────────────────────────────────────────
INK = HexColor("#0B1220")
HEADING = HexColor("#0F172A")
MUTED = HexColor("#5B667A")
ACCENT = HexColor("#0284C7")
ACCENT_SOFT = HexColor("#E0F2FE")
LINE = HexColor("#E2E8F0")
CHIP_BG = HexColor("#F1F5F9")
PAGE_BG = HexColor("#FFFFFF")

PAGE_W, PAGE_H = A4
MARGIN_X = 16 * mm
MARGIN_Y = 14 * mm


class AccentBar(Flowable):
    def __init__(self, width, height=3):
        super().__init__()
        self.width = width
        self.height = height

    def draw(self):
        self.canv.setFillColor(ACCENT)
        self.canv.roundRect(0, 0, self.width, self.height, 1.5, fill=1, stroke=0)


class SectionTitle(Flowable):
    def __init__(self, text, width):
        super().__init__()
        self.text = text
        self._width = width
        self.height = 16

    def wrap(self, availWidth, availHeight):
        self._width = availWidth
        return availWidth, self.height

    def draw(self):
        c = self.canv
        c.setFillColor(ACCENT)
        c.roundRect(0, 4, 3, 10, 1, fill=1, stroke=0)
        c.setFillColor(HEADING)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(10, 5.5, self.text.upper())
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        text_w = c.stringWidth(self.text.upper(), "Helvetica-Bold", 10)
        c.line(14 + text_w, 8, self._width, 8)


class SkillChips(Flowable):
    def __init__(self, items, width, font_size=8):
        super().__init__()
        self.items = items
        self._width = width
        self.font_size = font_size
        self._rows = []
        self.height = 0

    def wrap(self, availWidth, availHeight):
        self._width = availWidth
        pad_x, pad_y, gap = 7, 4, 5
        rows, row, x = [], [], 0
        for item in self.items:
            w = self.canv.stringWidth(item, "Helvetica", self.font_size) + pad_x * 2 if hasattr(self, "canv") else len(item) * 4.2 + pad_x * 2
            # Approximate without canvas first
            w = len(item) * (self.font_size * 0.52) + pad_x * 2
            if row and x + w > availWidth:
                rows.append(row)
                row, x = [], 0
            row.append((item, w))
            x += w + gap
        if row:
            rows.append(row)
        self._rows = rows
        row_h = self.font_size + pad_y * 2 + 2
        self.height = max(1, len(rows)) * row_h + (len(rows) - 1) * 3 if rows else 0
        return availWidth, self.height

    def draw(self):
        c = self.canv
        pad_x, pad_y, gap = 7, 4, 5
        y = self.height
        row_h = self.font_size + pad_y * 2 + 2
        # re-measure with real canvas
        rows, row, x = [], [], 0
        for item in self.items:
            w = c.stringWidth(item, "Helvetica", self.font_size) + pad_x * 2
            if row and x + w > self._width:
                rows.append(row)
                row, x = [], 0
            row.append((item, w))
            x += w + gap
        if row:
            rows.append(row)

        for r in rows:
            y -= row_h
            x = 0
            for item, w in r:
                c.setFillColor(CHIP_BG)
                c.roundRect(x, y, w, row_h - 2, 3, fill=1, stroke=0)
                c.setFillColor(HEADING)
                c.setFont("Helvetica", self.font_size)
                c.drawString(x + pad_x, y + pad_y, item)
                x += w + gap
            y -= 3


def build_styles():
    base = getSampleStyleSheet()
    styles = {
        "name": ParagraphStyle(
            "Name",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=26,
            textColor=HEADING,
            spaceAfter=2,
        ),
        "role": ParagraphStyle(
            "Role",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=11,
            leading=14,
            textColor=ACCENT,
            spaceAfter=6,
        ),
        "contact": ParagraphStyle(
            "Contact",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12,
            textColor=MUTED,
            spaceAfter=0,
        ),
        "summary": ParagraphStyle(
            "Summary",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13,
            textColor=INK,
            alignment=TA_JUSTIFY,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.8,
            leading=12.2,
            textColor=INK,
            spaceAfter=1,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.6,
            leading=11.8,
            textColor=INK,
            leftIndent=8,
            bulletIndent=0,
            spaceBefore=0.5,
            spaceAfter=0.5,
        ),
        "job_title": ParagraphStyle(
            "JobTitle",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=12,
            textColor=HEADING,
            spaceAfter=0,
        ),
        "job_meta": ParagraphStyle(
            "JobMeta",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=11,
            textColor=MUTED,
            spaceAfter=2,
        ),
        "project_title": ParagraphStyle(
            "ProjectTitle",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=11.5,
            textColor=HEADING,
            spaceAfter=0,
        ),
        "project_meta": ParagraphStyle(
            "ProjectMeta",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.8,
            leading=10.5,
            textColor=ACCENT,
            spaceAfter=1,
        ),
        "project_desc": ParagraphStyle(
            "ProjectDesc",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.3,
            leading=11.5,
            textColor=INK,
            spaceAfter=4,
        ),
        "stat": ParagraphStyle(
            "Stat",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=14,
            textColor=ACCENT,
            alignment=TA_CENTER,
        ),
        "stat_label": ParagraphStyle(
            "StatLabel",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.2,
            leading=9,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
        "footer": ParagraphStyle(
            "Footer",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=10,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
        "subgroup": ParagraphStyle(
            "Subgroup",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10.5,
            textColor=MUTED,
            spaceBefore=3,
            spaceAfter=2,
        ),
    }
    return styles


def bullet(text, styles):
    return Paragraph(f"•  {text}", styles["bullet"])


def job_block(title, company, dates, points, styles):
    items = [
        Paragraph(title, styles["job_title"]),
        Paragraph(f"{company}  ·  {dates}", styles["job_meta"]),
    ]
    for p in points:
        items.append(bullet(p, styles))
    items.append(Spacer(1, 6))
    return KeepTogether(items)


def project_block(name, tags, desc, styles):
    return KeepTogether([
        Paragraph(name, styles["project_title"]),
        Paragraph(tags, styles["project_meta"]),
        Paragraph(desc, styles["project_desc"]),
    ])


def add_page_decor(canvas, doc):
    canvas.saveState()
    # top accent strip
    canvas.setFillColor(ACCENT)
    canvas.rect(0, PAGE_H - 4, PAGE_W, 4, fill=1, stroke=0)
    # bottom thin line
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN_X, 10 * mm, PAGE_W - MARGIN_X, 10 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN_X, 7 * mm, "Faizan Khaliq  ·  Senior Flutter Developer")
    canvas.drawRightString(PAGE_W - MARGIN_X, 7 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(output_path: Path):
    styles = build_styles()
    content_w = PAGE_W - MARGIN_X * 2

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=MARGIN_X,
        rightMargin=MARGIN_X,
        topMargin=MARGIN_Y + 2 * mm,
        bottomMargin=16 * mm,
        title="Faizan Khaliq — Senior Flutter Developer Resume",
        author="Faizan Khaliq",
        subject="Client resume — Flutter, Firebase, iOS & Android",
    )

    story = []

    # ── Header ──────────────────────────────────────────────────────────────
    story.append(Paragraph("FAIZAN KHALIQ", styles["name"]))
    story.append(Paragraph("Senior Flutter Mobile App Developer  ·  iOS · Android · Web", styles["role"]))
    story.append(
        Paragraph(
            "fksedev@gmail.com  ·  +92 316 588 9996  ·  Rawalpindi, Pakistan<br/>"
            "Portfolio: fksedev.github.io/portfolio  ·  "
            "Upwork · LinkedIn · GitHub: fksedev",
            styles["contact"],
        )
    )
    story.append(Spacer(1, 8))
    story.append(AccentBar(content_w, 2.5))
    story.append(Spacer(1, 10))

    # ── Stats strip ─────────────────────────────────────────────────────────
    stats = [
        [Paragraph("8+", styles["stat"]), Paragraph("30+", styles["stat"]),
         Paragraph("5.0", styles["stat"]), Paragraph("$25/hr", styles["stat"])],
        [Paragraph("Years Experience", styles["stat_label"]),
         Paragraph("Apps Launched", styles["stat_label"]),
         Paragraph("Client Rating", styles["stat_label"]),
         Paragraph("Starting Rate", styles["stat_label"])],
    ]
    stat_table = Table(stats, colWidths=[content_w / 4.0] * 4)
    stat_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT_SOFT),
        ("BOX", (0, 0), (-1, -1), 0, white),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
        ("TOPPADDING", (0, 1), (-1, 1), 0),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(stat_table)
    story.append(Spacer(1, 12))

    # ── Profile ─────────────────────────────────────────────────────────────
    story.append(SectionTitle("Professional Profile", content_w))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "I help startups and growing businesses transform ideas into high-performance Flutter apps "
        "for iOS and Android — fast to launch, easy to scale, and built to last. With 8+ years of "
        "experience and 30+ successful app launches, I deliver clean architecture, secure Firebase "
        "backends, modern UI/UX, and production-ready App Store &amp; Play Store releases. "
        "Not just screens — maintainable systems ready for long-term growth.",
        styles["summary"],
    ))
    story.append(Spacer(1, 8))

    # ── Core strengths ──────────────────────────────────────────────────────
    story.append(SectionTitle("What Clients Hire Me For", content_w))
    story.append(Spacer(1, 6))
    strengths = [
        ["Startup MVP Delivery", "Marketplace & Multi-vendor Platforms"],
        ["SaaS / Subscriptions & Payments", "On-demand (Delivery, Booking, Ride)"],
        ["Firebase Backends & Real-time Apps", "App Store & Play Store Launch"],
    ]
    strength_paras = [
        [Paragraph(f"<b>•</b>  {a}", styles["body"]), Paragraph(f"<b>•</b>  {b}", styles["body"])]
        for a, b in strengths
    ]
    st = Table(strength_paras, colWidths=[content_w / 2.0] * 2)
    st.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    story.append(st)
    story.append(Spacer(1, 10))

    # ── Skills ──────────────────────────────────────────────────────────────
    story.append(SectionTitle("Technical Skills", content_w))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Development", styles["subgroup"]))
    story.append(SkillChips([
        "Flutter (iOS, Android, Web)", "Dart", "Clean Architecture",
        "Bloc", "Riverpod", "Provider", "GetX", "UI Animations", "Performance",
    ], content_w))
    story.append(Paragraph("Backend & APIs", styles["subgroup"]))
    story.append(SkillChips([
        "Firebase Auth", "Firestore", "Cloud Functions", "FCM",
        "REST APIs", "Real-time Chat", "Live Sync",
    ], content_w))
    story.append(Paragraph("Integrations & Delivery", styles["subgroup"]))
    story.append(SkillChips([
        "Stripe Payments", "In-App Purchases", "Google Maps", "Geolocation",
        "Social Login", "App Store", "Google Play", "CI/CD", "Code Review",
    ], content_w))
    story.append(Spacer(1, 10))

    # ── Experience ──────────────────────────────────────────────────────────
    story.append(SectionTitle("Experience", content_w))
    story.append(Spacer(1, 6))

    story.append(job_block(
        "Senior Flutter App Developer — Freelance",
        "Upwork · Freelancer.com · Direct clients",
        "Jul 2023 – Present",
        [
            "End-to-end Flutter development for startups and businesses: MVPs, marketplaces, SaaS, and on-demand apps.",
            "Firebase authentication, Firestore, Cloud Functions, push notifications, and real-time features.",
            "Feature enhancements, performance optimization, bug fixes, and App Store / Play Store deployments.",
            "Consistent 5-star client feedback for communication, reliability, and production-ready delivery.",
        ],
        styles,
    ))
    story.append(job_block(
        "Android + Flutter Developer",
        "Innvente",
        "Apr 2018 – Jun 2023",
        [
            "Built and maintained production Android &amp; Flutter apps with modern UI and REST/Firebase integrations.",
            "Owned full lifecycle: design implementation, features, QA, bug fixes, and store releases for client projects.",
            "Delivered booking, social, eCommerce, parking, dialer, and service marketplace experiences.",
        ],
        styles,
    ))
    story.append(job_block(
        "Android Application Developer",
        "GrayStork",
        "Oct 2017 – Apr 2018",
        [
            "Complete Android app lifecycle — design, enhancements, bug fixing, and Google Play publishing.",
        ],
        styles,
    ))
    story.append(job_block(
        "Software Development Intern",
        "Iplex · FHA · earlier roles",
        "2016 – 2017",
        [
            "Android development foundation, client communication, and early product delivery experience.",
        ],
        styles,
    ))

    # ── Selected portfolio projects ─────────────────────────────────────────
    story.append(SectionTitle("Selected Portfolio Projects", content_w))
    story.append(Spacer(1, 6))

    projects = [
        ("Sentimeter Node", "Feedback · Flutter · Firebase · Analytics",
         "Customer feedback and sentiment analytics platform — live CX dashboards, surveys, and insight visualization. Live on Google Play."),
        ("MLS Connect", "Real Estate · Flutter · REST API · Maps",
         "Real estate platform connecting agents, buyers, and property listings with live MLS data sync and map-based discovery. Live on Google Play."),
        ("Core Direction", "Health & Wellness · Flutter · Firebase · iOS",
         "Health and wellness app with personalized fitness tracking, goals, and engagement. Available on the App Store."),
        ("edX", "Education · Flutter · Video LMS",
         "Production education experience with course catalog and video learning patterns for large-scale learner traffic on Google Play."),
        ("Goally", "Kids Education · Flutter · Firebase",
         "Kids-focused routines and learning UX with parent workflows and Firebase-backed engagement features."),
        ("Flyereats & Daadi’s Kitchen", "Food Delivery · Flutter · Multi-app · Firebase",
         "On-demand food platforms — buyer, driver/manager flows, order lifecycle, and shared Flutter core patterns for multi-app ecosystems."),
        ("Salt & Ktha", "eCommerce / Consumer · Flutter · iOS",
         "Commerce and consumer mobile experiences with brand-aligned UI, payments-ready flows, and App Store delivery."),
        ("Rehab App", "Rehab & Wellness · Flutter · iOS",
         "Wellness journey app with structured session UI, progress patterns, and iOS-oriented design polish."),
    ]
    for name, tags, desc in projects:
        story.append(project_block(name, tags, desc, styles))

    story.append(Spacer(1, 4))
    story.append(SectionTitle("Earlier Notable Apps", content_w))
    story.append(Spacer(1, 5))
    story.append(Paragraph(
        "Wyth (car booking) · Audio Ebook · MyPractice (field services) · NewPort Parking · "
        "Fotu eCommerce · Wowitel dialer (VoIP, Firebase chat, IAP) · Rope chat · TakeMe rider/driver · "
        "CartoonMania · Classified Ads — full lifecycle design, development, integrations, and QA.",
        styles["body"],
    ))
    story.append(Spacer(1, 10))

    # ── Education & languages ───────────────────────────────────────────────
    story.append(SectionTitle("Education & Languages", content_w))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "<b>BS Software Engineering</b> — APCOMS (Affiliated with UET)  ·  CGPA 3.58 / 4.00",
        styles["body"],
    ))
    story.append(Paragraph(
        "<b>Languages:</b> English (Fluent)  ·  Urdu (Native)",
        styles["body"],
    ))
    story.append(Spacer(1, 10))

    # ── Why work together ───────────────────────────────────────────────────
    story.append(SectionTitle("Why Work With Me", content_w))
    story.append(Spacer(1, 5))
    why = [
        "Scalable Flutter architecture (Bloc, Riverpod, Provider, GetX) — not throwaway MVP code.",
        "Secure Firebase backends, REST integrations, payments, maps, and push notification delivery.",
        "Fast communication, clear milestones, and client-ready App Store / Play Store handoff.",
        "Available for new projects — end-to-end builds, upgrades, bug fixes, and long-term support.",
    ]
    for w in why:
        story.append(bullet(w, styles))

    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=0.6, color=LINE, spaceBefore=0, spaceAfter=6))
    story.append(Paragraph(
        "Let’s build your next Flutter app.  ·  fksedev@gmail.com  ·  fksedev.github.io/portfolio",
        styles["footer"],
    ))

    doc.build(story, onFirstPage=add_page_decor, onLaterPages=add_page_decor)
    return output_path


def main():
    out_dir = Path("/Users/faizankhaliq/Documents/Portfolio")
    out_dir.mkdir(parents=True, exist_ok=True)
    primary = out_dir / "Faizan_Khaliq_Resume_2026_Client.pdf"
    # Also copy-friendly name in workspace
    workspace_copy = Path("/Users/faizankhaliq/Documents/Github/portfolio") / "Faizan_Khaliq_Resume_2026_Client.pdf"

    path = build_pdf(primary)
    try:
        workspace_copy.write_bytes(path.read_bytes())
    except Exception:
        pass

    print(f"Created: {path}")
    print(f"Size: {path.stat().st_size:,} bytes")
    try:
        print(f"Also: {workspace_copy}")
    except Exception:
        pass


if __name__ == "__main__":
    main()
