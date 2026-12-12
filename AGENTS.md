# Architecture rules

- Validate public lead submissions in the database insertion policy against the active form's required fields, bounds, urgency options, and initial status; browser validation alone cannot protect direct requests.
- Keep public lead reads, updates, and deletes denied; contact information must not become accessible while accepting public submissions.