# Contact Book Application

A simple command-line contact management system using SQLite.

## Features
- Add, view, update, delete contacts
- Search contacts by name or email
- Input validation for email and phone

## Installation
1. Clone or download the project.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the application: `python main.py`

## Running Tests
Run tests with pytest: `python -m pytest test_contact_manager.py -v`

## Improvements Made
- Class-based architecture with ContactManager
- Robust email validation using email-validator library
- Phone validation with regex
- Context managers for DB connections
- Unit tests with pytest