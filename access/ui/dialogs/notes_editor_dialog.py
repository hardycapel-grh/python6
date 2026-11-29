from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QTextEdit,
    QDialogButtonBox
)


class NotesEditorDialog(QDialog):

    def __init__(self, notes="", parent=None):
        super().__init__(parent)

        self.setWindowTitle("Edit Notes")
        self.resize(600, 400)

        layout = QVBoxLayout(self)

        self.txt_notes = QTextEdit()
        self.txt_notes.setPlainText(notes)

        layout.addWidget(self.txt_notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok |
            QDialogButtonBox.Cancel
        )

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def notes(self):

        return self.txt_notes.toPlainText()