# Cloud File Storage

A beginner-friendly Cloud/File Storage mini project built using Flask and SQLite.

## Features
- User registration and login
- Password hashing
- Upload files
- Download files
- Delete files
- User-specific dashboard
- SQLite database
- Responsive dark UI

## Important
This starter version stores the actual uploaded files in the local `uploads/` folder and stores file metadata/users in SQLite. For a true production cloud deployment, replace the local upload layer with an object-storage service such as AWS S3, Google Cloud Storage, Azure Blob Storage, or another cloud storage provider.

## Run the project

1. Open the project folder in VS Code.
2. Open Terminal.
3. (Recommended) Create a virtual environment:

Windows:
    python -m venv venv
    venv\Scripts\activate

macOS/Linux:
    python3 -m venv venv
    source venv/bin/activate

4. Install packages:
    pip install -r requirements.txt

5. Run:
    python app.py

6. Open the local address shown in the terminal, normally:
    http://127.0.0.1:5000

The SQLite tables are created automatically the first time the application runs.

## Allowed uploads
txt, pdf, png, jpg, jpeg, gif, doc, docx, ppt, pptx, xls, xlsx, zip

Maximum upload size: 16 MB.

## Project Structure

Cloud_File_Storage/
├── app.py
├── requirements.txt
├── README.md
├── database/
├── uploads/
├── static/
│   ├── style.css
│   └── script.js
└── templates/
    ├── _messages.html
    ├── index.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    └── upload.html
