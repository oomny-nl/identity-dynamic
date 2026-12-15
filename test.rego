package municipality_test

import rego.v1
import data.municipality.decision

valid := {"assigned": true, "device": "compliant", "action": "write_note", "owner_active": true}

test_permitted if {
    decision.allowed with input as valid
}

test_restricted if {
    every change in [{"assigned": false}, {"owner_active": false}, {"action": "approve"}, {"device": "unknown"}] {
        not decision.allowed with input as object.union(valid, change)
    }
}

test_missing if {
    not decision.allowed with input as {}
}
