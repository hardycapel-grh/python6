# Routing Editor

The Routing Editor is used to create and maintain manufacturing routings.

A routing defines the sequence of operations required to manufacture a part, including work centres, setup times, run times, instructions, and operational notes.

Each routing is stored against a Part Number and Revision and can be copied to Shop Orders when production is released.

---

## Routing Header

### Part Number

Select the part number that the routing belongs to.

### Revision

The routing revision identifier.

New revisions can be created when manufacturing processes change.

### Description

Displays the description of the selected part.

### Status

Controls the routing status.

Typical values:

- Draft
- Released
- Obsolete

Only released routings should normally be used for production.

---

## Operations Grid

The operations grid contains the manufacturing steps for the routing.

Each row represents a single operation.

### Operation

The operation number within the routing.

Examples:

- 10
- 20
- 30

Operation numbers are automatically generated when new operations are added.

Operation numbers must be unique within the routing.

### Work Centre

The work centre responsible for performing the operation.

Examples:

- SAW
- LASER
- MACHINE
- WELD
- ASSEMBLY
- SUBCON

### Description

A brief description of the manufacturing activity.

Examples:

- Cut Material
- Laser Cut
- Machine Features
- Final Assembly

### Setup Hours

The time required to prepare the operation before production can begin.

Setup time is typically charged once per batch.

### Run Hours

The time required to manufacture a single item.

Run time is normally multiplied by the production quantity.

### Instruction Code

References a manufacturing instruction or work instruction.

Instruction codes may be linked to controlled documents, procedures, or quality requirements.

### Notes

Additional operational information.

Examples:

- Tooling requirements
- Programming references
- Inspection requirements
- Special manufacturing instructions

Double-click the Notes cell to open the Notes Editor for easier editing of longer text.

---

## Buttons

### Add Operation

Adds a new operation to the routing.

The next available operation number is automatically assigned.

### Delete Operation

Removes the selected operation from the routing.

### Clone Operation

Creates a copy of the selected operation.

The cloned operation is inserted into the routing with a new operation number.

This can significantly reduce data entry when similar operations are required.

### Move Up

Moves the selected operation upward in the routing sequence.

### Move Down

Moves the selected operation downward in the routing sequence.

---

## Copy Routing

The Copy Routing function allows an existing routing to be copied into the current routing.

This can be used when:

- Similar parts share manufacturing processes.
- A new revision is based on an existing revision.
- A routing needs to be used as a template.

After copying, individual operations can be modified as required.

---

## Revision Management

### New Revision

Creates a new routing revision.

The current routing data is copied into the new revision as a starting point.

Changes can then be made without affecting previous revisions.

### Revision History

Multiple revisions of the same routing may exist.

Previous revisions remain available for reference and audit purposes.

---

## Saving

Select **Save Routing** to save the current routing.

Validation checks are performed before saving.

Typical checks include:

- Part Number entered.
- Revision entered.
- Unique operation numbers.
- Valid numeric setup hours.
- Valid numeric run hours.

---

## Notes

- Operation numbers should generally be spaced in increments of 10.
- Routings should be reviewed before being released for production.
- Changes to released routings should be controlled through revision changes.
- Shop Orders receive their own copy of a routing when loaded from the master routing.
- Changes made to a Shop Order routing do not affect the master routing.

---


## Crib

- Select an inventory item from the left pane. (Use the search or the drop down to aid searching through the inventory items).
- Click 'Add Operation' to add a new operation. 
- Click 'Save Routing' to save the edited routing.
- Click 'Copy from' to copy a routing from another part.

---

# End of File