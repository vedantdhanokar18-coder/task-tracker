# Task Tracker

A small task-tracker web application made for the Take-Home Assignment. The project uses React (Vite) for the frontend, FastAPI for the backend, and PostgreSQL for the database.

## Features

- Sign up and log in using an email address and password.
- Passwords are stored as hashes, not plain text.
- Each signed-in user can access only their own task lists and tasks.
- Create and delete task lists.
- Add, edit, complete, and delete tasks.
- View tasks by list or view all your tasks together.
- Filter tasks by All, Active, or Completed.
- Search tasks by title.
- Add a due date and Low, Medium, or High priority.
- Responsive layout for desktop and mobile screens.

## Project structure

```text
task-tracker/
├── backend/       FastAPI application and backend tests
├── frontend/      React application
├── docker-compose.yml
├── README.md
└── SUBMISSION_EMAIL.txt
```

## Run with Docker Compose

This is the easiest way to start all three parts together. You need a computer with Docker Desktop installed and running.

1. Extract this ZIP file.
2. Open a terminal or command prompt inside the extracted `task-tracker` folder.
3. Run:

   ```bash
   docker compose up --build
   ```

4. Wait for the services to start, then open:
   - App: http://localhost:5173
   - Backend API documentation: http://localhost:8000/docs
5. Create an account using the app's sign-up screen.

The first run can take a few minutes while Docker downloads images and installs dependencies. To stop the app, press `Ctrl+C` in the terminal and run `docker compose down`. To also delete the local database data, run `docker compose down -v`.

## Run without Docker (optional)

You need PostgreSQL installed and running separately, with a database named `tasktracker` created. Configure `DATABASE_URL` for the backend before starting it.

In one terminal, from the `backend` folder:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

In a second terminal, from the `frontend` folder:

```bash
npm install
npm run dev
```

The frontend expects the API at `http://localhost:8000` by default. Set `VITE_API_URL` if your backend uses a different address.

## Run backend tests

From the `backend` folder, after installing its requirements, run:

```bash
pytest
```

## Database design

The database uses three separate tables:

- `users`: account email and password hash.
- `task_lists`: list name and the ID of the user who owns it.
- `tasks`: task title, completion status, optional due date, priority, and the ID of its task list.

A user can have multiple task lists, and each task list can contain multiple tasks. Foreign keys connect the tables.

## Assumptions

- Email addresses are converted to lowercase before being saved or checked.
- Passwords must contain at least six characters.
- Deleting a task list also deletes its tasks.
- Every task belongs to one task list. The All Tasks view combines the signed-in user's lists.
- Login tokens expire after two days.
- Docker Compose settings are for local development, not production hosting.

## Bonus features attempted

Task editing, All/Active/Completed filters, title search, due dates, priority, Docker Compose startup, and basic backend tests are included. Online deployment is not included.

## Screenshot for submission

The assignment asks for a screenshot of the working app. A real screenshot still needs to be captured after you run the app locally. Save it as `docs/screenshot.png` and include it in the GitHub repository. Do not submit a blank or sample image as proof that the app ran.

## Before public deployment

Replace the development `SECRET_KEY` with a strong private value, restrict CORS to the deployed frontend address, use HTTPS and managed secrets, and configure database backups and migrations.
