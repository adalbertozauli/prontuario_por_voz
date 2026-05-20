from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Qt, Signal, Slot
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QStatusBar,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from services.audio_recorder import AudioRecorder
from services.clinical_rewriter import ClinicalRewriter
from services.clipboard_service import copy_to_clipboard
from services.transcription_service import TranscriptionService
from ui.styles import APP_STYLE
from utils.evolution_parser import (
    SECTION_ORDER,
    SECTION_TITLES,
    empty_evolution_sections,
    format_full_evolution,
    format_section,
    parse_evolution_text,
)
from utils.file_utils import remove_file_if_exists


class WorkerSignals(QObject):
    finished = Signal(object)
    error = Signal(str)


class Worker(QRunnable):
    def __init__(self, task: Callable[[], object]) -> None:
        super().__init__()
        self.task = task
        self.signals = WorkerSignals()

    @Slot()
    def run(self) -> None:
        try:
            self.signals.finished.emit(self.task())
        except Exception as exc:
            self.signals.error.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Prontuário por Voz")
        self.resize(1100, 760)
        self.setMinimumSize(860, 620)
        self.setStyleSheet(APP_STYLE)

        self.recorder = AudioRecorder()
        self.thread_pool = QThreadPool.globalInstance()
        self.current_audio_path: Path | None = None
        self._compact_layout = False
        self.evolution_sections = empty_evolution_sections()
        self.section_editors: dict[str, QTextEdit] = {}
        self.review_section_editors: dict[str, QTextEdit] = {}

        self._build_ui()
        self._set_idle_state()
        self._update_final_status()

    def _build_ui(self) -> None:
        self.view_stack = QStackedWidget()
        self.main_page = QWidget()
        self.review_page = QWidget()

        root = QVBoxLayout(self.main_page)
        root.setContentsMargins(18, 14, 18, 10)
        root.setSpacing(10)

        title = QLabel("Prontuário por Voz")
        title.setObjectName("titleLabel")

        subtitle = QLabel(
            "Grave ou dite a consulta, revise a transcrição e gere uma evolução clínica para prontuário."
        )
        subtitle.setObjectName("subtitleLabel")
        subtitle.setWordWrap(True)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)

        self.start_button = QPushButton("Iniciar gravação")
        self.start_button.setObjectName("startButton")
        self.start_button.clicked.connect(self.start_recording)

        self.stop_button = QPushButton("Parar gravação")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.clicked.connect(self.stop_recording)

        self.generate_button = QPushButton("Gerar evolução")
        self.generate_button.setObjectName("generateButton")
        self.generate_button.clicked.connect(self.generate_clinical_note)

        self.copy_button = QPushButton("Copiar evolução")
        self.copy_button.clicked.connect(self.copy_final_text)

        self.clear_button = QPushButton("Limpar")
        self.clear_button.clicked.connect(self.clear_all)

        for button in (
            self.start_button,
            self.stop_button,
            self.generate_button,
            self.copy_button,
            self.clear_button,
        ):
            button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            buttons.addWidget(button)
        buttons.addStretch(1)

        header = QHBoxLayout()
        header.setSpacing(14)
        header.addWidget(title)
        header.addWidget(subtitle, stretch=1)

        self.loading_label = QLabel("")
        self.loading_label.setObjectName("loadingLabel")
        self.loading_label.setWordWrap(True)

        self.loading_bar = QProgressBar()
        self.loading_bar.setRange(0, 0)
        self.loading_bar.setTextVisible(False)
        self.loading_bar.setFixedHeight(12)
        self.loading_label.hide()
        self.loading_bar.hide()

        transcription_card = QFrame()
        transcription_card.setObjectName("card")
        transcription_layout = QVBoxLayout(transcription_card)
        transcription_layout.setContentsMargins(14, 12, 14, 14)
        transcription_layout.setSpacing(8)

        transcription_label = QLabel("Transcrição bruta")
        transcription_label.setObjectName("sectionLabel")
        transcription_hint = QLabel("Conferência e ajustes antes de gerar a evolução.")
        transcription_hint.setObjectName("hintLabel")
        self.transcription_box = QTextEdit()
        self.transcription_box.setObjectName("transcriptionBox")
        self.transcription_box.setPlaceholderText("A transcrição aparecerá aqui e poderá ser editada.")
        self.transcription_box.setMinimumHeight(260)
        transcription_layout.addWidget(transcription_label)
        transcription_layout.addWidget(transcription_hint)
        transcription_layout.addWidget(self.transcription_box, stretch=1)

        final_card = QFrame()
        final_card.setObjectName("card")
        final_layout = QVBoxLayout(final_card)
        final_layout.setContentsMargins(14, 12, 14, 14)
        final_layout.setSpacing(8)

        final_header = QHBoxLayout()
        final_label = QLabel("Evolução médica")
        final_label.setObjectName("sectionLabel")
        self.expand_button = QPushButton("Revisão final")
        self.expand_button.setObjectName("secondaryButton")
        self.expand_button.clicked.connect(self.enter_review_mode)
        self.copy_inline_button = QPushButton("Copiar evolução")
        self.copy_inline_button.setObjectName("copyInlineButton")
        self.copy_inline_button.clicked.connect(self.copy_final_text)
        final_header.addWidget(final_label)
        final_header.addStretch(1)
        final_header.addWidget(self.expand_button)
        final_header.addWidget(self.copy_inline_button)

        self.sections_container = QWidget()
        self.sections_layout = QVBoxLayout(self.sections_container)
        self.sections_layout.setContentsMargins(0, 0, 0, 0)
        self.sections_layout.setSpacing(10)

        self.sections_scroll = QScrollArea()
        self.sections_scroll.setObjectName("sectionsScroll")
        self.sections_scroll.setWidgetResizable(True)
        self.sections_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.sections_scroll.setWidget(self.sections_container)

        self.review_notice = QLabel("Revise antes de copiar para o prontuário.")
        self.review_notice.setObjectName("noticeLabel")
        self.final_status_label = QLabel("")
        self.final_status_label.setObjectName("hintLabel")

        final_footer = QHBoxLayout()
        final_footer.addWidget(self.review_notice)
        final_footer.addStretch(1)
        final_footer.addWidget(self.final_status_label)

        final_layout.addLayout(final_header)
        final_layout.addWidget(self.sections_scroll, stretch=1)
        final_layout.addLayout(final_footer)

        self.content_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.content_splitter.addWidget(transcription_card)
        self.content_splitter.addWidget(final_card)
        self.content_splitter.setStretchFactor(0, 1)
        self.content_splitter.setStretchFactor(1, 2)
        self.content_splitter.setSizes([380, 700])

        root.addLayout(header)
        root.addLayout(buttons)
        root.addWidget(self.loading_label)
        root.addWidget(self.loading_bar)
        root.addWidget(self.content_splitter, stretch=1)

        self._build_review_page()

        self.view_stack.addWidget(self.main_page)
        self.view_stack.addWidget(self.review_page)
        self.view_stack.setCurrentWidget(self.main_page)

        self.setCentralWidget(self.view_stack)
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Pronto.")

    def _build_review_page(self) -> None:
        review_root = QVBoxLayout(self.review_page)
        review_root.setContentsMargins(24, 18, 24, 14)
        review_root.setSpacing(12)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)

        title_area = QVBoxLayout()
        title_area.setSpacing(2)
        title = QLabel("Revisão final")
        title.setObjectName("reviewTitle")
        subtitle = QLabel("Confira e ajuste a evolução antes de colar no prontuário eletrônico.")
        subtitle.setObjectName("hintLabel")
        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        self.review_copy_button = QPushButton("Copiar evolução completa")
        self.review_copy_button.setObjectName("copyInlineButton")
        self.review_copy_button.clicked.connect(self.copy_review_text)

        self.review_back_button = QPushButton("Voltar")
        self.review_back_button.setObjectName("secondaryButton")
        self.review_back_button.clicked.connect(self.exit_review_mode)

        self.review_clear_button = QPushButton("Limpar")
        self.review_clear_button.clicked.connect(self.clear_review_text)

        top_bar.addLayout(title_area, stretch=1)
        top_bar.addWidget(self.review_copy_button)
        top_bar.addWidget(self.review_back_button)
        top_bar.addWidget(self.review_clear_button)

        review_card = QFrame()
        review_card.setObjectName("reviewCard")
        review_card.setMaximumWidth(1120)
        review_layout = QVBoxLayout(review_card)
        review_layout.setContentsMargins(16, 16, 16, 14)
        review_layout.setSpacing(10)

        self.review_sections_container = QWidget()
        self.review_sections_layout = QVBoxLayout(self.review_sections_container)
        self.review_sections_layout.setContentsMargins(0, 0, 0, 0)
        self.review_sections_layout.setSpacing(10)

        self.review_sections_scroll = QScrollArea()
        self.review_sections_scroll.setObjectName("sectionsScroll")
        self.review_sections_scroll.setWidgetResizable(True)
        self.review_sections_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.review_sections_scroll.setWidget(self.review_sections_container)

        self.review_notice = QLabel("Revise antes de copiar para o prontuário.")
        self.review_notice.setObjectName("noticeLabel")
        self.review_status_label = QLabel("0 caracteres")
        self.review_status_label.setObjectName("hintLabel")

        footer = QHBoxLayout()
        footer.addWidget(self.review_notice)
        footer.addStretch(1)
        footer.addWidget(self.review_status_label)

        review_layout.addWidget(self.review_sections_scroll, stretch=1)
        review_layout.addLayout(footer)

        review_container = QHBoxLayout()
        review_container.addStretch(1)
        review_container.addWidget(review_card, stretch=8)
        review_container.addStretch(1)

        review_root.addLayout(top_bar)
        review_root.addLayout(review_container, stretch=1)

    def start_recording(self) -> None:
        try:
            self.recorder.start()
        except Exception as exc:
            self._show_error(str(exc))
            self._set_idle_state()
            return

        self.statusBar().showMessage("Gravando...")
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.generate_button.setEnabled(False)
        self.copy_button.setEnabled(False)
        self.copy_inline_button.setEnabled(False)
        self.expand_button.setEnabled(False)

    def stop_recording(self) -> None:
        try:
            self.current_audio_path = self.recorder.stop_and_save()
        except Exception as exc:
            self._show_error(str(exc))
            self._set_idle_state()
            return

        self._set_busy_state("Transcrevendo áudio...")

        worker = Worker(lambda: TranscriptionService().transcribe(self.current_audio_path))
        worker.signals.finished.connect(self._on_transcription_finished)
        worker.signals.error.connect(self._on_worker_error)
        self.thread_pool.start(worker)

    def generate_clinical_note(self) -> None:
        transcription = self.transcription_box.toPlainText()
        self._set_busy_state("Gerando evolução médica...")

        worker = Worker(lambda: ClinicalRewriter().rewrite(transcription))
        worker.signals.finished.connect(self._on_rewrite_finished)
        worker.signals.error.connect(self._on_worker_error)
        self.thread_pool.start(worker)

    def copy_final_text(self) -> None:
        try:
            copy_to_clipboard(format_full_evolution(self.evolution_sections))
        except Exception as exc:
            self._show_error(str(exc))
            return

        self.statusBar().showMessage("Evolução copiada.")

    def enter_review_mode(self) -> None:
        self._render_evolution_sections(target="review")
        self._update_review_status()
        self.view_stack.setCurrentWidget(self.review_page)
        self.statusBar().showMessage("Modo revisão final.")

    def exit_review_mode(self) -> None:
        self._render_evolution_sections(target="main")
        self.view_stack.setCurrentWidget(self.main_page)
        self.statusBar().showMessage("Revisão aplicada.")

    def copy_review_text(self) -> None:
        self.copy_final_text()

    def clear_review_text(self) -> None:
        self.evolution_sections = empty_evolution_sections()
        self._set_final_text("")
        self.statusBar().showMessage("Evolução limpa.")

    def clear_all(self) -> None:
        if self.recorder.is_recording:
            self.recorder.discard()

        remove_file_if_exists(self.current_audio_path)
        self.current_audio_path = None
        self.transcription_box.clear()
        self.evolution_sections = empty_evolution_sections()
        self._render_evolution_sections(target="all")
        if hasattr(self, "view_stack"):
            self.view_stack.setCurrentWidget(self.main_page)
        self._set_idle_state()
        self.statusBar().showMessage("Campos limpos.")

    def closeEvent(self, event) -> None:
        self.recorder.discard()
        remove_file_if_exists(self.current_audio_path)
        super().closeEvent(event)

    def _on_transcription_finished(self, text: object) -> None:
        self.transcription_box.setPlainText(str(text))
        self._set_idle_state()
        self.statusBar().showMessage("Transcrição concluída. Revise o texto antes de gerar a evolução.")

    def _on_rewrite_finished(self, text: object) -> None:
        self._set_final_text(str(text))
        self._set_idle_state()
        self.statusBar().showMessage("Evolução gerada. Revise antes de copiar para o prontuário.")

    def _on_worker_error(self, message: str) -> None:
        self._show_error(message)
        self._set_idle_state()

    def _set_idle_state(self) -> None:
        self.loading_label.hide()
        self.loading_bar.hide()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.generate_button.setEnabled(True)
        self.copy_button.setEnabled(True)
        self.copy_inline_button.setEnabled(True)
        self.expand_button.setEnabled(True)
        if hasattr(self, "review_copy_button"):
            self.review_copy_button.setEnabled(True)
            self.review_back_button.setEnabled(True)
            self.review_clear_button.setEnabled(True)
        self.clear_button.setEnabled(True)

    def _set_busy_state(self, message: str) -> None:
        self.statusBar().showMessage(message)
        self.loading_label.setText(message)
        self.loading_label.show()
        self.loading_bar.show()
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(False)
        self.generate_button.setEnabled(False)
        self.copy_button.setEnabled(False)
        self.copy_inline_button.setEnabled(False)
        self.expand_button.setEnabled(False)
        if hasattr(self, "review_copy_button"):
            self.review_copy_button.setEnabled(False)
            self.review_back_button.setEnabled(False)
            self.review_clear_button.setEnabled(False)
        self.clear_button.setEnabled(False)

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "Atenção", message)
        self.statusBar().showMessage("Houve um problema. Verifique a mensagem exibida.")

    def _set_final_text(self, text: str) -> None:
        self.evolution_sections = parse_evolution_text(text)
        self._render_evolution_sections(target="all")
        self._update_final_status()

    def _update_final_status(self) -> None:
        if not hasattr(self, "final_status_label"):
            return

        count = len(format_full_evolution(self.evolution_sections))
        self.final_status_label.setText(f"{count} caracteres")
        if hasattr(self, "review_status_label") and self.view_stack.currentWidget() != self.review_page:
            self.review_status_label.setText(f"{count} caracteres")

    def _update_review_status(self) -> None:
        if not hasattr(self, "review_status_label"):
            return

        count = len(format_full_evolution(self.evolution_sections))
        self.review_status_label.setText(f"{count} caracteres")

    def _render_evolution_sections(self, target: str = "all") -> None:
        if target in ("all", "main"):
            self.section_editors = {}
            self._clear_layout(self.sections_layout)
            self._populate_sections_layout(self.sections_layout, self.section_editors)

        if target in ("all", "review") and hasattr(self, "review_sections_layout"):
            self.review_section_editors = {}
            self._clear_layout(self.review_sections_layout)
            self._populate_sections_layout(self.review_sections_layout, self.review_section_editors)

        self._update_final_status()
        self._update_review_status()

    def _populate_sections_layout(
        self,
        layout: QVBoxLayout,
        editor_map: dict[str, QTextEdit],
    ) -> None:
        rendered_any = False

        for key in SECTION_ORDER:
            content = self.evolution_sections.get(key, "").strip()
            if not content:
                continue

            layout.addWidget(self._create_section_card(key, content, editor_map))
            rendered_any = True

        if not rendered_any:
            placeholder = QLabel("A evolução gerada aparecerá aqui em blocos editáveis.")
            placeholder.setObjectName("hintLabel")
            placeholder.setWordWrap(True)
            layout.addWidget(placeholder)

        layout.addStretch(1)

    def _create_section_card(
        self,
        key: str,
        content: str,
        editor_map: dict[str, QTextEdit],
    ) -> QFrame:
        card = QFrame()
        card.setObjectName("sectionCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 10, 12, 12)
        card_layout.setSpacing(8)

        header = QHBoxLayout()
        title = QLabel(SECTION_TITLES.get(key, key))
        title.setObjectName("blockTitle")

        copy_button = QPushButton("Copiar")
        copy_button.setObjectName("smallCopyButton")
        copy_button.clicked.connect(lambda checked=False, section_key=key: self.copy_section(section_key))

        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(copy_button)

        editor = QTextEdit()
        editor.setObjectName("sectionEditor")
        editor.setPlainText(content)
        editor.setMinimumHeight(72)
        editor.setMaximumHeight(self._section_editor_height(content))
        editor.textChanged.connect(
            lambda section_key=key, text_editor=editor: self._on_section_edited(
                section_key, text_editor
            )
        )
        editor_map[key] = editor

        card_layout.addLayout(header)
        card_layout.addWidget(editor)
        return card

    def _section_editor_height(self, content: str) -> int:
        line_count = max(2, content.count("\n") + 1)
        return min(220, max(86, line_count * 28 + 34))

    def _on_section_edited(self, key: str, editor: QTextEdit) -> None:
        self.evolution_sections[key] = editor.toPlainText().strip()
        self._update_final_status()
        self._update_review_status()

    def copy_section(self, key: str) -> None:
        section_text = format_section(key, self.evolution_sections.get(key, ""))
        try:
            copy_to_clipboard(section_text)
        except Exception as exc:
            self._show_error(str(exc))
            return

        self.statusBar().showMessage(f"{SECTION_TITLES.get(key, key)} copiada.")

    def _clear_layout(self, layout: QVBoxLayout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                self._clear_layout(child_layout)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if not hasattr(self, "content_splitter"):
            return

        should_compact = self.width() < 980
        if should_compact == self._compact_layout:
            return

        self._compact_layout = should_compact
        if should_compact:
            self.content_splitter.setOrientation(Qt.Orientation.Vertical)
            self.content_splitter.setSizes([260, 420])
        else:
            self.content_splitter.setOrientation(Qt.Orientation.Horizontal)
            self.content_splitter.setSizes([380, 700])
