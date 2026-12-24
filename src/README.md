# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities (teachers only)
- View activity participants without logging in
- Teacher login with local account configuration

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Create teacher accounts. Passwords are stored as salted hashes in an untracked local JSON file:

   ```
   python src/manage_teachers.py
   ```

3. Run the application from the repository root:

   ```
   uvicorn src.app:app --reload
   ```

4. Open your browser and go to:
   - Activities page: http://localhost:8000/static/index.html
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                               |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities and participants (public)                              |
| GET    | `/auth/status`                                                    | Check whether the current browser session is logged in as a teacher       |
| POST   | `/auth/login`                                                      | Log in with a teacher username and password                               |
| POST   | `/auth/logout`                                                     | Log out and invalidate the current browser session                        |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up a student (teacher login required)                                |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student (teacher login required)                           |

Teacher sessions are held in memory and expire after eight hours. The account JSON file is local-only and is excluded from Git; do not commit teacher credentials.

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
