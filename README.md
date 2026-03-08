# Django SCIM 2.0 Server & Dashboard

This project is a fully functional SCIM 2.0 server built with Django and `django-scim2`, designed specifically to test and demonstrate User and Group provisioning flows from Okta (or any other SCIM-compliant Identity Provider). 

It features a custom-built, modern dashboard suite (inspired by `scim.dev`) to monitor incoming identities, groups, and raw HTTP payloads in real-time.

## Prerequisites

- **Docker & Docker Compose**: Used to run the Django web server and MySQL database.
- **Ngrok**: Used to expose your local port 8000 to the public internet so Okta can communicate with it.

---

## 🚀 Quickstart Guide

### 1. Start the Server
Navigate to the project directory and start the Docker containers in the background:
```bash
# Build and start all services
docker compose up -d --build
```
*The web dashboard will now be accessible locally at `http://localhost:8000`.*

### 2. Expose the Server with Ngrok
In a separate terminal window, start Ngrok to tunnel traffic to port 8000:
```bash
ngrok http 8000
```
*Leave this window open. Ngrok will provide an `https://<your-id>.ngrok-free.app` URL.*

---

## 🔌 Connecting to Okta

1. Go to your Okta Admin Console.
2. In your SCIM Test App, go to the **Provisioning -> Integration** tab.
3. **Base URL**: Enter your Ngrok URL appended with `/scim/v2/`.
   - *Example: `https://abcd-123.ngrok-free.app/scim/v2/`*
4. **API Token**: Set authentication to **HTTP Header** and use the hardcoded test token:
   - `super-secret-token`
5. Click **Test API Credentials**.

---

## 📊 Dashboard Overviews

You can access the real-time dashboards through your browser:

- **Users Manager (`/`)**: Displays all provisioned Users, their Active/Inactive states, and their Group memberships.
- **Group Manager (`/groups/`)**: Displays all provisioned Groups and their live member counts.
- **HTTP Logs (`/logs/`)**: A dedicated interception panel that shows the latest 50 SCIM requests sent by Okta, including full Request and Response JSON payloads.
- **Environment Settings (`/settings/`)**: Displays your current Ngrok URL, database capacity limits, and provides a **Danger Zone** button to instantly purge all test data.

---

## 🛠️ Useful Commands

### Restarting the Server
If you modify any Django Python files (`views.py`, `urls.py`, etc.), restart the web container to apply changes:
```bash
docker compose restart web
```

### Viewing Backend Logs
To see the standard output of the Django server:
```bash
docker compose logs -f web
```

### Wiping the Database
If you want to clear all provisioned Okta data and start fresh, the easiest way is via the Dashboard:
1. Go to `http://localhost:8000/settings/`
2. Scroll to the bottom and click the red **Clear All Data** button.

Alternatively, you can wipe the entire MySQL volume by tearing down Docker completely:
```bash
docker compose down -v
```

### Opening a Django Shell
To interact directly with the database using Python:
```bash
docker compose exec web python manage.py shell
```

---

## 🐛 Known Patches
This project includes several monkeypatches in `my_scim_project/urls.py` to fix underlying bugs in the `django-scim2` library when interacting specifically with Okta's Push Groups implementation (e.g., dynamically patching the missing `scim_external_id` property and rewriting the `POST` and `PATCH` member creation flow to correctly bind many-to-many relationships).
