import sys

from PySide6.QtCore import (
    Qt,
    QEvent,
    QThread,
    Signal,
)

from PySide6.QtGui import (
    QFont,
)

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from interview_engine import InterviewEngine


# ============================================================
# COLORS / UI CONSTANTS
# ============================================================

WINDOW_BG = "#0b1020"
CARD_BG = "#111827"
CARD_BG_2 = "#172033"
INPUT_BG = "#0f172a"
BORDER = "#263244"
TEXT = "#f3f4f6"
MUTED = "#9ca3af"
ACCENT = "#7c3aed"
ACCENT_HOVER = "#8b5cf6"
GREEN = "#22c55e"
RED = "#ef4444"
YELLOW = "#f59e0b"
BLUE = "#38bdf8"


# ============================================================
# GLOBAL STYLE
# ============================================================

APP_STYLE = f"""
QMainWindow {{
    background: {WINDOW_BG};
}}

QWidget {{
    color: {TEXT};
    font-family: "Segoe UI";
    font-size: 13px;
}}

QLabel {{
    color: {TEXT};
}}

QComboBox {{
    background: {INPUT_BG};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 8px 10px;
    min-height: 18px;
}}

QComboBox:hover {{
    border: 1px solid {ACCENT};
}}

QComboBox QAbstractItemView {{
    background: {CARD_BG};
    color: {TEXT};
    selection-background-color: {ACCENT};
    border: 1px solid {BORDER};
}}

QLineEdit {{
    background: {INPUT_BG};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 10px 12px;
    color: {TEXT};
}}

QLineEdit:focus {{
    border: 1px solid {ACCENT};
}}

QTextEdit {{
    background: {INPUT_BG};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 10px;
    color: {TEXT};
}}

QTextEdit:focus {{
    border: 1px solid {ACCENT};
}}

QPushButton {{
    background: {CARD_BG_2};
    border: 1px solid {BORDER};
    border-radius: 9px;
    padding: 9px 15px;
    color: {TEXT};
    font-weight: 600;
}}

QPushButton:hover {{
    border: 1px solid {ACCENT};
    background: #202a3d;
}}

QPushButton:disabled {{
    color: #6b7280;
    background: #101522;
    border: 1px solid #1b2433;
}}

QScrollArea {{
    border: none;
    background: transparent;
}}

QScrollBar:vertical {{
    background: {WINDOW_BG};
    width: 8px;
    margin: 2px;
}}

QScrollBar::handle:vertical {{
    background: #374151;
    border-radius: 4px;
    min-height: 30px;
}}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QProgressBar {{
    background: {INPUT_BG};
    border: 1px solid {BORDER};
    border-radius: 6px;
    height: 8px;
    text-align: center;
}}

QProgressBar::chunk {{
    background: {ACCENT};
    border-radius: 5px;
}}
"""


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def make_label(
    text: str,
    size: int = 13,
    bold: bool = False,
    color: str = TEXT,
) -> QLabel:

    label = QLabel(text)

    font = QFont(
        "Segoe UI",
        size
    )

    font.setBold(bold)

    label.setFont(font)

    label.setStyleSheet(
        f"color: {color};"
    )

    return label


def make_card() -> QFrame:

    card = QFrame()

    card.setObjectName(
        "card"
    )

    card.setStyleSheet(
        f"""
        QFrame#card {{
            background: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 14px;
        }}
        """
    )

    return card


# ============================================================
# CHAT BUBBLE
# ============================================================

class ChatBubble(QFrame):

    def __init__(
        self,
        role: str,
        text: str,
        parent=None,
    ):
        super().__init__(parent)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum
        )

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            14,
            12,
            14,
            12
        )

        layout.setSpacing(6)

        if role.lower() == "ai":

            self.setStyleSheet(
                f"""
                QFrame {{
                    background: {CARD_BG_2};
                    border: 1px solid {BORDER};
                    border-radius: 12px;
                }}
                """
            )

            title = make_label(
                "🤖 InterviewCoach AI",
                12,
                True,
                BLUE
            )

        else:

            self.setStyleSheet(
                f"""
                QFrame {{
                    background: #17152b;
                    border: 1px solid #33285a;
                    border-radius: 12px;
                }}
                """
            )

            title = make_label(
                "👤 You",
                12,
                True,
                "#c4b5fd"
            )

        body = make_label(
            text,
            13,
            False,
            TEXT
        )

        body.setWordWrap(
            True
        )

        body.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        layout.addWidget(
            title
        )

        layout.addWidget(
            body
        )


