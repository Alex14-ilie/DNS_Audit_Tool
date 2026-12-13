import csv
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QCompleter,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

import database as db
import scraper as scp
import test as dns_test

try:
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure

    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


# ---------------------------------------------------------------------------
# Dark Theme Stylesheet (QSS)
# ---------------------------------------------------------------------------
DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #0f172a;
    color: #e2e8f0;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

QLabel, QCheckBox {
    background-color: transparent;
}

QFrame#HeaderBar {
    background-color: #111c33;
    border-bottom: 1px solid #1e293b;
}

QLabel#AppTitle {
    font-size: 21px;
    font-weight: 700;
    color: #f8fafc;
}

QLabel#AppSubtitle {
    font-size: 12px;
    color: #94a3b8;
}

QLabel#StatusPill {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 4px 12px;
    font-weight: 600;
    color: #38bdf8;
}

QFrame#Card, QFrame#KpiCard {
    background-color: #162033;
    border: 1px solid #26344d;
    border-radius: 10px;
}

QLabel#CardTitle {
    font-size: 13px;
    font-weight: 700;
    color: #93c5fd;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QLabel#KpiLabel {
    font-size: 11px;
    font-weight: 600;
    color: #94a3b8;
    text-transform: uppercase;
}

QLabel#KpiValue {
    font-size: 20px;
    font-weight: 700;
    color: #f8fafc;
}

QLabel#KpiSub {
    font-size: 11px;
    color: #64748b;
}

QLineEdit, QComboBox, QSpinBox {
    background-color: #0f172a;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 6px 10px;
    color: #f1f5f9;
    min-height: 20px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #3b82f6;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox QAbstractItemView {
    background-color: #1e293b;
    color: #f1f5f9;
    selection-background-color: #2563eb;
    border: 1px solid #334155;
}

QPushButton {
    background-color: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 14px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #3b82f6;
}

QPushButton:pressed {
    background-color: #1d4ed8;
}

QPushButton:disabled,
QPushButton#BtnSuccess:disabled,
QPushButton#BtnDanger:disabled,
QPushButton#BtnSecondary:disabled {
    background-color: #1e293b;
    color: #64748b;
    border: 1px solid #26344d;
}

QPushButton#BtnSuccess {
    background-color: #059669;
}
QPushButton#BtnSuccess:hover {
    background-color: #10b981;
}

QPushButton#BtnDanger {
    background-color: #dc2626;
}
QPushButton#BtnDanger:hover {
    background-color: #ef4444;
}

QPushButton#BtnSecondary {
    background-color: #1e293b;
    border: 1px solid #334155;
    color: #e2e8f0;
}
QPushButton#BtnSecondary:hover {
    background-color: #273549;
    border-color: #475569;
}

QProgressBar {
    background-color: #0f172a;
    border: 1px solid #334155;
    border-radius: 6px;
    text-align: center;
    color: #f8fafc;
    font-weight: 600;
    min-height: 20px;
}

QProgressBar::chunk {
    background-color: #3b82f6;
    border-radius: 5px;
}

QPlainTextEdit#LogBox {
    background-color: #0b1120;
    border: 1px solid #26344d;
    border-radius: 6px;
    color: #cbd5e1;
    font-family: "Consolas", "Cascadia Code", monospace;
    font-size: 11px;
    padding: 6px;
}

QTabWidget::pane {
    border: 1px solid #26344d;
    border-radius: 8px;
    background-color: #162033;
    top: -1px;
}

QTabBar::tab {
    background-color: #111c33;
    color: #94a3b8;
    border: 1px solid #26344d;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 18px;
    margin-right: 4px;
    font-weight: 600;
}

QTabBar::tab:selected {
    background-color: #162033;
    color: #38bdf8;
    border-bottom: 2px solid #38bdf8;
}

QTabBar::tab:hover:!selected {
    background-color: #1e293b;
    color: #e2e8f0;
}

QTableWidget {
    background-color: #0f172a;
    alternate-background-color: #131e32;
    gridline-color: #1e293b;
    border: 1px solid #26344d;
    border-radius: 6px;
    selection-background-color: #1e3a5f;
    selection-color: #ffffff;
}

QHeaderView::section {
    background-color: #1e293b;
    color: #cbd5e1;
    padding: 7px 6px;
    border: none;
    border-right: 1px solid #26344d;
    border-bottom: 1px solid #334155;
    font-weight: 700;
    font-size: 12px;
}

QHeaderView::section:hover {
    background-color: #273549;
    color: #38bdf8;
}

QCheckBox {
    spacing: 6px;
    color: #cbd5e1;
}

QCheckBox::indicator, QTableWidget::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #475569;
    background-color: #0f172a;
}

QCheckBox::indicator:checked, QTableWidget::indicator:checked {
    background-color: #2563eb;
    border-color: #3b82f6;
}

