# RELATIONSHIP EXAMPLES

## Equivalent
Left: Commanders shall review access permissions each year.
Right: Installation commanders must conduct an annual review of access privileges.

Primary relationship: EQUIVALENT
Notes: Same actor class, action, object, timing, and authority.

## Refining
Left: Commanders shall review access permissions annually.
Right: Commanders shall review access permissions annually and document deficiencies within 30 days.

Primary relationship: REFINING
Direction: right_to_left
Notes: Right preserves the original requirement and adds documentation and remediation detail.

## Restricting
Left: Personnel may access the system when authorized.
Right: Only security-cleared personnel may access the system when authorized by the commander.

Primary relationship: RESTRICTING
Direction: right_to_left
Notes: Right narrows actor scope and adds an approval condition.

## Contradicting
Left: Records shall be retained for five years.
Right: Records must be destroyed after three years.

Primary relationship: CONTRADICTING
Notes: Incompatible timing requirements for the same object and action domain.

## Sentence Group
Sentence 1: Commanders shall conduct annual reviews.
Sentence 2: Reviews must be documented.
Sentence 3: Deficiencies must be corrected within 30 days.

Sentence-group meaning: Annual Review Governance
This group should be compared to other operational units even when another policy expresses the same meaning in one sentence or a table row.
