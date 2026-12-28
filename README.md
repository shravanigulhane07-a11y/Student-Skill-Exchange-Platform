# Student Skill Exchange Platform (Django)

    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed              # sample lectures
    python manage.py createsuperuser   # admin login
    python manage.py runserver

Site: http://127.0.0.1:8000  Admin: http://127.0.0.1:8000/admin
Tests: `python manage.py test core`

Uses SQLite (db.sqlite3). For MySQL: create an empty database `student_skills_exchange`,
`pip install mysqlclient`, set `DB_ENGINE=mysql`, `DB_USER`, `DB_PASSWORD`, then migrate.
`Database.sql` is your original design; Django builds its own tables, so don't run it for this app.