QScrollBar:vertical {
    background: #0f172a;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #334155;
    border-radius: 5px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: #475569;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background: #0f172a;
    height: 10px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background: #334155;
    border-radius: 5px;
    min-width: 24px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
"""


# ---------------------------------------------------------------------------
# Numeric-aware QTableWidgetItem so numbers sort properly (8.5 < 12.3)
# ---------------------------------------------------------------------------
class SortableTableItem(QTableWidgetItem):
    def __init__(self, text: str, sort_value=None):
        super().__init__(text)
        self.sort_value = sort_value

    def __lt__(self, other):
        if isinstance(other, SortableTableItem):
            a, b = self.sort_value, other.sort_value
            if a is not None and b is not None:
                return a < b
            if a is None and b is not None:
                return False
            if a is not None and b is None:
                return True
        return super().__lt__(other)


# ---------------------------------------------------------------------------
# Background QThread Workers (non-blocking UI)
# ---------------------------------------------------------------------------
class RegionsWorker(QThread):
    finished_ok = Signal(dict)
    failed = Signal(str)

    def run(self):
        try:
            regions = scp.get_regions()
            self.finished_ok.emit(regions)
        except Exception as e:
            self.failed.emit(str(e))


class ScrapeWorker(QThread):
    finished_ok = Signal(str, int)
    failed = Signal(str)

    def __init__(self, country: str, extension: str, count: int):
        super().__init__()
        self.country = country
        self.extension = extension
        self.count = count

    def run(self):
        try:
            ips = scp.get_ips(self.count, self.extension)
            for ip in ips:
                db.add_server(ip, self.country, is_reference=False)
            self.finished_ok.emit(self.country, len(ips))
        except Exception as e:
            self.failed.emit(str(e))


class BenchmarkWorker(QThread):
    progress = Signal(int, int, str)
    server_done = Signal(dict, list)
    server_error = Signal(dict, str)
    finished_all = Signal(bool)

    def __init__(self, servers: list[dict], max_workers: int = 10):
        super().__init__()
        self.servers = servers
        self.max_workers = max_workers
        self._stop_requested = False

    def stop(self):
        self._stop_requested = True

    def run(self):
        total = len(self.servers)
        workers = min(self.max_workers, total)
        self.progress.emit(0, total, f"Testare în paralel ({workers} thread-uri)...")

        executor = ThreadPoolExecutor(max_workers=workers)
        futures = {
            executor.submit(dns_test.all_check, server["ip"]): server
            for server in self.servers
        }

        completed = 0
        cancelled = False
        try:
            for future in as_completed(futures):
                if self._stop_requested:
                    cancelled = True
                    for f in futures:
                        f.cancel()
                    break

                server = futures[future]
                completed += 1
                label = f"{server['ip']} ({server['region']})"
                self.progress.emit(completed, total, label)

                try:
                    result = future.result()
                    db.add_test_result(server["id_server"], *result)
                    self.server_done.emit(server, result)
                except Exception as e:
                    self.server_error.emit(server, str(e))
        finally:
            executor.shutdown(wait=not cancelled, cancel_futures=cancelled)

        self.finished_all.emit(cancelled)


# ---------------------------------------------------------------------------
# Main Application Window
# ---------------------------------------------------------------------------
class DNSAuditApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DNS Audit Tool — Performance & Security Benchmark")
        self.resize(1380, 820)
        self.setMinimumSize(1100, 680)

        self.regions: dict[str, str] = {}
        self.regions_worker = None
        self.scrape_worker = None
        self.benchmark_worker = None

        db.init_db()
        self._build_ui()
        self.refresh_all_views()
        self.load_regions()

    # -----------------------------------------------------------------------
    # UI Construction
    # -----------------------------------------------------------------------
    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Header bar
        main_layout.addWidget(self._build_header())

        # 2. Content container
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(16, 14, 16, 14)
        body_layout.setSpacing(14)

        # KPI Cards row
        body_layout.addLayout(self._build_kpi_row())

        # Main horizontal splitter (left controls | right tabs)
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(8)
        splitter.addWidget(self._build_left_sidebar())
        splitter.addWidget(self._build_right_tabs())
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([325, 1020])

        body_layout.addWidget(splitter, stretch=1)
        main_layout.addWidget(body, stretch=1)

    def _build_header(self) -> QFrame:
        header = QFrame()
        header.setObjectName("HeaderBar")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 12, 20, 12)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title = QLabel("DNS Audit Tool")
        title.setObjectName("AppTitle")
        subtitle = QLabel("Colectare regională, benchmark de performanță și audit de securitate DNS")
        subtitle.setObjectName("AppSubtitle")
        title_col.addWidget(title)
        title_col.addWidget(subtitle)

        self.status_pill = QLabel("● Gata")
        self.status_pill.setObjectName("StatusPill")

        layout.addLayout(title_col)
        layout.addStretch()
        layout.addWidget(self.status_pill)
        return header

    def _create_kpi_card(self, label_text: str):
        card = QFrame()
        card.setObjectName("KpiCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(3)

        lbl = QLabel(label_text)
        lbl.setObjectName("KpiLabel")
        val = QLabel("-")
        val.setObjectName("KpiValue")
        sub = QLabel("")
        sub.setObjectName("KpiSub")

        layout.addWidget(lbl)
        layout.addWidget(val)
        layout.addWidget(sub)
        return card, val, sub

    def _build_kpi_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(12)

        c1, self.kpi_fastest_val, self.kpi_fastest_sub = self._create_kpi_card("Cel mai rapid DNS")
        c2, self.kpi_avg_lat_val, self.kpi_avg_lat_sub = self._create_kpi_card("Latență medie (Online)")
        c3, self.kpi_dnssec_val, self.kpi_dnssec_sub = self._create_kpi_card("DNSSEC Valid")
        c4, self.kpi_servers_val, self.kpi_servers_sub = self._create_kpi_card("Servere în DB")

        for card in (c1, c2, c3, c4):
            row.addWidget(card)
        return row

    def _build_left_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setMinimumWidth(300)
        sidebar.setMaximumWidth(400)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 4, 0)
        layout.setSpacing(12)

        # --- Card 1: Scraping ---
        scrape_card = QFrame()
        scrape_card.setObjectName("Card")
        s_lay = QVBoxLayout(scrape_card)
        s_lay.setContentsMargins(14, 12, 14, 14)
        s_lay.setSpacing(8)

        s_title = QLabel("1. Colectare Servere (Scraping)")
        s_title.setObjectName("CardTitle")
        s_lay.addWidget(s_title)

        reg_row = QHBoxLayout()
        self.combo_region = QComboBox()
        self.combo_region.setEditable(True)
        self.combo_region.setInsertPolicy(QComboBox.NoInsert)
        self.combo_region.setPlaceholderText("Se încarcă țările...")
        self.btn_reload_regions = QPushButton("↻")
        self.btn_reload_regions.setObjectName("BtnSecondary")
        self.btn_reload_regions.setFixedWidth(36)
        self.btn_reload_regions.setToolTip("Reîncarcă lista de țări de pe public-dns.info")
        self.btn_reload_regions.clicked.connect(self.load_regions)
        reg_row.addWidget(self.combo_region, stretch=1)
        reg_row.addWidget(self.btn_reload_regions)
        s_lay.addWidget(QLabel("Țară / Regiune:"))
        s_lay.addLayout(reg_row)

        count_row = QHBoxLayout()
        count_row.addWidget(QLabel("Număr servere IPv4:"))
        self.spin_count = QSpinBox()
        self.spin_count.setRange(1, 100)
        self.spin_count.setValue(5)
        count_row.addWidget(self.spin_count)
        s_lay.addLayout(count_row)

        self.btn_scrape = QPushButton("Adaugă servere din regiune")
        self.btn_scrape.clicked.connect(self.start_scraping)
        s_lay.addWidget(self.btn_scrape)
        layout.addWidget(scrape_card)

        # --- Card 2: Benchmark ---
        bench_card = QFrame()
        bench_card.setObjectName("Card")
        b_lay = QVBoxLayout(bench_card)
        b_lay.setContentsMargins(14, 12, 14, 14)
        b_lay.setSpacing(8)

        b_title = QLabel("2. Rulare Benchmark")
        b_title.setObjectName("CardTitle")
        b_lay.addWidget(b_title)

        self.btn_bench_scraped = QPushButton("Rulează pe serverele adăugate")
        self.btn_bench_scraped.clicked.connect(lambda: self.start_benchmark(is_reference=False))
        b_lay.addWidget(self.btn_bench_scraped)

        self.btn_bench_ref = QPushButton("Rulează pe serverele de referință")
        self.btn_bench_ref.setObjectName("BtnSuccess")
        self.btn_bench_ref.clicked.connect(lambda: self.start_benchmark(is_reference=True))
        b_lay.addWidget(self.btn_bench_ref)

        self.btn_stop = QPushButton("Oprește Benchmark")
        self.btn_stop.setObjectName("BtnDanger")
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_benchmark)
        b_lay.addWidget(self.btn_stop)

        self.lbl_progress = QLabel("Pregătit pentru testare.")
        self.lbl_progress.setStyleSheet("color: #94a3b8; font-size: 11px;")
        b_lay.addWidget(self.lbl_progress)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        b_lay.addWidget(self.progress_bar)
        layout.addWidget(bench_card)

        # --- Card 3: Activity Log ---
        log_card = QFrame()
        log_card.setObjectName("Card")
        l_lay = QVBoxLayout(log_card)
        l_lay.setContentsMargins(14, 12, 14, 14)
        l_lay.setSpacing(6)

        log_hdr = QHBoxLayout()
        l_title = QLabel("Jurnal Activitate")
        l_title.setObjectName("CardTitle")
        btn_clear_log = QPushButton("Curăță")
        btn_clear_log.setObjectName("BtnSecondary")
        btn_clear_log.setFixedHeight(24)
        btn_clear_log.setStyleSheet("padding: 2px 8px; font-size: 11px;")
        btn_clear_log.clicked.connect(lambda: self.log_box.clear())
        log_hdr.addWidget(l_title)
        log_hdr.addStretch()
        log_hdr.addWidget(btn_clear_log)
        l_lay.addLayout(log_hdr)

        self.log_box = QPlainTextEdit()
        self.log_box.setObjectName("LogBox")
        self.log_box.setReadOnly(True)
        l_lay.addWidget(self.log_box, stretch=1)

        layout.addWidget(log_card, stretch=1)
        return sidebar

    def _build_right_tabs(self) -> QTabWidget:
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_results_tab(), "Rezultate Audit")
        self.tabs.addTab(self._build_charts_tab(), "Grafice & Comparație")
        self.tabs.addTab(self._build_servers_tab(), "Servere Salvate")
        return self.tabs

    def _build_results_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Row 1: Region dropdown, search box, action buttons
        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)

        self.filter_region = QComboBox()
        self.filter_region.setMinimumWidth(180)
        self.filter_region.currentIndexChanged.connect(self.populate_results_table)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Caută după IP sau regiune...")
        self.search_input.textChanged.connect(self.populate_results_table)

        btn_refresh = QPushButton("Reîncarcă")
        btn_refresh.setObjectName("BtnSecondary")
        btn_refresh.clicked.connect(self.refresh_all_views)

        btn_export = QPushButton("Export CSV")
        btn_export.setObjectName("BtnSecondary")
        btn_export.clicked.connect(self.export_csv)

        top_bar.addWidget(QLabel("Filtru:"))
        top_bar.addWidget(self.filter_region)
        top_bar.addWidget(self.search_input, stretch=1)
        top_bar.addWidget(btn_refresh)
        top_bar.addWidget(btn_export)
        layout.addLayout(top_bar)

        # Row 2: Quick filter checkboxes
        checks_bar = QHBoxLayout()
        checks_bar.setSpacing(16)
        self.chk_latest_only = QCheckBox("Doar ultimul test per server")
        self.chk_only_online = QCheckBox("Doar Online")
        self.chk_only_dnssec = QCheckBox("DNSSEC Valid")
        self.chk_only_adblock = QCheckBox("Ad-Block")
        self.chk_no_hijack = QCheckBox("Fără Hijack")

        for chk in (
            self.chk_latest_only,
            self.chk_only_online,
            self.chk_only_dnssec,
            self.chk_only_adblock,
            self.chk_no_hijack,
        ):
            chk.stateChanged.connect(self.populate_results_table)
            checks_bar.addWidget(chk)
        checks_bar.addStretch()

        self.lbl_row_count = QLabel("0 rezultate")
        self.lbl_row_count.setStyleSheet("color: #94a3b8; font-weight: 600;")
        checks_bar.addWidget(self.lbl_row_count)
        layout.addLayout(checks_bar)

        # Table with ALL 13 columns from DB
        columns = [
            "ID",
            "IP",
            "Regiune",
            "Ref",
            "Testat la (UTC)",
            "Online",
            "Lat (ms)",
            "Jitter (ms)",
            "Max Jitter",
            "Ad-Block",
            "Hijack",
            "DNSSEC",
            "TCP 53",
        ]
        self.results_table = QTableWidget(0, len(columns))
        self.results_table.setHorizontalHeaderLabels(columns)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.results_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.results_table.setSortingEnabled(True)
        self.results_table.verticalHeader().setVisible(False)

        hdr = self.results_table.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.Interactive)
        hdr.setStretchLastSection(True)
        widths = [38, 118, 108, 42, 148, 56, 68, 72, 72, 66, 60, 64, 58]
        for idx, w in enumerate(widths):
            self.results_table.setColumnWidth(idx, w)
        self.results_table.setWordWrap(False)

        layout.addWidget(self.results_table, stretch=1)
        return tab

    def _build_charts_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        if HAS_MATPLOTLIB:
            bar = QHBoxLayout()
            lbl = QLabel("Comparație vizuală pe baza ultimului test online al fiecărui server:")
            lbl.setStyleSheet("color: #94a3b8;")
            btn_upd = QPushButton("Actualizează graficele")
            btn_upd.setObjectName("BtnSecondary")
            btn_upd.clicked.connect(self.update_charts)
            bar.addWidget(lbl)
            bar.addStretch()
            bar.addWidget(btn_upd)
            layout.addLayout(bar)

            self.figure = Figure(figsize=(10, 6), facecolor="#0f172a")
            self.canvas = FigureCanvas(self.figure)
            layout.addWidget(self.canvas, stretch=1)
        else:
            msg = QLabel("Instalează pachetul 'matplotlib' (pip install matplotlib) pentru a vizualiza graficele.")
            msg.setAlignment(Qt.AlignCenter)
            msg.setStyleSheet("color: #94a3b8; font-size: 14px;")
            layout.addWidget(msg)

        return tab

    def _build_servers_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Manual add bar
        add_bar = QHBoxLayout()
        add_bar.setSpacing(8)
        self.manual_ip = QLineEdit()
        self.manual_ip.setPlaceholderText("Adaugă manual un IP (ex. 208.67.222.222)")
        self.manual_region = QLineEdit()
        self.manual_region.setPlaceholderText("Etichetă / Regiune (ex. OpenDNS sau ISP)")
        self.manual_ref = QCheckBox("Referință")

        btn_add_manual = QPushButton("Adaugă server")
        btn_add_manual.clicked.connect(self.add_manual_server)

        add_bar.addWidget(self.manual_ip, stretch=1)
        add_bar.addWidget(self.manual_region, stretch=1)
        add_bar.addWidget(self.manual_ref)
        add_bar.addWidget(btn_add_manual)
        layout.addLayout(add_bar)

        # Bulk selection & multi-delete bar
        bulk_bar = QHBoxLayout()
        bulk_bar.setSpacing(8)

        btn_sel_all = QPushButton("Bifează toate")
        btn_sel_all.setObjectName("BtnSecondary")
        btn_sel_all.clicked.connect(lambda: self._set_servers_checked("all"))

        btn_sel_scraped = QPushButton("Bifează doar Scraping")
        btn_sel_scraped.setObjectName("BtnSecondary")
        btn_sel_scraped.clicked.connect(lambda: self._set_servers_checked("scraped"))

        btn_sel_none = QPushButton("Debifează toate")
        btn_sel_none.setObjectName("BtnSecondary")
        btn_sel_none.clicked.connect(lambda: self._set_servers_checked("none"))

        self.lbl_checked_count = QLabel("0 bifate")
        self.lbl_checked_count.setStyleSheet("color: #94a3b8; font-weight: 600;")

        self.btn_delete_srv = QPushButton("Șterge bifate")
        self.btn_delete_srv.setObjectName("BtnDanger")
        self.btn_delete_srv.setEnabled(False)
        self.btn_delete_srv.clicked.connect(self.delete_checked_servers)

        bulk_bar.addWidget(btn_sel_all)
        bulk_bar.addWidget(btn_sel_scraped)
        bulk_bar.addWidget(btn_sel_none)
        bulk_bar.addStretch()
        bulk_bar.addWidget(self.lbl_checked_count)
        bulk_bar.addWidget(self.btn_delete_srv)
        layout.addLayout(bulk_bar)

        # Servers table (column 0 = checkbox)
        cols = ["✓", "ID Server", "IP", "Regiune / Nume", "Tip Server"]
        self.servers_table = QTableWidget(0, len(cols))
        self.servers_table.setHorizontalHeaderLabels(cols)
        self.servers_table.setAlternatingRowColors(True)
        self.servers_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.servers_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.servers_table.setSortingEnabled(True)
        self.servers_table.verticalHeader().setVisible(False)

        srv_hdr = self.servers_table.horizontalHeader()
        srv_hdr.setSectionResizeMode(0, QHeaderView.Fixed)
        self.servers_table.setColumnWidth(0, 44)
        for col_idx in range(1, len(cols)):
            srv_hdr.setSectionResizeMode(col_idx, QHeaderView.Stretch)

        self.servers_table.itemChanged.connect(self._on_server_check_changed)

        layout.addWidget(self.servers_table, stretch=1)
        return tab

    # -----------------------------------------------------------------------
    # Logging & Status helpers
    # -----------------------------------------------------------------------
    def log(self, message: str):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_box.appendPlainText(f"[{ts}] {message}")

    def set_status(self, text: str, color: str = "#38bdf8"):
        self.status_pill.setText(f"● {text}")
        self.status_pill.setStyleSheet(
            f"background-color: #1e293b; border: 1px solid #334155; "
            f"border-radius: 12px; padding: 4px 12px; font-weight: 600; color: {color};"
        )

    def set_busy(self, busy: bool):
        self.btn_scrape.setEnabled(not busy)
        self.btn_bench_scraped.setEnabled(not busy)
        self.btn_bench_ref.setEnabled(not busy)
        self.btn_reload_regions.setEnabled(not busy)

    # -----------------------------------------------------------------------
    # Async Regions & Scraping
    # -----------------------------------------------------------------------
    def load_regions(self):
        self.set_status("Se încarcă regiunile...", "#f59e0b")
        self.log("Încărcare listă de țări de pe public-dns.info...")
        self.btn_reload_regions.setEnabled(False)

        self.regions_worker = RegionsWorker()
        self.regions_worker.finished_ok.connect(self._on_regions_loaded)
        self.regions_worker.failed.connect(self._on_regions_failed)
        self.regions_worker.start()

    def _on_regions_loaded(self, regions: dict):
        self.regions = regions
        sorted_names = sorted(regions.keys())
        self.combo_region.clear()
        self.combo_region.addItems(sorted_names)

        completer = QCompleter(sorted_names, self)
        completer.setCaseSensitivity(Qt.CaseInsensitive)
        completer.setFilterMode(Qt.MatchContains)
        self.combo_region.setCompleter(completer)

        if "Romania" in regions:
            self.combo_region.setCurrentText("Romania")

        self.btn_reload_regions.setEnabled(True)
        self.set_status("Gata", "#10b981")
        self.log(f"Încărcate {len(regions)} țări/regiuni disponibile.")

    def _on_regions_failed(self, err: str):
        self.btn_reload_regions.setEnabled(True)
        self.set_status("Eroare rețea", "#ef4444")
        self.log(f"Eroare la încărcarea regiunilor: {err}")

    def start_scraping(self):
        if not self.regions:
            QMessageBox.warning(self, "Regiuni indisponibile", "Lista de țări nu a fost încărcată. Apasă ↻ pentru reîncercare.")
            return

        country_input = self.combo_region.currentText().strip()
        lookup = {k.lower(): k for k in self.regions}
        if country_input.lower() not in lookup:
            QMessageBox.warning(self, "Țară invalidă", f"Țara '{country_input}' nu există în lista public-dns.info.")
            return

        country = lookup[country_input.lower()]
        extension = self.regions[country]
        count = self.spin_count.value()

        self.set_busy(True)
        self.set_status(f"Scraping {country}...", "#f59e0b")
        self.log(f"Extragem maxim {count} servere IPv4 din {country}...")

        self.scrape_worker = ScrapeWorker(country, extension, count)
        self.scrape_worker.finished_ok.connect(self._on_scrape_done)
        self.scrape_worker.failed.connect(self._on_scrape_failed)
        self.scrape_worker.start()

    def _on_scrape_done(self, country: str, count: int):
        self.set_busy(False)
        self.set_status("Gata", "#10b981")
        if count == 0:
            self.log(f"Nu au fost găsite servere IPv4 listate pentru {country}.")
            QMessageBox.information(self, "Fără rezultate", f"Nu există servere IPv4 listate pentru {country}.")
        else:
            self.log(f"{count} servere din {country} au fost salvate în baza de date.")
        self.refresh_all_views()

    def _on_scrape_failed(self, err: str):
        self.set_busy(False)
        self.set_status("Eroare scraping", "#ef4444")
        self.log(f"Eroare scraping: {err}")
        QMessageBox.critical(self, "Eroare scraping", err)

    # -----------------------------------------------------------------------
    # Async Benchmark Execution
    # -----------------------------------------------------------------------
    def start_benchmark(self, is_reference: bool):
        servers = db.get_all_servers(is_reference=is_reference)
        if not servers:
            msg = (
                "Nu există servere de referință în baza de date."
                if is_reference
                else "Nu există servere din scraping. Adaugă mai întâi servere din secțiunea 1."
            )
            QMessageBox.information(self, "Fără servere", msg)
            return

        self.set_busy(True)
        self.btn_stop.setEnabled(True)
        self.progress_bar.setMaximum(len(servers))
        self.progress_bar.setValue(0)

        label = "servere de referință" if is_reference else "servere din scraping"
        workers = min(10, len(servers))
        self.set_status("Benchmark în curs...", "#3b82f6")
        self.log(f"Pornire benchmark pe {len(servers)} {label} ({workers} thread-uri în paralel)...")

        self.benchmark_worker = BenchmarkWorker(servers, max_workers=10)
        self.benchmark_worker.progress.connect(self._on_bench_progress)
        self.benchmark_worker.server_done.connect(self._on_bench_server_done)
        self.benchmark_worker.server_error.connect(self._on_bench_server_error)
        self.benchmark_worker.finished_all.connect(self._on_bench_finished)
        self.benchmark_worker.start()

    def stop_benchmark(self):
        if self.benchmark_worker and self.benchmark_worker.isRunning():
            self.benchmark_worker.stop()
            self.btn_stop.setEnabled(False)
            self.lbl_progress.setText("Oprire benchmark...")
            self.log("Oprire solicitată — se anulează task-urile rămase...")

    def _on_bench_progress(self, current: int, total: int, label: str):
        if current == 0:
            self.lbl_progress.setText(label)
        else:
            self.lbl_progress.setText(f"[{current}/{total}] Finalizat {label}")

    def _on_bench_server_done(self, server: dict, result: list):
        self.progress_bar.setValue(self.progress_bar.value() + 1)
        is_online, lat, jit, max_jit, ad_blk, hijack, dnssec, tcp = result
        if is_online:
            self.log(
                f"✓ {server['ip']} ({server['region']}) — {lat} ms | "
                f"DNSSEC: {self._fmt_bool(dnssec)} | AdBlk: {self._fmt_bool(ad_blk)} | Hijack: {self._fmt_bool(hijack)}"
            )
        else:
            self.log(f"✗ {server['ip']} ({server['region']}) — OFFLINE / timeout")
        self.populate_results_table()
        self.update_kpis()

    def _on_bench_server_error(self, server: dict, err: str):
        self.progress_bar.setValue(self.progress_bar.value() + 1)
        self.log(f"! Eroare la testarea {server['ip']} ({server['region']}): {err}")

    def _on_bench_finished(self, cancelled: bool):
        self.set_busy(False)
        self.btn_stop.setEnabled(False)
        if cancelled:
            self.set_status("Oprit de utilizator", "#f59e0b")
            self.lbl_progress.setText("Benchmark oprit.")
            self.log("Benchmark oprit de utilizator.")
        else:
            self.set_status("Benchmark finalizat", "#10b981")
            self.lbl_progress.setText("Benchmark finalizat cu succes!")
            self.log("Benchmark finalizat!")
        self.refresh_all_views()

    # -----------------------------------------------------------------------
    # Data Refresh, Filtering & Formatting
    # -----------------------------------------------------------------------
    @staticmethod
    def _fmt_bool(val) -> str:
        if val is None:
            return "-"
        return "Da" if val else "Nu"

    def refresh_all_views(self):
        self._refresh_region_filter_options()
        self.populate_results_table()
        self.populate_servers_table()
        self.update_kpis()
        if HAS_MATPLOTLIB:
            self.update_charts()

    def _refresh_region_filter_options(self):
        current = self.filter_region.currentText()
        servers = db.get_all_servers()
        regions_in_db = sorted({s["region"] for s in servers})

        self.filter_region.blockSignals(True)
        self.filter_region.clear()
        self.filter_region.addItem("Toate rezultatele")
        self.filter_region.addItem("Doar Referință")
        self.filter_region.addItem("Doar Scraping")
        for reg in regions_in_db:
            self.filter_region.addItem(reg)

        idx = self.filter_region.findText(current)
        if idx >= 0:
            self.filter_region.setCurrentIndex(idx)
        self.filter_region.blockSignals(False)

    def _get_filtered_results(self) -> list[dict]:
        selected = self.filter_region.currentText()
        if selected == "Doar Referință":
            rows = db.get_results_with_servers(only_reference=True)
        elif selected in ("", "Toate rezultatele", "Doar Scraping"):
            rows = db.get_results_with_servers()
            if selected == "Doar Scraping":
                rows = [r for r in rows if not r["is_reference"]]
        else:
            rows = db.get_results_with_servers(region=selected)

        if self.chk_latest_only.isChecked():
            seen = set()
            latest = []
            for r in rows:
                if r["ip"] not in seen:
                    seen.add(r["ip"])
                    latest.append(r)
            rows = latest

        query = self.search_input.text().strip().lower()
        filtered = []
        for r in rows:
            if query and query not in r["ip"].lower() and query not in r["region"].lower():
                continue
            if self.chk_only_online.isChecked() and not r["is_online"]:
                continue
            if self.chk_only_dnssec.isChecked() and r["dnssec_valid"] != 1:
                continue
            if self.chk_only_adblock.isChecked() and r["ad_block"] != 1:
                continue
            if self.chk_no_hijack.isChecked() and r["hijack"] != 0:
                continue
            filtered.append(r)
        return filtered

    def populate_results_table(self):
        rows = self._get_filtered_results()
        self.lbl_row_count.setText(f"{len(rows)} rezultate")

        self.results_table.setSortingEnabled(False)
        self.results_table.setRowCount(len(rows))

        mono_font = QFont("Consolas", 10)
        bold_font = QFont("Segoe UI", 10, QFont.Bold)

        for row_idx, r in enumerate(rows):
            items = [
                SortableTableItem(str(r["id_test"]), r["id_test"]),
                SortableTableItem(r["ip"], r["ip"]),
                SortableTableItem(r["region"], r["region"].lower()),
                SortableTableItem("Da" if r["is_reference"] else "Nu", r["is_reference"]),
                SortableTableItem(str(r["tested_at"]), str(r["tested_at"])),
                SortableTableItem("Da" if r["is_online"] else "Nu", r["is_online"]),
                SortableTableItem(
                    f"{r['avg_latency_ms']:.2f}" if r["avg_latency_ms"] is not None else "-",
                    r["avg_latency_ms"],
                ),
                SortableTableItem(
                    f"{r['avg_jitter_ms']:.2f}" if r["avg_jitter_ms"] is not None else "-",
                    r["avg_jitter_ms"],
                ),
                SortableTableItem(
                    f"{r['max_jitter_ms']:.2f}" if r["max_jitter_ms"] is not None else "-",
                    r["max_jitter_ms"],
                ),
                SortableTableItem(self._fmt_bool(r["ad_block"]), r["ad_block"]),
                SortableTableItem(self._fmt_bool(r["hijack"]), r["hijack"]),
                SortableTableItem(self._fmt_bool(r["dnssec_valid"]), r["dnssec_valid"]),
                SortableTableItem(self._fmt_bool(r["tcp_port_53"]), r["tcp_port_53"]),
            ]

            # Center-align compact columns
            for col_idx, item in enumerate(items):
                if col_idx not in (1, 2):
                    item.setTextAlignment(Qt.AlignCenter)
                if col_idx in (1, 6, 7, 8):
                    item.setFont(mono_font)

            # Semantic colors
            # Ref
            if r["is_reference"]:
                items[3].setForeground(QColor("#38bdf8"))
                items[3].setFont(bold_font)
            else:
                items[3].setForeground(QColor("#64748b"))

            # Online
            items[5].setForeground(QColor("#34d399") if r["is_online"] else QColor("#f87171"))
            items[5].setFont(bold_font)

            # Latency color-coding
            if r["avg_latency_ms"] is not None:
                lat = r["avg_latency_ms"]
                if lat < 30:
                    items[6].setForeground(QColor("#34d399"))
                elif lat < 80:
                    items[6].setForeground(QColor("#fbbf24"))
                else:
                    items[6].setForeground(QColor("#f87171"))

            # Ad-block (Da = good/blue-green)
            self._color_bool_item(items[9], r["ad_block"], good_when_true=True, neutral_false=True)
            # Hijack (Da = BAD/red, Nu = good/green)
            self._color_bool_item(items[10], r["hijack"], good_when_true=False)
            # DNSSEC (Da = good/green, Nu = red/amber)
            self._color_bool_item(items[11], r["dnssec_valid"], good_when_true=True)
            # TCP 53 (Da = good/green, Nu = red)
            self._color_bool_item(items[12], r["tcp_port_53"], good_when_true=True)

            for col_idx, item in enumerate(items):
                self.results_table.setItem(row_idx, col_idx, item)

        self.results_table.setSortingEnabled(True)

    @staticmethod
    def _color_bool_item(item: QTableWidgetItem, val, good_when_true: bool = True, neutral_false: bool = False):
        if val is None:
            item.setForeground(QColor("#64748b"))
            return
        if good_when_true:
            if val:
                item.setForeground(QColor("#34d399"))
            else:
                item.setForeground(QColor("#94a3b8") if neutral_false else QColor("#f87171"))
        else:
            item.setForeground(QColor("#f87171") if val else QColor("#34d399"))

    def populate_servers_table(self):
        servers = db.get_all_servers()
        self.servers_table.blockSignals(True)
        self.servers_table.setSortingEnabled(False)
        self.servers_table.setRowCount(len(servers))

        for row_idx, s in enumerate(servers):
            chk_item = SortableTableItem("", 0)
            chk_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            chk_item.setCheckState(Qt.Unchecked)
            chk_item.setData(Qt.UserRole, s["is_reference"])

            id_item = SortableTableItem(str(s["id_server"]), s["id_server"])
            id_item.setTextAlignment(Qt.AlignCenter)
            ip_item = SortableTableItem(s["ip"], s["ip"])
            ip_item.setFont(QFont("Consolas", 10))
            reg_item = SortableTableItem(s["region"], s["region"].lower())
            tip_text = "Referință" if s["is_reference"] else "Scraping"
            tip_item = SortableTableItem(tip_text, s["is_reference"])
            tip_item.setTextAlignment(Qt.AlignCenter)
            tip_item.setForeground(QColor("#38bdf8") if s["is_reference"] else QColor("#94a3b8"))

            self.servers_table.setItem(row_idx, 0, chk_item)
            self.servers_table.setItem(row_idx, 1, id_item)
            self.servers_table.setItem(row_idx, 2, ip_item)
            self.servers_table.setItem(row_idx, 3, reg_item)
            self.servers_table.setItem(row_idx, 4, tip_item)

        self.servers_table.setSortingEnabled(True)
        self.servers_table.blockSignals(False)
        self._update_checked_servers_count()

    def update_kpis(self):
        all_servers = db.get_all_servers()
        ref_count = sum(1 for s in all_servers if s["is_reference"])
        scraped_count = len(all_servers) - ref_count
        self.kpi_servers_val.setText(str(len(all_servers)))
        self.kpi_servers_sub.setText(f"{scraped_count} scraping • {ref_count} referință")

        results = db.get_results_with_servers()
        # Keep latest result per server for summary KPIs
        latest_by_ip = {}
        for r in results:
            if r["ip"] not in latest_by_ip:
                latest_by_ip[r["ip"]] = r
        latest = list(latest_by_ip.values())
        online = [r for r in latest if r["is_online"] and r["avg_latency_ms"] is not None]

        if online:
            fastest = min(online, key=lambda x: x["avg_latency_ms"])
            self.kpi_fastest_val.setText(f"{fastest['avg_latency_ms']:.1f} ms")
            self.kpi_fastest_sub.setText(f"{fastest['ip']} ({fastest['region']})")

            avg_lat = sum(r["avg_latency_ms"] for r in online) / len(online)
            self.kpi_avg_lat_val.setText(f"{avg_lat:.1f} ms")
            self.kpi_avg_lat_sub.setText(f"{len(online)}/{len(latest)} servere online")

            dnssec_ok = sum(1 for r in online if r["dnssec_valid"] == 1)
            pct = (dnssec_ok / len(online)) * 100
            self.kpi_dnssec_val.setText(f"{pct:.0f}%")
            self.kpi_dnssec_sub.setText(f"{dnssec_ok} din {len(online)} online")
        else:
            self.kpi_fastest_val.setText("-")
            self.kpi_fastest_sub.setText("Rulează un benchmark")
            self.kpi_avg_lat_val.setText("-")
            self.kpi_avg_lat_sub.setText("Niciun server online")
            self.kpi_dnssec_val.setText("-")
            self.kpi_dnssec_sub.setText("Nicio evaluare")

    def update_charts(self):
        self.figure.clear()
        results = db.get_results_with_servers()
        latest_by_ip = {}
        for r in results:
            if r["ip"] not in latest_by_ip:
                latest_by_ip[r["ip"]] = r

        online = [r for r in latest_by_ip.values() if r["is_online"] and r["avg_latency_ms"] is not None]
        if not online:
            ax = self.figure.add_subplot(111)
            ax.set_facecolor("#0f172a")
            ax.text(
                0.5,
                0.5,
                "Rulează un benchmark pentru a genera graficele.",
                color="#94a3b8",
                ha="center",
                va="center",
                fontsize=12,
            )
            ax.axis("off")
            self.canvas.draw()
            return

        # Sort fastest first, show top 15 for readability
        online.sort(key=lambda x: x["avg_latency_ms"])
        top = online[:15]

        ax1 = self.figure.add_subplot(121)
        ax2 = self.figure.add_subplot(122)

        for ax in (ax1, ax2):
            ax.set_facecolor("#162033")
            ax.tick_params(colors="#cbd5e1", labelsize=9)
            for spine in ax.spines.values():
                spine.set_color("#334155")

        # Chart 1: Latency comparison (Reference vs Scraped)
        labels = [f"{r['region'][:12]} ({r['ip']})" for r in top][::-1]
        latencies = [r["avg_latency_ms"] for r in top][::-1]
        colors = ["#10b981" if r["is_reference"] else "#3b82f6" for r in top][::-1]

        bars = ax1.barh(labels, latencies, color=colors, edgecolor="none", height=0.62)
        ax1.set_title("Top Latență Medie (ms) — Verde: Referință | Albastru: Scraping", color="#f8fafc", fontsize=10, pad=10)
        ax1.set_xlabel("Milisecunde (mai mic = mai bun)", color="#94a3b8", fontsize=9)
        ax1.grid(axis="x", color="#26344d", linestyle="--", alpha=0.6)
        ax1.set_axisbelow(True)

        max_lat = max(latencies) if latencies else 1
        ax1.set_xlim(0, max_lat * 1.22)
        for bar, val in zip(bars, latencies):
            ax1.text(
                val + max_lat * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{val:.1f} ms",
                va="center",
                color="#e2e8f0",
                fontsize=8,
            )

        # Chart 2: Security & Protocol Audit percentages
        n = len(online)
        metrics = [
            ("DNSSEC\nValid", sum(1 for r in online if r["dnssec_valid"] == 1) * 100 / n, "#10b981"),
            ("TCP\nPort 53", sum(1 for r in online if r["tcp_port_53"] == 1) * 100 / n, "#38bdf8"),
            ("Fără\nHijack", sum(1 for r in online if r["hijack"] == 0) * 100 / n, "#8b5cf6"),
            ("Ad-Block\nActiv", sum(1 for r in online if r["ad_block"] == 1) * 100 / n, "#f59e0b"),
        ]
        m_names = [m[0] for m in metrics]
        m_vals = [m[1] for m in metrics]
        m_cols = [m[2] for m in metrics]

        bars2 = ax2.bar(m_names, m_vals, color=m_cols, width=0.52)
        ax2.set_title(f"Scor Securitate & Protocol ({n} servere online)", color="#f8fafc", fontsize=10, pad=10)
        ax2.set_ylabel("Procent servere (%)", color="#94a3b8", fontsize=9)
        ax2.set_ylim(0, 115)
        ax2.grid(axis="y", color="#26344d", linestyle="--", alpha=0.6)
        ax2.set_axisbelow(True)

        for bar, val in zip(bars2, m_vals):
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                val + 3,
                f"{val:.0f}%",
                ha="center",
                color="#f8fafc",
                fontsize=9,
                fontweight="bold",
            )

        self.figure.tight_layout(pad=2.0)
        self.canvas.draw()

    # -----------------------------------------------------------------------
    # Manual Server Management & CSV Export
    # -----------------------------------------------------------------------
    def add_manual_server(self):
        ip = self.manual_ip.text().strip()
        region = self.manual_region.text().strip() or "Custom"
        is_ref = self.manual_ref.isChecked()

        parts = ip.split(".")
        if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
            QMessageBox.warning(self, "IP invalid", "Introdu o adresă IPv4 validă (ex. 208.67.222.222).")
            return

        db.add_server(ip, region, is_reference=is_ref)
        self.manual_ip.clear()
        self.manual_region.clear()
        self.manual_ref.setChecked(False)
        self.log(f"Adăugat manual serverul {ip} ({region}).")
        self.refresh_all_views()

    def _on_server_check_changed(self, item: QTableWidgetItem):
        if item.column() == 0:
            item.sort_value = 1 if item.checkState() == Qt.Checked else 0
            self._update_checked_servers_count()

    def _set_servers_checked(self, mode: str):
        was_sorting = self.servers_table.isSortingEnabled()
        self.servers_table.setSortingEnabled(False)
        self.servers_table.blockSignals(True)
        for row in range(self.servers_table.rowCount()):
            chk_item = self.servers_table.item(row, 0)
            if chk_item is None:
                continue
            is_ref = bool(chk_item.data(Qt.UserRole))
            if mode == "all":
                checked = True
            elif mode == "scraped":
                checked = not is_ref
            else:
                checked = False
            chk_item.setCheckState(Qt.Checked if checked else Qt.Unchecked)
            chk_item.sort_value = 1 if checked else 0
        self.servers_table.blockSignals(False)
        self.servers_table.setSortingEnabled(was_sorting)
        self._update_checked_servers_count()

    def _get_checked_servers(self) -> list[tuple[int, str, str]]:
        checked = []
        for row in range(self.servers_table.rowCount()):
            chk_item = self.servers_table.item(row, 0)
            if chk_item and chk_item.checkState() == Qt.Checked:
                id_server = int(self.servers_table.item(row, 1).text())
                ip = self.servers_table.item(row, 2).text()
                region = self.servers_table.item(row, 3).text()
                checked.append((id_server, ip, region))
        return checked

    def _update_checked_servers_count(self):
        count = len(self._get_checked_servers())
        self.lbl_checked_count.setText(f"{count} bifate")
        self.btn_delete_srv.setEnabled(count > 0)
        self.btn_delete_srv.setText(f"Șterge bifate ({count})" if count > 0 else "Șterge bifate")

    def delete_checked_servers(self):
        checked = self._get_checked_servers()
        if not checked:
            QMessageBox.information(self, "Nicio selecție", "Bifează cel puțin un server din tabel pentru a-l șterge.")
            return

        if len(checked) == 1:
            _, ip, region = checked[0]
            prompt = f"Ștergi serverul {ip} ({region}) și toate rezultatele lui din baza de date?"
        else:
            preview = "\n".join(f"• {ip} ({region})" for _, ip, region in checked[:8])
            extra = f"\n... și încă {len(checked) - 8} servere." if len(checked) > 8 else ""
            prompt = f"Ștergi cele {len(checked)} servere bifate și toate rezultatele lor din baza de date?\n\n{preview}{extra}"

        confirm = QMessageBox.question(
            self,
            "Confirmare ștergere",
            prompt,
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            for id_server, _, _ in checked:
                db.delete_server(id_server)
            self.log(f"Șterse {len(checked)} servere din baza de date.")
            self.refresh_all_views()

    def export_csv(self):
        rows = self._get_filtered_results()
        if not rows:
            QMessageBox.information(self, "Export CSV", "Nu există rezultate de exportat.")
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "Salvează rezultate CSV", "dns_audit_results.csv", "CSV Files (*.csv)"
        )
        if not path:
            return

        fieldnames = [
            "id_test",
            "id_server",
            "ip",
            "region",
            "is_reference",
            "tested_at",
            "is_online",
            "avg_latency_ms",
            "avg_jitter_ms",
            "max_jitter_ms",
            "ad_block",
            "hijack",
            "dnssec_valid",
            "tcp_port_53",
        ]
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            self.log(f"Exportate {len(rows)} rezultate în {path}")
            QMessageBox.information(self, "Export reușit", f"Au fost exportate {len(rows)} rezultate în:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Eroare export", str(e))

    def closeEvent(self, event):
        for worker in (self.benchmark_worker, self.scrape_worker, self.regions_worker):
            if worker and worker.isRunning():
                if hasattr(worker, "stop"):
                    worker.stop()
                worker.wait(2000)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_STYLESHEET)

    window = DNSAuditApp()
    window.show()
    sys.exit(app.exec())