# ============================================================
# EVALUATION CARD
# ============================================================

class EvaluationCard(QFrame):

    def __init__(
        self,
        evaluation,
        parent=None,
    ):
        super().__init__(parent)

        self.setObjectName(
            "evaluationCard"
        )

        self.setStyleSheet(
            f"""
            QFrame#evaluationCard {{
                background: #101827;
                border: 1px solid #243147;
                border-radius: 14px;
            }}
            """
        )

        layout = QVBoxLayout(
            self
        )

        layout.setContentsMargins(
            16,
            14,
            16,
            14
        )

        layout.setSpacing(10)

        header = QHBoxLayout()

        title = make_label(
            "📊 AI Evaluation",
            14,
            True
        )

        score = make_label(
            f"{evaluation.score:.1f}/10",
            16,
            True,
            ACCENT_HOVER
        )

        header.addWidget(
            title
        )

        header.addStretch()

        header.addWidget(
            score
        )

        layout.addLayout(
            header
        )

        # ----------------------------------------------------
        # DIMENSIONS
        # ----------------------------------------------------

        dimensions = [
            (
                "Accuracy",
                evaluation.accuracy
            ),
            (
                "Relevance",
                evaluation.relevance
            ),
            (
                "Clarity",
                evaluation.clarity
            ),
            (
                "Completeness",
                evaluation.completeness
            ),
            (
                "Technical",
                evaluation.technical_understanding
            ),
            (
                "Communication",
                evaluation.communication
            ),
            (
                "Confidence",
                evaluation.confidence
            ),
            (
                "Structure",
                evaluation.structure
            ),
        ]

        dimensions_layout = QVBoxLayout()

        dimensions_layout.setSpacing(
            6
        )

        for name, value in dimensions:

            row = QHBoxLayout()

            label = make_label(
                name,
                11,
                False,
                MUTED
            )

            value_label = make_label(
                f"{value:.1f}/10",
                11,
                True
            )

            row.addWidget(
                label
            )

            row.addStretch()

            row.addWidget(
                value_label
            )

            dimensions_layout.addLayout(
                row
            )

        layout.addLayout(
            dimensions_layout
        )

        # ----------------------------------------------------
        # FEEDBACK SECTIONS
        # ----------------------------------------------------

        self.add_section(
            layout,
            "What was good",
            evaluation.what_was_good,
            GREEN
        )

        self.add_section(
            layout,
            "What could improve",
            evaluation.what_could_improve,
            YELLOW
        )

        self.add_section(
            layout,
            "Learning tip",
            evaluation.learning_tip,
            BLUE
        )

        self.add_section(
            layout,
            "Ideal answer",
            evaluation.ideal_answer,
            ACCENT_HOVER
        )

    def add_section(
        self,
        layout,
        title,
        text,
        color,
    ):

        if not text:
            return

        title_label = make_label(
            title,
            12,
            True,
            color
        )

        body = make_label(
            text,
            12,
            False,
            TEXT
        )

        body.setWordWrap(
            True
        )

        layout.addWidget(
            title_label
        )

        layout.addWidget(
            body
        )


# ============================================================
# REPORT CARD
# ============================================================

