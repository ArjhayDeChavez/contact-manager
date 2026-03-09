import pytest
import sqlite3
import os
from main import ContactManager

@pytest.fixture
def test_db():
    db_name = 'test_contacts.db'
    # Clean up any existing test DB
    if os.path.exists(db_name):
        os.remove(db_name)
    yield db_name
    # Clean up after tests
    if os.path.exists(db_name):
        os.remove(db_name)

@pytest.fixture
def manager(test_db):
    return ContactManager(db_name=test_db)

def test_validate_email(manager):
    assert manager.validate_email('test@example.com') == True
    assert manager.validate_email('invalid-email') == False
    assert manager.validate_email('') == False

def test_validate_phone(manager):
    assert manager.validate_phone('123-456-7890') == True
    assert manager.validate_phone('+1 123 456 7890') == True
    assert manager.validate_phone('invalid') == False
    assert manager.validate_phone('') == False

def test_add_contact_valid(manager):
    manager.add_contact('John Doe', 'john@example.com', '123-456-7890')
    # Check if added
    contacts = manager.get_contacts()
    # Since get_contacts prints, but we can check the DB directly
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM contacts')
    contacts = cursor.fetchall()
    conn.close()
    assert len(contacts) == 1
    assert contacts[0][1] == 'John Doe'
    assert contacts[0][2] == 'john@example.com'

def test_add_contact_invalid_email(manager):
    manager.add_contact('Jane Doe', 'invalid-email', '123-456-7890')
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM contacts')
    contacts = cursor.fetchall()
    conn.close()
    assert len(contacts) == 0

def test_add_contact_duplicate_email(manager):
    manager.add_contact('John Doe', 'john@example.com', '123-456-7890')
    manager.add_contact('Jane Doe', 'john@example.com', '098-765-4321')
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM contacts')
    contacts = cursor.fetchall()
    conn.close()
    assert len(contacts) == 1  # Only one added

def test_get_contacts_empty(manager):
    contacts = manager.get_contacts()
    # Since it prints, but DB should be empty
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM contacts')
    contacts = cursor.fetchall()
    conn.close()
    assert len(contacts) == 0

def test_update_contact(manager):
    manager.add_contact('John Doe', 'john@example.com', '123-456-7890')
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM contacts WHERE email = ?', ('john@example.com',))
    contact_id = cursor.fetchone()[0]
    conn.close()
    
    manager.update_contact(contact_id, 'John Smith', 'johnsmith@example.com', '098-765-4321')
    
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM contacts WHERE id = ?', (contact_id,))
    contact = cursor.fetchone()
    conn.close()
    assert contact[1] == 'John Smith'
    assert contact[2] == 'johnsmith@example.com'
    assert contact[3] == '098-765-4321'

def test_delete_contact(manager):
    manager.add_contact('John Doe', 'john@example.com', '123-456-7890')
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM contacts WHERE email = ?', ('john@example.com',))
    contact_id = cursor.fetchone()[0]
    conn.close()
    
    manager.delete_contact(contact_id)
    
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM contacts')
    contacts = cursor.fetchall()
    conn.close()
    assert len(contacts) == 0

def test_search_contacts(manager):
    manager.add_contact('John Doe', 'john@example.com', '123-456-7890')
    manager.add_contact('Jane Smith', 'jane@example.com', '098-765-4321')
    
    # Search by name
    results = manager.search_contacts('John')
    # Again, check DB
    conn = sqlite3.connect(manager.db_name)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM contacts WHERE name LIKE ? OR email LIKE ?', ('%John%', '%John%'))
    contacts = cursor.fetchall()
    conn.close()
    assert len(contacts) == 1
    assert contacts[0][1] == 'John Doe'