import sqlite3
import re
from email_validator import validate_email, EmailNotValidError

DB_NAME = 'contacts.db'

class ContactManager:
    def __init__(self, db_name=DB_NAME):
        self.db_name = db_name
        self.init_db()

    def init_db(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS contacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    phone TEXT NOT NULL
                )
            ''')

    def validate_email(self, email):
        try:
            validate_email(email, check_deliverability=False)
            return True
        except EmailNotValidError:
            return False

    def validate_phone(self, phone):
        return bool(re.match(r'^\+?[\d\s\-\(\)]{7,15}$', phone.strip()))

    def display_contacts_table(self, contacts):
        if not contacts:
            return
        
        # Calculate column widths
        id_width = max(len('ID'), max(len(str(c[0])) for c in contacts))
        name_width = max(len('Name'), max(len(c[1]) for c in contacts))
        email_width = max(len('Email'), max(len(c[2]) for c in contacts))
        phone_width = max(len('Phone'), max(len(c[3]) for c in contacts))
        
        # Print header
        print(f"{'-' * (id_width + name_width + email_width + phone_width + 11)}")
        print(f"{'ID':<{id_width}} | {'Name':<{name_width}} | {'Email':<{email_width}} | {'Phone':<{phone_width}}")
        print(f"{'-' * (id_width + name_width + email_width + phone_width + 11)}")
        
        # Print rows
        for contact in contacts:
            print(f"{contact[0]:<{id_width}} | {contact[1]:<{name_width}} | {contact[2]:<{email_width}} | {contact[3]:<{phone_width}}")
        
        print(f"{'-' * (id_width + name_width + email_width + phone_width + 11)}")

    def add_contact(self, name, email, phone):
        if not name.strip() or not self.validate_email(email) or not self.validate_phone(phone):
            print('Invalid input: Name required, valid email/phone needed.')
            return
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.execute('INSERT INTO contacts (name, email, phone) VALUES (?, ?, ?)', (name.strip(), email.lower(), phone.strip()))
            print('Contact added successfully!')
        except sqlite3.IntegrityError:
            print('Email already exists!')
        except Exception as e:
            print(f'Error: {e}')

    def get_contacts(self):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM contacts')
                contacts = cursor.fetchall()

                if not contacts:
                    print('No contacts found.')
                    return
                print('\nAll Contacts:')
                self.display_contacts_table(contacts)
        except Exception as e:
            print(f'Error retrieving contacts: {e}')

    def update_contact(self, contact_id, name, email, phone):
        if not name.strip() or not self.validate_email(email) or not self.validate_phone(phone):
            print('Invalid input: Name required, valid email/phone needed.')
            return
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('UPDATE contacts SET name = ?, email = ?, phone = ? WHERE id = ?', (name.strip(), email.lower(), phone.strip(), contact_id))
                if cursor.rowcount == 0:
                    print('No contact found with the given ID.')
                else:
                    print('Contact updated successfully!')
        except sqlite3.IntegrityError:
            print('Email already in use by another contact!')
        except Exception as e:
            print(f'Error updating contact: {e}')

    def delete_contact(self, contact_id):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM contacts WHERE id = ?', (contact_id,))
                if cursor.rowcount == 0:
                    print('No contact found with the given ID.')
                else:
                    print('Contact deleted successfully!')
        except Exception as e:
            print(f'Error deleting contact: {e}')

    def search_contacts(self, query):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM contacts WHERE name LIKE ? OR email LIKE ?', ('%'+query+'%', '%'+query+'%'))
                contacts = cursor.fetchall()
                if not contacts:
                    print('No contacts found matching the query.')
                    return
                print('\nMatching Contacts:')
                self.display_contacts_table(contacts)
        except Exception as e:
            print(f'Error searching contacts: {e}')

def main():
    manager = ContactManager()
    while True:
        print('\nContact Management System')
        print('1. Add Contact')
        print('2. View Contacts')
        print('3. Update Contact')
        print('4. Delete Contact')
        print('5. Search Contact')
        print('6. Exit')

        choice = input('Enter your choice: ')
        if choice == '1':
            name = input('Enter name: ')
            email = input('Enter email: ')
            phone = input('Enter phone: ')
            manager.add_contact(name, email, phone)
        elif choice == '2':
            manager.get_contacts()
        elif choice == '3':
            try:
                contact_id = int(input('Enter contact ID to update: '))
                name = input('Enter new name: ')
                email = input('Enter new email: ')
                phone = input('Enter new phone: ')
                manager.update_contact(contact_id, name, email, phone)
            except ValueError:
                print('Invalid ID. Please enter a number.')
        elif choice == '4':
            try:
                contact_id = int(input('Enter contact ID to delete: '))
                manager.delete_contact(contact_id)
            except ValueError:
                print('Invalid ID. Please enter a number.')
        elif choice == '5':
            query = input('Enter search query (name or email): ')
            manager.search_contacts(query)
        elif choice == '6':
            print('Exiting...')
            break
        else:
            print('Invalid choice. Please try again.')            
    
if __name__ == '__main__':
    main()