class ReportCard(QFrame):

    def __init__(
        self,
        report,
        parent=None,
    ):
        super().__init__(parent)

        self.setObjectName(
            "reportCard"
        )

        self.setStyleSheet(
            f"""
            QFrame#reportCard {{
                background: #111827;
                border: 1px solid #3b2c64;
                border-radius: 16px;
            }}
            """
        )

        layout = QVBoxLayout(
            self
        )

        layout.setContentsMargins(
            20,
            18,
            20,
            18
        )

        layout.setSpacing(
            12
        )

        title = make_label(
            "🏁 Interview Complete",
            20,
            True
        )

        layout.addWidget(
            title
        )

        overall = report.get(
            "overall_score",
            0
        )

        score_label = make_label(
            f"Overall Score: {overall:.1f}/10",
            17,
            True,
            ACCENT_HOVER
        )

        layout.addWidget(
            score_label
        )

        questions = report.get(
            "questions_answered",
            0
        )

        layout.addWidget(
            make_label(
                f"Questions Answered: {questions}",
                12,
                False,
                MUTED
            )
        )

        # ----------------------------------------------------
        # PERFORMANCE
        # ----------------------------------------------------

        technical = report.get(
            "technical_performance",
            0
        )

        communication = report.get(
            "communication_performance",
            0
        )

        layout.addWidget(
            make_label(
                f"Technical Performance: {technical:.1f}/10",
                13,
                True
            )
        )

        layout.addWidget(
            make_label(
                f"Communication Performance: {communication:.1f}/10",
                13,
                True
            )
        )

        # ----------------------------------------------------
        # STRONG AREAS
        # ----------------------------------------------------

        strong = report.get(
            "strong_areas",
            []
        )

        self.add_list_section(
            layout,
            "💪 Strong Areas",
            strong,
            GREEN
        )

        # ----------------------------------------------------
        # IMPROVEMENT AREAS
        # ----------------------------------------------------

        improvement = report.get(
            "areas_for_improvement",
            []
        )

        self.add_list_section(
            layout,
            "🎯 Areas for Improvement",
            improvement,
            YELLOW
        )

        # ----------------------------------------------------
        # RECOMMENDATIONS
        # ----------------------------------------------------

        recommendations = report.get(
            "recommended_preparation",
            []
        )

        self.add_list_section(
            layout,
            "📚 Recommended Preparation",
            recommendations,
            BLUE
        )

        follow_ups = report.get(
            "follow_ups",
            0
        )

        layout.addWidget(
            make_label(
                f"Follow-up Questions: {follow_ups}",
                11,
                False,
                MUTED
            )
        )

    def add_list_section(
        self,
        layout,
        title,
        items,
        color,
    ):

        title_label = make_label(
            title,
            13,
            True,
            color
        )

        layout.addWidget(
            title_label
        )

        if not items:

            layout.addWidget(
                make_label(
                    "None",
                    12,
                    False,
                    MUTED
                )
            )

            return

        for item in items:

            label = make_label(
                f"• {item}",
                12,
                False,
                TEXT
            )

            label.setWordWrap(
                True
            )

            layout.addWidget(
                label
            )


# ============================================================
# WORKER THREAD
# ============================================================

class InterviewWorker(QThread):

    finished_signal = Signal(object)

    error_signal = Signal(str)

    def __init__(
        self,
        engine,
        answer,
        parent=None,
    ):

        super().__init__(
            parent
        )

        self.engine = engine

        self.answer = answer

    def run(self):

        try:

            response = (
                self.engine
                .submit_answer(
                    self.answer
                )
            )

            self.finished_signal.emit(
                response
            )

        except Exception as exc:

            self.error_signal.emit(
                str(exc)
            )


# ============================================================
# MAIN APPLICATION
# ============================================================

