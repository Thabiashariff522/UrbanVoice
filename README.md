# UrbanVoice — Tamil Nadu civic issue reporting prototype

UrbanVoice is a student-project prototype that demonstrates how residents can report local civic issues and how a municipal staff user can track and update those reports. It is **not connected to any government system** and does not send complaints to a real municipality.

## Main features

### Citizen side
- Create an account and log in.
- Select a district, local body and ward.
- Report an issue under a category (road damage, water supply, street lights, garbage, drainage, public toilets, parks/trees or other).
- Add a title, description and optional before-repair photo.
- Optionally share browser GPS coordinates.
- See complaint status and open the complaint detail page.
- Add community comments and vote on whether an issue is resolved.
- Submit suggestions separately from complaints.
- Receive a warning when recent reports exist for the same local body, ward and category.

### Municipal staff demo side
- Sign in with the seeded demo staff account.
- View submitted complaints and basic ward/local-body totals.
- Change status to Submitted, In Progress or Resolved.
- Optionally upload an after-repair photo.
- See citizen feedback votes. Votes do not automatically change the staff-set status.
- Add local-body records and ward counts for testing.

### Community insights
- EcoScore is a prototype ratio: resolved complaints divided by all complaints, multiplied by 100.
- GeoScore is a prototype participation indicator based on feedback votes relative to complaint count. It is not an official environmental or government score.
- Hotspots group reports by local body and ward; map links are shown when GPS coordinates are available.

### Language
- The interface supports English and Tamil. Use the language switch in the top navigation; the choice is kept while navigating and after logging in/out.
- Static interface labels, headings, instructions, common status/category names and district names are translated.
- User-entered content (complaint titles/descriptions/comments/suggestions) and official local-body names are shown as entered and are not machine-translated.

## Run on Windows

