# Can the assistant still save a note?

[Back to the lab](../README.md) · [Recording · 64 s](identity-dynamic.en.mp4)

Local case desk · synthetic data

| Step | Event | Result | Detail |
| --- | --- | --- | --- |
| 1 | Caseworker opens C-17. | 200 | `caseworker-7 / read` |
| 2 | Assistant reads the same case. | 200 | `agent-4 / read` |
| 3 | Workstation risk raised. | – | `device / review` |
| 4 | Save refused. Zero notes. | 403 | `agent-4 / write_note / review_required` |
| 5 | Review completed. | – | `device / compliant` |
| 6 | One note saved. | 200 | `agent-4 / write_note / assigned_and_compliant` |
| 7 | Employment ended. | – | `owner_active / false` |
| 8 | Another save refused. Still one note. | 403 | `agent-4 / write_note / review_required` |