class InterviewApp(QMainWindow):

    def __init__(self):

        super().__init__()

        self.engine = InterviewEngine()

        self.worker = None

        self.interview_running = False

        self.setWindowTitle(
            "InterviewCoach AI"
        )

        self.resize(
            1200,
            800
        )

        self.setMinimumSize(
            950,
            650
        )

        self.setStyleSheet(
            APP_STYLE
        )

        self.build_ui()

        self.set_interview_controls_enabled(
            True
        )

    # ========================================================
    # BUILD UI
    # ========================================================

    def build_ui(self):

        central = QWidget()

        self.setCentralWidget(
            central
        )

        main_layout = QVBoxLayout(
            central
        )

        main_layout.setContentsMargins(
            20,
            18,
            20,
            18
        )

        main_layout.setSpacing(
            14
        )

        # ----------------------------------------------------
        # HEADER
        # ----------------------------------------------------

        header = QHBoxLayout()

        title_box = QVBoxLayout()

        title = make_label(
            "InterviewCoach AI",
            24,
            True
        )

        subtitle = make_label(
            "Adaptive AI-powered mock interview practice",
            12,
            False,
            MUTED
        )

        title_box.addWidget(
            title
        )

        title_box.addWidget(
            subtitle
        )

        header.addLayout(
            title_box
        )

        header.addStretch()

        self.status_label = make_label(
            "Ready",
            12,
            True,
            GREEN
        )

        header.addWidget(
            self.status_label
        )

        main_layout.addLayout(
            header
        )

        # ----------------------------------------------------
        # SETTINGS CARD
        # ----------------------------------------------------

        settings_card = make_card()

        settings_layout = QHBoxLayout(
            settings_card
        )

        settings_layout.setContentsMargins(
            14,
            12,
            14,
            12
        )

        settings_layout.setSpacing(
            12
        )

        # Interview type
        type_box = QVBoxLayout()

        type_box.addWidget(
            make_label(
                "Interview Type",
                11,
                True,
                MUTED
            )
        )

        self.type_combo = QComboBox()

        self.type_combo.addItems(
            [
                "HR",
                "Technical",
                "Python",
                "Java",
                "SQL",
                "Web Development",
                "Cybersecurity",
                "Fresher",
            ]
        )

        type_box.addWidget(
            self.type_combo
        )

        settings_layout.addLayout(
            type_box,
            2
        )

        # Difficulty
        difficulty_box = QVBoxLayout()

        difficulty_box.addWidget(
            make_label(
                "Difficulty",
                11,
                True,
                MUTED
            )
        )

        self.difficulty_combo = QComboBox()

        self.difficulty_combo.addItems(
            [
                "Easy",
                "Medium",
                "Hard",
            ]
        )

        difficulty_box.addWidget(
            self.difficulty_combo
        )

        settings_layout.addLayout(
            difficulty_box,
            1
        )

        # Length
        length_box = QVBoxLayout()

        length_box.addWidget(
            make_label(
                "Interview Length",
                11,
                True,
                MUTED
            )
        )

        self.length_combo = QComboBox()

        self.length_combo.addItems(
            [
                "5",
                "8",
                "10",
            ]
        )

        self.length_combo.setCurrentText(
            "5"
        )

        length_box.addWidget(
            self.length_combo
        )

        settings_layout.addLayout(
            length_box,
            1
        )

        # Start
        self.start_button = QPushButton(
            "▶ Start Interview"
        )

        self.start_button.clicked.connect(
            self.start_interview
        )

        settings_layout.addWidget(
            self.start_button
        )

        # New
        self.new_button = QPushButton(
            "＋ New"
        )

        self.new_button.clicked.connect(
            self.new_interview
        )

        self.new_button.setEnabled(
            False
        )

        settings_layout.addWidget(
            self.new_button
        )

        # End
        self.end_button = QPushButton(
            "■ End"
        )

        self.end_button.clicked.connect(
            self.end_interview
        )

        self.end_button.setEnabled(
            False
        )

        settings_layout.addWidget(
            self.end_button
        )

        main_layout.addWidget(
            settings_card
        )

        # ----------------------------------------------------
        # STATS
        # ----------------------------------------------------

        stats_card = make_card()

        stats_layout = QHBoxLayout(
            stats_card
        )

        stats_layout.setContentsMargins(
            14,
            10,
            14,
            10
        )

        stats_layout.setSpacing(
            25
        )

        self.question_progress = make_label(
            "Question 0 / 0",
            12,
            True
        )

        self.average_label = make_label(
            "Average: 0.0/10",
            12,
            True
        )


        self.difficulty_label = make_label(
            "Difficulty: —",
            12,
            True
        )

        stats_layout.addWidget(
            self.question_progress
        )

        stats_layout.addWidget(
            self.average_label
        )

        stats_layout.addWidget(
            self.difficulty_label
        )

        stats_layout.addStretch()

        main_layout.addWidget(
            stats_card
        )

        # ----------------------------------------------------
        # CONTENT AREA
        # ----------------------------------------------------

        content_layout = QHBoxLayout()

        content_layout.setSpacing(
            14
        )

        # ====================================================
        # CHAT AREA
        # ====================================================

        chat_card = make_card()

        chat_layout = QVBoxLayout(
            chat_card
        )

        chat_layout.setContentsMargins(
            12,
            12,
            12,
            12
        )

        chat_title = make_label(
            "Interview",
            15,
            True
        )

        chat_layout.addWidget(
            chat_title
        )

        self.chat_scroll = QScrollArea()

        self.chat_scroll.setWidgetResizable(
            True
        )

        self.chat_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.chat_container = QWidget()

        self.chat_layout = QVBoxLayout(
            self.chat_container
        )

        self.chat_layout.setContentsMargins(
            5,
            5,
            5,
            5
        )

        self.chat_layout.setSpacing(
            10
        )

        self.chat_layout.addStretch()

        self.chat_scroll.setWidget(
            self.chat_container
        )

        chat_layout.addWidget(
            self.chat_scroll,
            1
        )

        # Thinking indicator
        self.thinking_label = make_label(
            "● AI is thinking...",
            11,
            True,
            BLUE
        )

        self.thinking_label.hide()

        chat_layout.addWidget(
            self.thinking_label
        )

        # Input row
        input_row = QHBoxLayout()

        self.input = QTextEdit()

        self.input.setPlaceholderText(
            "Type your answer here...  (Ctrl + Enter to send)"
        )

        self.input.setFixedHeight(
            90
        )

        self.input.installEventFilter(
            self
        )

        input_row.addWidget(
            self.input,
            1
        )

        self.send_button = QPushButton(
            "Send"
        )

        self.send_button.setFixedWidth(
            90
        )

        self.send_button.clicked.connect(
            self.send_answer
        )

        input_row.addWidget(
            self.send_button
        )

        chat_layout.addLayout(
            input_row
        )

        content_layout.addWidget(
            chat_card,
            3
        )

        # ====================================================
        # SIDE PANEL
        # ====================================================

        side_card = make_card()

        side_layout = QVBoxLayout(
            side_card
        )

        side_layout.setContentsMargins(
            16,
            16,
            16,
            16
        )

        side_layout.setSpacing(
            12
        )

        side_layout.addWidget(
            make_label(
                "Interview Guide",
                15,
                True
            )
        )

        guide_text = (
            "• Read the question carefully.\n\n"
            "• Answer naturally in your own words.\n\n"
            "• Give examples when possible.\n\n"
            "• If you don't know, say so honestly.\n\n"
            "• The AI will evaluate your answer.\n\n"
            "• Follow-up questions may appear.\n\n"
            "• Questions are automatically checked "
            "to avoid unnecessary repetition."
        )

        guide_label = make_label(
            guide_text,
            12,
            False,
            MUTED
        )

        guide_label.setWordWrap(
            True
        )

        side_layout.addWidget(
            guide_label
        )

        side_layout.addSpacing(
            10
        )

        side_layout.addWidget(
            make_label(
                "Interview Rules",
                14,
                True
            )
        )

        rules_text = (
            "1. One question at a time.\n"
            "2. Questions adapt to your answers.\n"
            "3. Scores are from 0 to 10.\n"
            "4. Previous questions are tracked.\n"
            "5. Reworded duplicates are rejected."
        )

        rules_label = make_label(
            rules_text,
            12,
            False,
            MUTED
        )

        rules_label.setWordWrap(
            True
        )

        side_layout.addWidget(
            rules_label
        )

        side_layout.addStretch()

        content_layout.addWidget(
            side_card,
            1
        )

        main_layout.addLayout(
            content_layout,
            1
        )

    # ========================================================
    # EVENT FILTER
    # ========================================================

    def eventFilter(
        self,
        obj,
        event
    ):

        if obj is self.input:

            if event.type() == QEvent.Type.KeyPress:

                if (
                    event.key()
                    in (
                        Qt.Key_Return,
                        Qt.Key_Enter
                    )
                    and event.modifiers()
                    == Qt.ControlModifier
                ):

                    self.send_answer()

                    return True

        return super().eventFilter(
            obj,
            event
        )

    # ========================================================
    # CONTROL STATE
    # ========================================================

    def set_interview_controls_enabled(
        self,
        enabled: bool
    ):

        self.type_combo.setEnabled(
            enabled
        )

        self.difficulty_combo.setEnabled(
            enabled
        )

        self.length_combo.setEnabled(
            enabled
        )

        self.start_button.setEnabled(
            enabled
        )

    def set_running_state(
        self,
        running: bool
    ):

        self.interview_running = running

        self.type_combo.setEnabled(
            not running
        )

        self.difficulty_combo.setEnabled(
            not running
        )

        self.length_combo.setEnabled(
            not running
        )

        self.start_button.setEnabled(
            not running
        )

        self.new_button.setEnabled(
            running
        )

        self.end_button.setEnabled(
            running
        )

        self.send_button.setEnabled(
            running
        )

        self.input.setEnabled(
            running
        )

    # ========================================================
    # CLEAR CHAT
    # ========================================================

    def clear_chat(self):

        while self.chat_layout.count():

            item = self.chat_layout.takeAt(
                0
            )

            widget = item.widget()

            if widget:

                widget.deleteLater()

        self.chat_layout.addStretch()

    # ========================================================
    # ADD CHAT MESSAGE
    # ========================================================

    def add_chat_message(
        self,
        role: str,
        text: str
    ):

        # Remove bottom stretch temporarily.
        if self.chat_layout.count():

            item = self.chat_layout.takeAt(
                self.chat_layout.count() - 1
            )

            if item.widget():

                item.widget().deleteLater()

        bubble = ChatBubble(
            role,
            text
        )

        self.chat_layout.addWidget(
            bubble
        )

        self.chat_layout.addStretch()

        QApplication.processEvents()

        scrollbar = (
            self.chat_scroll
            .verticalScrollBar()
        )

        scrollbar.setValue(
            scrollbar.maximum()
        )

    # ========================================================
    # ADD EVALUATION
    # ========================================================

    def add_evaluation(
        self,
        evaluation
    ):

        if evaluation is None:
            return

        if self.chat_layout.count():

            item = self.chat_layout.takeAt(
                self.chat_layout.count() - 1
            )

            if item.widget():

                item.widget().deleteLater()

        card = EvaluationCard(
            evaluation
        )

        self.chat_layout.addWidget(
            card
        )

        self.chat_layout.addStretch()

        QApplication.processEvents()

        scrollbar = (
            self.chat_scroll
            .verticalScrollBar()
        )

        scrollbar.setValue(
            scrollbar.maximum()
        )

    # ========================================================
    # ADD REPORT
    # ========================================================

    def add_report(
        self,
        report
    ):

        if not report:
            return

        if self.chat_layout.count():

            item = self.chat_layout.takeAt(
                self.chat_layout.count() - 1
            )

            if item.widget():

                item.widget().deleteLater()

        card = ReportCard(
            report
        )

        self.chat_layout.addWidget(
            card
        )

        self.chat_layout.addStretch()

        QApplication.processEvents()

        scrollbar = (
            self.chat_scroll
            .verticalScrollBar()
        )

        scrollbar.setValue(
            scrollbar.maximum()
        )

    # ========================================================
    # START INTERVIEW
    # ========================================================

    def start_interview(self):

        try:

            interview_type = (
                self.type_combo.currentText()
            )

            difficulty = (
                self.difficulty_combo.currentText()
            )

            max_questions = int(
                self.length_combo.currentText()
            )

            self.clear_chat()

            question = self.engine.start(
                interview_type,
                difficulty,
                max_questions
            )

            if question is None:

                QMessageBox.critical(
                    self,
                    "Unable to Start",
                    "No questions are available "
                    "for this interview configuration."
                )

                return

            self.set_running_state(
                True
            )

            self.status_label.setText(
                "● Interview Running"
            )

            self.status_label.setStyleSheet(
                f"color: {GREEN};"
            )

            self.question_progress.setText(
                f"Question 1 / {max_questions}"
            )

            self.average_label.setText(
                "Average: 0.0/10"
            )

            self.difficulty_label.setText(
                f"Difficulty: {question.difficulty}"
            )

            self.add_chat_message(
                "ai",
                question.text
            )

            self.input.clear()

            self.input.setFocus()

        except Exception as exc:

            QMessageBox.critical(
                self,
                "Start Error",
                str(exc)
            )

            self.set_running_state(
                False
            )

    # ========================================================
    # NEW INTERVIEW
    # ========================================================

    def new_interview(self):

        if self.interview_running:

            answer = QMessageBox.question(
                self,
                "New Interview",
                "Start a new interview?\n\n"
                "The current interview will be discarded.",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
            )

            if answer != QMessageBox.StandardButton.Yes:

                return

        self.engine = InterviewEngine()

        self.clear_chat()

        self.input.clear()

        self.question_progress.setText(
            "Question 0 / 0"
        )

        self.average_label.setText(
            "Average: 0.0/10"
        )

        self.difficulty_label.setText(
            "Difficulty: —"
        )

        self.status_label.setText(
            "Ready"
        )

        self.status_label.setStyleSheet(
            f"color: {GREEN};"
        )

        self.thinking_label.hide()

        self.set_running_state(
            False
        )

    # ========================================================
    # SEND ANSWER
    # ========================================================

    def send_answer(self):

        if not self.interview_running:
            return

        if self.worker is not None:

            if self.worker.isRunning():
                return

        answer = (
            self.input
            .toPlainText()
            .strip()
        )

        if not answer:

            QMessageBox.information(
                self,
                "Empty Answer",
                "Please enter an answer before sending."
            )

            self.input.setFocus()

            return

        # ----------------------------------------------------
        # END COMMAND
        # ----------------------------------------------------

        if self.engine.is_end_command(
            answer
        ):

            self.input.clear()

            self.end_interview()

            return

        # ----------------------------------------------------
        # SHOW USER MESSAGE
        # ----------------------------------------------------

        self.add_chat_message(
            "user",
            answer
        )

        self.input.clear()

        self.input.setEnabled(
            False
        )

        self.send_button.setEnabled(
            False
        )

        self.thinking_label.show()

        self.status_label.setText(
            "● AI Evaluating..."
        )

        self.status_label.setStyleSheet(
            f"color: {BLUE};"
        )

        # ----------------------------------------------------
        # WORKER
        # ----------------------------------------------------

        self.worker = InterviewWorker(
            self.engine,
            answer,
            self
        )

        self.worker.finished_signal.connect(
            self.handle_worker_result
        )

        self.worker.error_signal.connect(
            self.handle_worker_error
        )

        self.worker.finished.connect(
            self.worker_finished
        )

        self.worker.start()

    # ========================================================
    # WORKER RESULT
    # ========================================================

    def handle_worker_result(
        self,
        response
    ):

        self.thinking_label.hide()

        if response is None:

            self.handle_worker_error(
                "The interview engine returned no response."
            )

            return

        if not response.success:

            self.handle_worker_error(
                response.error
                or "Something went wrong."
            )

            return

        # ----------------------------------------------------
        # EVALUATION
        # ----------------------------------------------------

        if response.evaluation:

            self.add_evaluation(
                response.evaluation
            )

        # ----------------------------------------------------
        # FINISHED
        # ----------------------------------------------------

        if response.finished:

            self.interview_running = False

            self.status_label.setText(
                "● Interview Complete"
            )

            self.status_label.setStyleSheet(
                f"color: {GREEN};"
            )

            self.input.setEnabled(
                False
            )

            self.send_button.setEnabled(
                False
            )

            self.end_button.setEnabled(
                False
            )

            self.new_button.setEnabled(
                True
            )

            if response.report:

                self.add_report(
                    response.report
                )

                self.update_stats_from_report(
                    response.report
                )

            return

        # ----------------------------------------------------
        # NEXT QUESTION
        # ----------------------------------------------------

        if response.next_question:

            next_question = (
                response.next_question
            )

            answered = (
                self.engine.session
                .answered_count()
            )

            maximum = (
                self.engine.session
                .max_questions
            )

            self.question_progress.setText(
                f"Question {answered + 1} / {maximum}"
            )

            self.difficulty_label.setText(
                f"Difficulty: {next_question.difficulty}"
            )

            self.average_label.setText(
                f"Average: "
                f"{self.engine.session.average_score():.1f}/10"
            )

            self.add_chat_message(
                "ai",
                next_question.text
            )

            self.status_label.setText(
                "● Interview Running"
            )

            self.status_label.setStyleSheet(
                f"color: {GREEN};"
            )

            self.input.setEnabled(
                True
            )

            self.send_button.setEnabled(
                True
            )

            self.input.setFocus()

    # ========================================================
    # WORKER ERROR
    # ========================================================

    def handle_worker_error(
        self,
        error
    ):

        self.thinking_label.hide()

        self.status_label.setText(
            "● Error"
        )

        self.status_label.setStyleSheet(
            f"color: {RED};"
        )

        self.input.setEnabled(
            True
        )

        self.send_button.setEnabled(
            True
        )

        QMessageBox.critical(
            self,
            "Interview Error",
            error
        )

    # ========================================================
    # WORKER FINISHED
    # ========================================================

    def worker_finished(self):

        self.worker = None

        if self.interview_running:

            self.input.setEnabled(
                True
            )

            self.send_button.setEnabled(
                True
            )

    # ========================================================
    # UPDATE REPORT STATS
    # ========================================================

    def update_stats_from_report(
        self,
        report
    ):

        overall = report.get(
            "overall_score",
            0
        )

        questions = report.get(
            "questions_answered",
            0
        )

        self.question_progress.setText(
            f"Questions: {questions}"
        )

        self.average_label.setText(
            f"Final Average: {overall:.1f}/10"
        )

    # ========================================================
    # END INTERVIEW
    # ========================================================

    def end_interview(self):

        if not self.engine.session:
            return

        if (
            self.engine.session.status
            == "completed"
        ):

            return

        if self.worker is not None:

            if self.worker.isRunning():

                QMessageBox.information(
                    self,
                    "Please Wait",
                    "The AI is currently evaluating an answer."
                )

                return

        confirmation = QMessageBox.question(
            self,
            "End Interview",
            "Are you sure you want to end the interview?\n\n"
            "Your current results will be shown.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:

            return

        try:

            report = (
                self.engine
                .end_interview()
            )

            self.interview_running = False

            self.thinking_label.hide()

            self.input.setEnabled(
                False
            )

            self.send_button.setEnabled(
                False
            )

            self.end_button.setEnabled(
                False
            )

            self.new_button.setEnabled(
                True
            )

            self.status_label.setText(
                "● Interview Ended"
            )

            self.status_label.setStyleSheet(
                f"color: {YELLOW};"
            )

            if report:

                self.add_report(
                    report
                )

                self.update_stats_from_report(
                    report
                )

        except Exception as exc:

            QMessageBox.critical(
                self,
                "End Interview Error",
                str(exc)
            )

    # ========================================================
    # CLOSE EVENT
    # ========================================================

    def closeEvent(
        self,
        event
    ):

        if self.worker is not None:

            if self.worker.isRunning():

                QMessageBox.information(
                    self,
                    "Please Wait",
                    "Please wait for the current AI evaluation to finish."
                )

                event.ignore()

                return

        event.accept()


# ============================================================
# MAIN
# ============================================================

def main():

    app = QApplication(
        sys.argv
    )

    app.setApplicationName(
        "InterviewCoach AI"
    )

    app.setStyle(
        "Fusion"
    )

    window = InterviewApp()

    window.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":
    main()
