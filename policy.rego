package municipality

import rego.v1

default decision := {"allowed": false, "rule": "review_required"}

decision := {"allowed": true, "rule": "assigned_and_compliant"} if {
    input.assigned == true
    input.device == "compliant"
    input.action in {"read", "write_note"}
    input.owner_active == true
}
