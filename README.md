# JobTrack – Job Application Management System

A full-stack academic project built with Python Flask, MySQL, HTML, CSS and JavaScript.

## Features
- User registration and login with hashed passwords
- Personal dashboard with application counts
- Create, view, update and delete job applications
- Track Saved, Applied, Interview, Offer and Rejected statuses
- Search by company, role or location and filter by status
- Store job links, applied dates, interview dates and notes
- User-specific data access

## Requirements
- Python 3.10 or newer
- MySQL Server 8.x (or compatible)
- VS Code

## Setup in Windows / VS Code

1. Extract the `JobTrack` folder and open it in VS Code.
2. Open Terminal → New Terminal.
3. Create a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start MySQL Server. Open MySQL Workbench or the MySQL command-line client.
6. Run the SQL file `sql/schema.sql` to create the database and tables.
   - In MySQL Workbench: open `sql/schema.sql`, click the lightning bolt / Execute button.
   - Or in a terminal: `mysql -u root -p < sql/schema.sql`
7. Copy `.env.example` to a new file named `.env`.
8. Edit `.env` and enter your actual MySQL password. Set a long random `SECRET_KEY`.
9. Start the app:

   ```bash
   python app.py
   ```

10. Open `http://127.0.0.1:5000` in your browser.
11. Register a new account, log in, and add your first job application.

## Project structure

```text
JobTrack/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── sql/
│   └── schema.sql
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── application_form.html
│   ├── detail.html
│   └── 404.html
└── static/
    ├── css/style.css
    └── js/app.js
```

## Important notes
- Never upload your real `.env` file or database password to GitHub.
- Flask debug mode is enabled for local development only. Turn it off for deployment.
- Use your own test data when demonstrating the project.
- Add screenshots of your running application to your academic report.

## Suggested academic project abstract
JobTrack is a web-based job application management system designed to help students and job seekers organize their job search activities. Users can create an account, record job opportunities, update application statuses, store interview dates and notes, and view their progress through a dashboard. The application uses Flask for server-side processing and MySQL for persistent data storage, with HTML, CSS and JavaScript providing the user interface.
