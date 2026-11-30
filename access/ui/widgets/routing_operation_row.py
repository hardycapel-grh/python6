from PySide6.QtWidgets import (
    QDialog,
    QWidget,
    QHBoxLayout,
    QComboBox,
    QLineEdit,
    QDoubleSpinBox,
    QPushButton,
    QSizePolicy
)

from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QIntValidator
from ui.dialogs.notes_editor_dialog import (NotesEditorDialog)

ROW_HEIGHT = 26


class RoutingOperationRow(QWidget):

    changed = Signal()
    remove_requested = Signal(QWidget)
    clone_requested = Signal(QWidget)

    def __init__(
        self,
        work_centres,
        instructions,
        parent=None
    ):
        super().__init__(parent)
        self.work_centres = work_centres
        self.instructions = instructions
        self.setSizePolicy(
            QSizePolicy.Preferred,
            QSizePolicy.Fixed
        )

        self.setFixedHeight(
            ROW_HEIGHT
        )

        # ---------------------------------------------------------
        # Operation Number
        # ---------------------------------------------------------
        self.operation_le = QLineEdit()

        self.operation_le.setPlaceholderText("Op")

        self.operation_le.setMaximumWidth(60)
        self.operation_le.setAlignment(
            Qt.AlignCenter
        )

        self.operation_le.setValidator(
            QIntValidator(1, 99999, self)
        )

        self.operation_le.textChanged.connect(
            self.changed
        )

        # ---------------------------------------------------------
        # Description
        # ---------------------------------------------------------
        self.description_le = QLineEdit()
        self.description_le.setPlaceholderText(
            "Operation Description"
        )

        self.description_le.textChanged.connect(
            self.changed
        )

        # ---------------------------------------------------------
        # Work Centre
        # ---------------------------------------------------------
        self.work_centre_cb = QComboBox()

        self.work_centre_cb.setMaximumWidth(
            140
        )

        for wc in self.work_centres:

            self.work_centre_cb.addItem(
                wc.get("code", "")
            )

        self.work_centre_cb.currentIndexChanged.connect(
            self.changed
        )

        # ---------------------------------------------------------
        # Setup Hours
        # ---------------------------------------------------------
        self.setup_hours_sb = QDoubleSpinBox()

        self.setup_hours_sb.setDecimals(2)
        self.setup_hours_sb.setMaximum(9999)
        self.setup_hours_sb.setMinimum(0)

        self.setup_hours_sb.setMaximumWidth(
            90
        )

        self.setup_hours_sb.valueChanged.connect(
            self.changed
        )

        # ---------------------------------------------------------
        # Run Hours
        # ---------------------------------------------------------
        self.run_hours_sb = QDoubleSpinBox()

        self.run_hours_sb.setDecimals(2)
        self.run_hours_sb.setMaximum(9999)
        self.run_hours_sb.setMinimum(0)

        self.run_hours_sb.setMaximumWidth(
            90
        )

        self.run_hours_sb.valueChanged.connect(
            self.changed
        )

        # ---------------------------------------------------------
        # Operation Instruction
        # ---------------------------------------------------------
        self.instruction_cb = QComboBox()
        self.instruction_cb.addItem("")
        self.instruction_cb.setEditable(True)

        for instruction in self.instructions:

            code = instruction.get(
                "instruction_code",
                ""
            )

            title = instruction.get(
                "title",
                ""
            )

            self.instruction_cb.addItem(
                f"{code} - {title}"
            )

        self.instruction_cb.currentIndexChanged.connect(
            self.changed
        )

        # ---------------------------------------------------------
        # Notes
        # ---------------------------------------------------------
        self.notes_text = ""

        self.notes_le = QLineEdit()

        self.notes_le.setReadOnly(True)

        self.notes_le.setPlaceholderText(
            "Double-click to edit notes..."
        )

        self.notes_le.mouseDoubleClickEvent = (
            self._edit_notes
        )

        # ---------------------------------------------------------
        # Remove
        # ---------------------------------------------------------
        self.remove_btn = QPushButton(
            "Remove"
        )

        self.remove_btn.clicked.connect(
            self._on_remove
        )

        # ---------------------------------------------------------
        # Clone
        # ---------------------------------------------------------        

        self.clone_btn = QPushButton(
            "Clone"
        )

        self.clone_btn.clicked.connect(
            self._on_clone
        )

        # ---------------------------------------------------------
        # Layout
        # ---------------------------------------------------------
        layout = QHBoxLayout()

        layout.setContentsMargins(
            0, 0, 0, 0
        )

        layout.setSpacing(4)

        layout.addWidget(
            self.operation_le
        )

        layout.addWidget(
            self.description_le,
            stretch=1
        )

        layout.addWidget(
            self.work_centre_cb
        )

        layout.addWidget(
            self.setup_hours_sb
        )

        layout.addWidget(
            self.run_hours_sb
        )

        layout.addWidget(
            self.instruction_cb,
            stretch=2
        )

        layout.addWidget(
            self.notes_le,
            stretch=1
        )

        layout.addWidget(
            self.clone_btn
        )

        layout.addWidget(
            self.remove_btn
        )

        self.setLayout(layout)

    def sizeHint(self):
        return QSize(
            0,
            ROW_HEIGHT
        )

    def _on_remove(self):

        self.remove_requested.emit(
            self
        )

        self.changed.emit()

    def get_data(self):

        operation = self.operation_le.text().strip()

        if not operation:
            return None

        try:
            operation = int(operation)

        except ValueError:

            return None

        instruction_text = (
            self.instruction_cb.currentText()
            .strip()
        )

        instruction_code = ""

        if instruction_text:
            instruction_code = (
                instruction_text
                .split(" - ")[0]
                .strip()
            )

        return {
            "operation": int(operation),

            "description":
                self.description_le.text().strip(),

            "work_centre":
                self.work_centre_cb.currentText(),

            "instruction_code":
                instruction_code,

            "setup_hours":
                self.setup_hours_sb.value(),

            "run_hours":
                self.run_hours_sb.value(),

            "notes":self.notes_text
        }
    
    def set_data(
        self,
        operation,
        description,
        work_centre,
        setup_hours,
        run_hours,
        instruction_code,
        notes
    ):

        self.operation_le.setText(
            str(operation)
        )

        self.description_le.setText(
            description
        )

        index = self.work_centre_cb.findText(
            work_centre
        )

        if index >= 0:
            self.work_centre_cb.setCurrentIndex(
                index
            )

        self.setup_hours_sb.setValue(
            float(setup_hours)
        )

        self.run_hours_sb.setValue(
            float(run_hours)
        )

        for i in range(
            self.instruction_cb.count()
        ):

            text = self.instruction_cb.itemText(i)

            if (
                text.split(" - ")[0]
                == instruction_code
            ):
                self.instruction_cb.setCurrentIndex(i)
                break



        self.notes_text = notes or ""

        preview = self.notes_text.replace(
            "\n",
            " "
        )

        if len(preview) > 50:
            preview = preview[:50] + "..."

        self.notes_le.setText(
            preview
        )

    def _edit_notes(self, event):

        dlg = NotesEditorDialog(
            self.notes_text,
            self
        )

        if dlg.exec() == QDialog.Accepted:

            self.notes_text = dlg.notes()

            preview = self.notes_text.replace(
                "\n",
                " "
            )

            if len(preview) > 50:
                preview = preview[:50] + "..."

            self.notes_le.setText(
                preview
            )

            self.changed.emit()

    def _on_clone(self):

        self.clone_requested.emit(
            self
        )

        self.changed.emit()            