Open PowerShell in the folder that contains `app.py` (the inner `UrbanVoice` folder after extracting the ZIP), then run:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py app.py
```

Open <http://127.0.0.1:5000> in your browser.

If PowerShell blocks virtual-environment activation, use the environment's Python directly:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

## Demo account and deployment security

The local demo staff account is created by the application for testing. Do not publish or reuse demo credentials on a public deployment. Before opening a public demo, review the database seed logic in `app.py`, remove or disable any known demo accounts, and create a new staff account with a unique strong password through a secure administrative process. Never commit a populated `urbanvoice.db` file or real user uploads.

## Important prototype limitations

- The database starts with only a few **example** local-body records. It is not a complete or verified Tamil Nadu local-body/ward directory. Confirm official names and ward boundaries from current government sources before any real use.
- The demo staff role can see all complaints in this prototype; it is not restricted to one municipality/ward.
- This is a local demonstration. Before public deployment, add CSRF protection, rate limiting, stronger staff account administration and role scoping, audit logs, backups, privacy/retention rules, secure production secrets, HTTPS, upload scanning and appropriate accessibility/security testing.
- Do not collect Aadhaar, voter ID or other unnecessary identity documents. Do not upload real citizens' personal data during the demonstration.

## Files

- `app.py` — Flask routes, database setup and application logic.
- `templates/` — citizen, staff and shared pages.
- `static/style.css` — responsive styling.
- `static/uploads/` — uploaded demonstration photos.
- `tests_smoke.py` — a small local smoke test (run after installing Flask).


## Tamil Nadu corporation data and branding update

- The app seeds the 25 Municipal Corporations shown in the Tamil Nadu urban-local-bodies reference list (district and ward-count values as listed there). The reference page is: https://en.wikipedia.org/wiki/List_of_urban_local_bodies_in_Tamil_Nadu. Verify details against current Government of Tamil Nadu records before any real-world use; this is a student prototype.
- The app also keeps a few sample Municipality and Town Panchayat entries. Add more through the staff reference-data page only after checking official records.
- The header uses the Government of Tamil Nadu state emblem from Wikimedia Commons: https://commons.wikimedia.org/wiki/File:Seal_of_Tamil_Nadu.svg (public-domain status stated on that file page). The decorative Tamil Nadu outline watermark is adapted from https://commons.wikimedia.org/wiki/File:Tamil_Nadu_outline_shape.svg (CC BY-SA 4.0; attribution to Planemad / Datameet Maps). The watermark is decorative, not a boundary or navigation map.

## Updated prototype score rules

- **EcoScore** is based on environmental categories (Water supply, Garbage, Drainage, Parks & trees): 70% resolved-report rate and 30% positive citizen confirmation when feedback votes exist. If no feedback exists, the score uses the resolution component alone. If there are no environmental reports, it displays “No data yet”.
- **GeoScore** is 50% ward coverage (wards with at least one report divided by the local body's ward count) plus 50% response spread (reported wards with a staff status update divided by wards with reports). If there are no reports, it displays “No data yet”.
- Citizens help by reporting genuine issues in the correct ward and confirming the outcome. Municipal staff help by updating progress and resolving issues across wards. GPS is optional and never earns points. These are project indicators, not official government ratings.


## Updated sustainability scoring and suggestions (v2)

EcoScore counts these environmental categories: Water supply, Garbage, Plastic waste, Drainage, Public toilets, Parks & trees, Tree cutting, Air pollution, and Water wastage. It is the environmental complaint resolution rate when no citizen feedback votes exist; when votes exist, the score is 70% resolution rate plus 30% positive citizen confirmation rate. Road damage and Street lights are not counted as environmental reports.

GeoScore continues to measure ward coverage and staff action across wards. GPS is optional and never earns points.

Suggestions are stored in the SQLite `suggestions` table. The table now includes status, staff_response, and updated_at. Citizens can view their submissions at `/my-suggestions`; municipal staff can review and update them at `/staff/suggestions` with statuses Submitted, Under Review, Accepted, Implemented, or Rejected. Existing databases are migrated automatically when the app starts; existing suggestions are preserved.

## December 2026 update
- The home-page placeholder city illustration is now a locally bundled Tamil Nadu eco-city illustration (`static/images/tamilnadu-clean-environment.png`), so it does not depend on a remote image host.
- Citizen resolution feedback is available only after staff marks a complaint as `Resolved`.
- Each signed-in citizen can submit one feedback vote per complaint and later change that same vote. The existing unique `(complaint_id, user_id)` rule is preserved using SQLite upsert, so changing feedback updates the original vote instead of creating duplicates.
- EcoScore uses the latest saved vote from each citizen. Feedback does not automatically change the official complaint status.


## UrbanVoice requested updates (v4)

- The homepage hero now uses the supplied UrbanVoice Tamil Nadu artwork.
- The decorative Tamil Nadu watermark is slightly more visible.
- The homepage local-body total is calculated from the `local_bodies` table at runtime.
- Complaint submission now asks for a district first and displays only local bodies in that district. The server also verifies that the selected local body belongs to the submitted district before saving.
- Staff accounts have an assigned `local_body_id`. The dashboard, complaint detail access, complaint status updates, and staff suggestion review are restricted to that assigned local body.
- The seeded demo staff account is assigned to Coimbatore Municipal Corporation. Existing staff accounts without an assignment must be assigned a local body in the database before they can use the staff workspace.

## Version 5 — Admin Management Module

- A seeded administrator account is created on first database initialization: `admin@urbanvoice.local` / `Admin@123`.
- Admin login redirects to `/admin` and displays an Admin navigation link. The dashboard shows live totals for staff, assigned staff, unassigned staff and complaints.
- Admins can create staff accounts with a name, email, password, district and local-body assignment; review all staff and current assignments; and reassign staff to a different local body.
- Admin routes are restricted to the `admin` role. Staff retain their existing complaint/suggestion dashboards and can access only complaints and suggestions for their assigned local body. Citizens retain their own complaint and suggestion areas.
- Public registration continues to create citizen accounts only. Staff accounts are created by an administrator.
- The default admin password is a demonstration credential. Change it before any deployment; use a strong secret key, HTTPS, CSRF protection, rate limiting and audit logging before real-world use.

## Version 5 — Admin Management Module

- A seeded administrator account is created on first database initialization: `admin@urbanvoice.local` / `Admin@123`.
- Admin login redirects to `/admin` and displays an Admin navigation link. The dashboard shows live totals for staff, assigned staff, unassigned staff and complaints.
- Admins can create staff accounts with a name, email, password, district and local-body assignment; review all staff and current assignments; and reassign staff to a different local body.
- Admin routes are restricted to the `admin` role. Staff retain their existing complaint/suggestion dashboards and can access only complaints and suggestions for their assigned local body. Citizens retain their own complaint and suggestion areas.
- Public registration continues to create citizen accounts only. Staff accounts are created by an administrator.
- The default admin password is a demonstration credential. Change it before any deployment; use a strong secret key, HTTPS, CSRF protection, rate limiting and audit logging before real-world use.


## Deploy on Render (student demonstration)

This repository includes a `render.yaml` blueprint and a `Procfile`.

1. Push the deployment-ready project to a GitHub repository.
2. In Render, choose **New + → Blueprint**, connect the repository, and select `render.yaml`.
3. Render will create a web service and a persistent disk mounted at `/var/data`.
4. Confirm `URBANVOICE_SECRET` and `URBANVOICE_DATA_DIR` are present. The blueprint generates the secret key automatically. Before first deployment, add `ADMIN_PASSWORD` and `STAFF_PASSWORD` as strong, unique Render environment variables. Optionally set `ADMIN_EMAIL` and `STAFF_EMAIL`; defaults are the local demo email addresses. Without these password variables, production demo accounts are not created.
5. Deploy and open the `onrender.com` URL shown by Render.

The persistent disk stores the SQLite database and uploaded photos across restarts. Persistent disks and some Render features may require a paid plan; check the current plan and pricing before deploying. Do not assume the free tier includes persistent storage.

### Before making the site public

- Remove any demo database/accounts and use unique strong passwords.
- Do not upload real citizen personal data or sensitive photos.
- This is a student prototype, not an official government complaint channel.
- The current prototype still needs additional production controls such as CSRF protection, rate limiting, staff role scoping, audit logs, moderation, backups and a privacy/retention policy.
👩‍💻 Project Team

UrbanVoice – Team Members

All four team members collaboratively contributed to the design, development, implementation, testing, and documentation of this project.

S.No| Team Member | Role
1| THABIA BS | Co-Developer
2| PRABHA A | Co-Developer
3| KAVIPRIYA M | Co-Developer
4| MEERA JASMINE D | Co-Developer

Institution: Anna University Regional Campus, Madurai

Department: Computer Science and Engineering (AI & ML)

Technologies Used: Python, Flask, SQLite, HTML, CSS, JavaScript

Contribution: Equal contribution by all four team members.
