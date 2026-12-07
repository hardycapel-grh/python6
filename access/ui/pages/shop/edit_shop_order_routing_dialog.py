from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton
)

from ui.widgets.routing_editor_widget import (
    RoutingEditorWidget
)


class EditShopOrderRoutingDialog(QDialog):

    def __init__(
        self,
        work_centres,
        instructions,
        routing,
        parent=None
        ):
        super().__init__(parent)

        self.setWindowTitle(
            "Edit Shop Order Routing"
        )

        self.resize(1200, 700)

        self.editor = RoutingEditorWidget(
            work_centres,
            instructions,
            show_save_button=False,
            show_copy_button=False
        )

        # Load existing routing
        for op in routing:

            self.editor.add_operation(
                operation=op.get(
                    "operation",
                    ""
                ),
                description=op.get(
                    "description",
                    ""
                ),
                work_centre=op.get(
                    "work_centre",
                    ""
                ),
                setup_hours=op.get(
                    "setup_hours",
                    0
                ),
                run_hours=op.get(
                    "run_hours",
                    0
                ),
                instruction_code=op.get(
                    "instruction_code",
                    ""
                ),
                notes=op.get(
                    "notes",
                    ""
                )
            )

        btn_ok = QPushButton("OK")
        btn_cancel = QPushButton("Cancel")

        btn_ok.clicked.connect(
            self.accept
        )

        btn_cancel.clicked.connect(
            self.reject
        )

        buttons = QHBoxLayout()

        buttons.addStretch()

        buttons.addWidget(btn_ok)
        buttons.addWidget(btn_cancel)

        layout = QVBoxLayout(self)

        layout.addWidget(self.editor)

        layout.addLayout(buttons)

    def routing_data(self):

        return self.editor.get_routing_data()

    def _edit_routing(self):

        dlg = EditShopOrderRoutingDialog(
            self.mongo.work_centres.find(
                {"active": True}
            ),
            self.mongo.operation_instructions.find(
                {"active": True}
            ),
            self.shop_order.get(
                "shop_routing",
                []
            ),
            self
        )

        if dlg.exec() != QDialog.Accepted:
            return

        self.shop_order["shop_routing"] = (
            dlg.routing_data()
        )

        self.mongo.shop_orders.update_one(
            {
                "sho_number":
                    self.shop_order["sho_number"]
            },
            {
                "$set": {
                    "shop_routing":
                        self.shop_order["shop_routing"]
                }
            }
        )

        self._load_shop_routing()

