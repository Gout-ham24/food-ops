# User Stories: Food Plant Operations Management App

Priority: M = must have, S = stretch

| ID | Role | Story | Acceptance criteria | P |
|----|------|-------|---------------------|---|
| US01 | Admin | As an Admin, I want to manage users and roles, so that access is controlled. | Each user has one role. Blocked actions return "403 Forbidden". | M |
| US02 | Admin | As an Admin, I want to manage master data, so that all entries use consistent values. | Duplicate codes are rejected. Records in use are deactivated, not deleted. | M |
| US03 | Admin | As an Admin, I want to import historical data, so that past records are preserved. | A bad row does not stop the import. Reused batch numbers stay separate records. | M |
| US04 | Admin | As an Admin, I want a validation report, so that I can correct data problems. | Each rejected or flagged row shows file, row number and reason. | M |
| US05 | All users | As a user, I want to log in securely, so that my actions are traceable. | Passwords are stored hashed. Wrong credentials show a generic error. | M |
| US06 | Operator | As an Operator, I want to record raw material receipts, so that stock is traceable to suppliers. | Supplier must exist. Quantity must be above zero. | M |
| US07 | Operator | As an Operator, I want to create production batches, so that input, output and waste are tracked. | Values cannot be negative. Output plus waste cannot exceed input. | M |
| US08 | Operator | As an Operator, I want to submit a batch for approval, so that it gets verified. | Status changes from Draft to Submitted. Submitted batches are locked. | M |
| US09 | QC | As a QC user, I want to record test results, so that batch quality is documented. | Each result is linked to one batch and marked Pass or Fail. | M |
| US10 | QC | As a QC user, I want to enter late results, so that test dates stay accurate. | Test date and entry date are stored separately. Future test dates are rejected. | M |
| US11 | Supervisor | As a Supervisor, I want a pending approvals list, so that no batch is missed. | Only Submitted batches appear, oldest first. | M |
| US12 | Supervisor | As a Supervisor, I want to approve or reject batches, so that only verified data is accepted. | Rejection requires a reason. Users cannot approve their own batches. | M |
| US13 | Supervisor | As a Supervisor, I want yield, wastage and rejection reports, so that I can find problem areas. | Filter by date and line. Totals match a manual calculation. | M |
| US14 | Supervisor | As a Supervisor, I want to export reports, so that I can share them. | CSV and PDF show the same totals as the screen. | M |
| US15 | Supervisor | As a Supervisor, I want an audit trail, so that every change is traceable. | Shows user, time, old value and new value. It cannot be edited. | M |
| US16 | Supervisor | As a Supervisor, I want approval alerts and a daily summary, so that I act on time. | An alert is sent on submission. The summary runs at a set time. | S |