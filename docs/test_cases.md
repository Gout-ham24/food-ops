# Test Cases

Automated results are in test_results.txt. Fill the Result column for manual tests after running them.

| ID | Story | Steps | Expected | Result |
|----|-------|-------|----------|--------|
| TC01 | US05 | Log in with a wrong password | Generic error | Pass |
| TC02 | US01 | Admin adds a QC user | User is listed with role QC | Pass |
| TC03 | US01 | Operator opens /users | 403 page | Pass |
| TC04 | US02 | Add the same supplier code twice | Second one rejected | Pass |
| TC05 | US03, US04 | Import the four sample files | Bad rows listed with reasons | Pass |
| TC06 | US06 | Add a receipt with quantity 0 | Rejected | Pass |
| TC07 | US07 | Output plus waste above input | Rejected | Pass |
| TC08 | US08 | Submit a draft batch | Status Submitted | Pass |
| TC09 | US09, US10 | Enter a test dated in the past | Both dates stored | Pass |
| TC10 | US11, US12 | Reject without a reason | Rejected with message | Pass |
| TC11 | US12 | Reject, edit, resubmit, pass, approve | Status Approved | Pass |
| TC12 | US13 | Report for November 2026 sample data only | Yield 89.32, wastage 6.59, rejection 25.00 | Pass |
| TC13 | US14 | Download CSV and PDF | Totals match the screen | Pass |
| TC14 | US15 | Open the audit trail after an approval | Change shows user and time | Pass |
| - | US16 | Notifications (stretch) | Not built | N/A |
