# Scholarship and Financial Aid Tracking System

This Django project is ready to open from this folder in PyCharm.

## Run locally

1. Open this `scholarshipproject` folder in PyCharm.
2. Create/select a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Apply migrations:

```bash
python manage.py migrate
```

5. Start the server:

```bash
python manage.py runserver
```

Students see active scholarships where `minimum_cgpa` is less than or equal to their registered CGPA. Admin users can add or update scholarship listings and update application statuses.

## Database

The project is configured for PostgreSQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'scholarship_db',
        'USER': 'postgres',
        'PASSWORD': 'root',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

Create the `scholarship_db` database in PostgreSQL before running `python manage.py migrate`.
