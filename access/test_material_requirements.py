from services.mongo_service import MongoService

from services.material_requirements_service import (
    MaterialRequirementsService
)


def main():

    mongo = MongoService()

    service = MaterialRequirementsService(
        mongo
    )

    sho_number = 40


    # Generate requirements
    result = service.generate_for_shop_order(
        sho_number=sho_number,
        performed_by="hardycapel"
    )

    print("Generation result:")
    print(result)

    # Retrieve requirements
    requirements = service.get_requirements(
        sho_number
    )

    print("\nMaterial Requirements:")

    for requirement in requirements:

        print(
            requirement["component_part_number"],
            requirement["component_revision"],
            requirement["required_qty"],
            requirement["uom"],
            requirement["supply_method"],
            requirement["status"]
        )


if __name__ == "__main__":
    main()