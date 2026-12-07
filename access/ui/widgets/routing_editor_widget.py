from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QScrollArea,
    QFrame,
    QSizePolicy,
    QMessageBox,
    QInputDialog
)

from PySide6.QtCore import Signal

from ui.widgets.routing_operation_row import (
    RoutingOperationRow
)



class RoutingEditorWidget(QWidget):

    save_requested = Signal(dict)
    dirty_changed = Signal(bool)
    copy_requested = Signal()

    def __init__(
        self,
        work_centres,
        instructions,
        show_save_button=True,
        show_copy_button=True,
        parent=None
    ):
        super().__init__(parent)
        self.work_centres = work_centres
        self.instructions = instructions
        self.is_dirty = False
        self.block_dirty_signals = False
        self.operation_rows = []

        # ---------------------------------------------------------
        # Buttons
        # ---------------------------------------------------------
        self.show_save_button = show_save_button
        self.show_copy_button = show_copy_button

        self.add_btn = QPushButton(
            "Add Operation"
        )

        self.save_btn = QPushButton(
            "Save Routing"
        )

        self.copy_from_btn = QPushButton(
            "Copy Routing From..."
        )

        self.copy_from_btn.clicked.connect(
            self.copy_requested.emit
        )

        self.add_btn.clicked.connect(
            self._add_operation
        )

        self.save_btn.clicked.connect(
            self._save_routing
        )

        self.save_btn.setVisible(
            self.show_save_button
        )

        self.copy_from_btn.setVisible(
            self.show_copy_button
        )

        # ---------------------------------------------------------
        # Operations Container
        # ---------------------------------------------------------
        self.operations_container = QWidget()

        self.operations_container.setSizePolicy(
            QSizePolicy.Preferred,
            QSizePolicy.Maximum
        )

        self.operations_layout = QVBoxLayout()

        self.operations_layout.setSpacing(0)

        self.operations_layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        self.operations_container.setLayout(
            self.operations_layout
        )

        # ---------------------------------------------------------
        # Scroll Area
        # ---------------------------------------------------------
        scroll = QScrollArea()

        scroll.setWidgetResizable(True)

        scroll.setWidget(
            self.operations_container
        )

        # ---------------------------------------------------------
        # Toolbar
        # ---------------------------------------------------------
        toolbar = QHBoxLayout()

        toolbar.setContentsMargins(
            0,
            0,
            0,
            0
        )

        toolbar.addWidget(
            self.add_btn
        )

        toolbar.addWidget(
            self.save_btn
        )

        toolbar.addWidget(
            self.copy_from_btn
        )

        toolbar.addStretch()

        # ---------------------------------------------------------
        # Main Layout
        # ---------------------------------------------------------
        layout = QVBoxLayout()

        layout.addLayout(
            toolbar
        )

        layout.addWidget(
            scroll
        )

        layout.setContentsMargins(
            6,
            6,
            6,
            6
        )

        self.setLayout(layout)

    # ---------------------------------------------------------
    # Dirty Handling
    # ---------------------------------------------------------
    def _set_dirty(self, value):

        if self.block_dirty_signals:
            return

        self.is_dirty = value

        self.dirty_changed.emit(value)

    def _clear_dirty(self):

        self._set_dirty(False)

    # ---------------------------------------------------------
    # Add Operation
    # ---------------------------------------------------------
    def _add_operation(self):

        next_operation = 10

        existing_ops = self.get_routing_data()

        if existing_ops:

            try:

                highest_op = max(
                    int(op.get("operation", 0))
                    for op in existing_ops
                )

                next_operation = highest_op + 10

            except (TypeError, ValueError):

                next_operation = 10

        row = RoutingOperationRow(
            self.work_centres,
            self.instructions
        )

        row.operation_le.setText(
            str(next_operation)
        )

        row.remove_requested.connect(
            self._remove_operation
        )

        row.changed.connect(
            lambda: self._set_dirty(True)
        )

        row.clone_requested.connect(
            self._clone_operation
        )

        frame = QFrame()

        frame_layout = QVBoxLayout(frame)

        frame_layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        frame_layout.setSpacing(0)

        frame_layout.addWidget(row)

        self.operations_layout.addWidget(
            frame
        )

        self._set_dirty(True)

        self.operation_rows.append(row)


        return row

    # ---------------------------------------------------------
    # Remove Operation
    # ---------------------------------------------------------
    def _remove_operation(
        self,
        row_widget
    ):

        row_widget.setParent(None)

        row_widget.deleteLater()

        self._set_dirty(True)

    # ---------------------------------------------------------
    # Clear Operations
    # ---------------------------------------------------------
    def clear_operations(self):

        while self.operations_layout.count() > 0:

            item = self.operations_layout.takeAt(0)

            widget = item.widget()

            if widget:

                widget.setParent(None)

                widget.deleteLater()

    # ---------------------------------------------------------
    # Load Existing Operation
    # ---------------------------------------------------------
    def add_operation(
        self,
        operation,
        description,
        work_centre,
        setup_hours,
        run_hours,
        instruction_code,
        notes
    ):

        row = RoutingOperationRow(
            self.work_centres,
            self.instructions
        )

        row.set_data(
            operation=operation,
            description=description,
            work_centre=work_centre,
            setup_hours=setup_hours,
            run_hours=run_hours,
            instruction_code=instruction_code,
            notes=notes
        )

        row.remove_requested.connect(
            self._remove_operation
        )

        row.clone_requested.connect(
            self._clone_operation
        )

        row.changed.connect(
            lambda: self._set_dirty(True)
        )

        frame = QFrame()

        frame_layout = QVBoxLayout(frame)

        frame_layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        frame_layout.setSpacing(0)

        frame_layout.addWidget(row)

        self.operations_layout.addWidget(
            frame
        )

    # ---------------------------------------------------------
    # Extract Routing Data
    # ---------------------------------------------------------
    def get_routing_data(self):

        operations = []

        for i in range(
            self.operations_layout.count()
        ):

            frame = (
                self.operations_layout
                .itemAt(i)
                .widget()
            )

            if not frame:
                continue

            row = frame.findChild(
                RoutingOperationRow
            )

            if not row:
                continue

            data = row.get_data()

            if data:
                operations.append(data)


        # ---------------------------------------------------------
        # Validate operation numbers
        # ---------------------------------------------------------
        operation_numbers = [
            op["operation"]
            for op in operations
        ]

        duplicates = {
            op
            for op in operation_numbers
            if operation_numbers.count(op) > 1
        }

        if duplicates:

            duplicate_text = ", ".join(
                str(op)
                for op in sorted(duplicates)
            )

            raise ValueError(
                f"Duplicate operation numbers found: "
                f"{duplicate_text}"
            )

        # ---------------------------------------------------------
        # Sort by operation number
        # ---------------------------------------------------------
        operations.sort(
            key=lambda op: op["operation"]
        )

        return operations

    # ---------------------------------------------------------
    # Save
    # ---------------------------------------------------------

    def _save_routing(self):
        try:

            self.save_requested.emit({
                "operations":
                    self.get_routing_data()
            })

            self._clear_dirty()

        except ValueError as e:

            QMessageBox.warning(
                self,
                "Invalid Routing",
                str(e)
            )

    def _clone_operation(
        self,
        source_row
    ): 
        data = source_row.get_data()

        if not data:
            return   

        next_operation = 10

        routing = self.get_routing_data()

        if routing:

            highest = max(
                op["operation"]
                for op in routing
            )

            next_operation = highest + 10        

        self.add_operation(
            operation=next_operation,
            description=data["description"],
            work_centre=data["work_centre"],
            instruction_code=data["instruction_code"],
            setup_hours=data["setup_hours"],
            run_hours=data["run_hours"],
            notes=data["notes"]
        )

        self._set_dirty(True)

    def load_operations(self, operations):

        self.clear_operations()

        for op in operations:

            self.add_operation(
                operation=op.get("operation", ""),
                description=op.get("description", ""),
                work_centre=op.get("work_centre", ""),
                setup_hours=op.get("setup_hours", 0),
                run_hours=op.get("run_hours", 0),
                instruction_code=op.get(
                    "instruction_code",
                    ""
                ),
                notes=op.get("notes", "")
            )

        self._set_dirty(True)