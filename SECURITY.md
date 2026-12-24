# Security

**strategic-workforce-plan** is a portfolio project: a workforce plan on **synthetic** HR data, with a report, a workbook and a browser tool.
It holds no real personal data and runs no service.

## Reporting a problem

Please report it privately, not as a public issue:
**[Report a vulnerability](https://github.com/D0M3N1C0X/strategic-workforce-plan/security/advisories/new)** (the *Security* tab).
Say what you ran and what happened. It is maintained by one person: expect an answer within a week.

## What it is built to withstand

- **The browser tool keeps your file on your machine.** It runs in the page: a file you load is read in your browser and sent nowhere; a content security policy limits the page to its own files from the same site. The working file is encrypted (AES-GCM) with a password only the user knows.
- **A staff list can be kept on the device, if the user asks.** It stays in the browser's storage for 90 days, encrypted with a password (AES-GCM, key from PBKDF2-SHA-256 with 600,000 rounds) that is never stored, so the other HR tools of the same site can open it. Only its date, the number of people and which kinds of column it has are readable without the password. Columns with names, emails, tax codes, phone numbers or bank accounts are never kept. The code is in `web/shelf/`, copied from [the site](https://github.com/D0M3N1C0X/d0m3n1c0x.github.io/tree/main/shelf).
- **The pipeline reads only its own files** and the official sources named in the docs, with the date they were read.
- **Dependencies are pinned** and the outputs are rebuilt and compared in CI, so a changed package shows up as a
  changed file. CodeQL scans the code and the workflows on every change; Dependabot raises security fixes.

## What it does not try to do

- It is not a product to deploy for real employee data without a review of your own: the method is the point.
- It gives no legal, payroll or tax advice.
