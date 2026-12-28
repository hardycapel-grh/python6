"""
Material Requirements Service

Generates material requirements from Shop Order BOMs.

Version 1:
- Calculates material demand.
- Identifies Make/Buy.
- Creates or updates requirements.
- Prevents duplicate requirements.
- Records audit and developer logs.

Does not:
- Allocate inventory.
- Create Purchase Orders.
- Create child Shop Orders.
- Issue materials.
"""

from datetime import datetime
from decimal import Decimal, InvalidOperation

from pymongo import ASCENDING

from ui.components.logger_utils import log_event


class MaterialRequirementsService:

    def __init__(self, mongo):
        self.mongo = mongo

        self.collection = mongo.material_requirements

        # Prevent duplicate requirements for the same BOM line.
        self.collection.create_index(
            [
                ("sho_number", ASCENDING),
                ("bom_line_id", ASCENDING)
            ],
            unique=True,
            name="unique_shop_order_bom_line"
        )

    # ---------------------------------------------------------
    # Calculate required quantity
    # ---------------------------------------------------------
    def calculate_required_quantity(
        self,
        bom_line,
        shop_order_qty
    ):

        try:
            bom_qty = Decimal(
                str(bom_line.get("quantity", 0))
            )

            order_qty = Decimal(
                str(shop_order_qty)
            )

        except (InvalidOperation, TypeError, ValueError):
            raise ValueError(
                "Invalid BOM or Shop Order quantity."
            )

        if not bom_qty.is_finite() or not order_qty.is_finite():
            raise ValueError(
                "BOM and Shop Order quantities must be finite."
            )

        if bom_qty <= 0 or order_qty <= 0:
            raise ValueError(
                "BOM and Shop Order quantities must be positive."
            )

        # BOM quantities are per assembly.
        required_qty = bom_qty * order_qty

        return float(required_qty)

    # ---------------------------------------------------------
    # Generate requirements
    # ---------------------------------------------------------
    def generate_for_shop_order(
        self,
        sho_number,
        performed_by,
        validate_only=False
    ):

        shop_order = self.mongo.shop_orders.find_one({
            "sho_number": sho_number
        })

        if not shop_order:
            raise ValueError(
                f"Shop Order {sho_number} not found."
            )

        status = shop_order.get("status")

        if validate_only:
            allowed_statuses = ("new", "released")
        else:
            allowed_statuses = ("released",)

        if status not in allowed_statuses:
            raise ValueError(
                f"Cannot process material requirements "
                f"for Shop Order {sho_number} "
                f"with status '{status}'."
            )

        shop_bom = shop_order.get("shop_bom", [])

        if not shop_bom:
            raise ValueError(
                f"Shop Order {sho_number} has no BOM."
            )

        # -----------------------------------------------------
        # Validate and prepare all requirements first
        # -----------------------------------------------------
        prepared = []
        seen_line_ids = set()

        for line in shop_bom:

            line_id = line.get("line_id")

            if not line_id:
                raise ValueError(
                    "A Shop Order BOM line has no line_id. "
                    "Save the Shop Order BOM before generating "
                    "material requirements."
                )

            if line_id in seen_line_ids:
                raise ValueError(
                    f"Duplicate BOM line ID: {line_id}"
                )

            seen_line_ids.add(line_id)

            part_number = line.get(
                "component_part_number"
            )

            revision = line.get(
                "component_revision"
            )

            if not part_number or not revision:
                raise ValueError(
                    f"Incomplete component details "
                    f"on BOM line {line_id}."
                )

            inventory_item = self.mongo.inventory.find_one({
                "part_number": part_number,
                "revision": revision
            })

            if not inventory_item:
                raise ValueError(
                    f"Inventory item {part_number} "
                    f"Rev {revision} not found."
                )

            supply_method = inventory_item.get(
                "make_buy"
            )

            if supply_method not in ("Make", "Buy"):
                raise ValueError(
                    f"Invalid Make/Buy setting for "
                    f"{part_number} Rev {revision}."
                )

            required_qty = (
                self.calculate_required_quantity(
                    line,
                    shop_order.get("qty", 0)
                )
            )

            quantity_type = line.get(
                "quantity_type",
                "Fixed"
            )

            if quantity_type not in (
                "Fixed",
                "As Required",
                "Provisioned"
            ):
                raise ValueError(
                    f"Invalid quantity type for "
                    f"{part_number}: {quantity_type}"
                )

            # As Required quantities need confirmation
            # before future provisioning.
            quantity_confirmed = (
                quantity_type != "As Required"
            )

            prepared.append({
                "sho_number": sho_number,
                "wo_number": shop_order.get("wo_number"),
                "so_number": shop_order.get("so_number"),

                "bom_line_id": line_id,

                "component_part_number": part_number,
                "component_revision": revision,

                "quantity_per_assembly": line.get(
                    "quantity"
                ),

                "shop_order_qty": shop_order.get(
                    "qty"
                ),

                "required_qty": required_qty,

                "quantity_type": quantity_type,
                "quantity_confirmed": quantity_confirmed,

                "uom": line.get("uom", ""),

                "supply_method": supply_method,

                "required_date": shop_order.get(
                    "req_date"
                )
            })

        # -----------------------------------------------------
        # Validation only - do not write to MongoDB
        # -----------------------------------------------------
        if validate_only:

            return {
                "sho_number": sho_number,
                "valid": True,
                "total": len(prepared)
            }

        # -----------------------------------------------------
        # Save requirements
        # -----------------------------------------------------
        now = datetime.utcnow()
        created_count = 0
        updated_count = 0

        for requirement in prepared:

            key = {
                "sho_number": requirement["sho_number"],
                "bom_line_id": requirement["bom_line_id"]
            }

            existing = self.collection.find_one(key)

            if existing:
                # Version 1 does not reconcile requirements.
                # Existing demand is left unchanged.
                updated_count += 1
                continue

            document = {
                **requirement,

                "allocated_qty": 0,
                "issued_qty": 0,

                "status": "pending",

                "created_at": now,
                "created_by": performed_by,

                "updated_at": now,
                "updated_by": performed_by
            }

            result = self.collection.update_one(
                key,
                {
                    "$setOnInsert": document
                },
                upsert=True
            )

            if result.upserted_id is not None:
                created_count += 1
            else:
                updated_count += 1

        # -----------------------------------------------------
        # Audit successful generation
        # -----------------------------------------------------
        self.mongo.audit(
            event="material_requirements.generate",
            performed_by=performed_by,
            target=sho_number,
            details={
                "created": created_count,
                "existing": updated_count
            }
        )

        log_event(
            "info",
            "Material requirements generated",
            user=performed_by,
            sho_number=sho_number,
            created=created_count,
            existing=updated_count
        )

        return {
            "sho_number": sho_number,
            "created": created_count,
            "existing": updated_count,
            "total": len(prepared)
        }

    # ---------------------------------------------------------
    # Retrieve requirements
    # ---------------------------------------------------------
    def get_requirements(self, sho_number):

        return list(
            self.collection.find({
                "sho_number": sho_number
            }).sort("component_part_number", ASCENDING)
        )