# Task 4 - Flask Mini Project (Task Manager)

Alfido Tech - Python Development Internship

## Run
```
pip install -r requirements.txt
python app.py
# open http://127.0.0.1:5000
python -m unittest test_app -v   # run tests
```

## Deploy (optional live demo)
Render.com -> New Web Service -> connect the GitHub repo and set **Root Directory** to `task4_flask`.
Build command: `pip install -r requirements.txt`   Start command: `gunicorn app:app`
Add environment variable `SECRET_KEY` (any long random text).
Free hosts reset the file system on restart, so tasks.json is temporary (use SQLite/PostgreSQL for permanent data).

## GitHub
This task lives in the folder `task4_flask` of the single repo `alfido-python-internship` (all 4 tasks in one repo). See the root README for the push commands.

## Screenshots
The images in `screenshots/` show the program output. For your own submission you can re-run the program on your
computer and replace them with your own screenshots (same file names), then update the report.
