import sys
import random
import string
import hashlib
from datetime import datetime
import pyodbc
import os

from config import SERVER_NAME, DATABASE_NAME, CONN_STR

from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
                             QLabel, QPushButton, QLineEdit, QMessageBox, QTableView, QAbstractItemView,
                             QHeaderView, QFrame, QGridLayout, QStackedWidget, QDialog, QDialogButtonBox,
                             QFormLayout)
from PyQt5.QtGui import (QStandardItemModel, QStandardItem, QPixmap, QFontDatabase,
                         QIntValidator, QRegularExpressionValidator)
from PyQt5.QtCore import Qt, QRegularExpression

# Standalone functions

def hash_password(password):
    """Hashes a password for storing using SHA256."""
    # Encodes the password string to bytes and then computes the SHA256 hash.
    # Returns the hexadecimal representation of the hash.
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def verify_password(stored_password_hash, provided_password):
    """Verifies a provided password against a stored hash."""
    # Hashes the provided password using the same method as hash_password.
    # Compares the result to the stored hash and returns True if they match, False otherwise.
    return stored_password_hash == hashlib.sha256(provided_password.encode('utf-8')).hexdigest()

def get_db_connection():
    """Establishes and returns a database connection."""
    # Tries to connect to the SQL Server database using the connection string from config.
    try:
        conn = pyodbc.connect(CONN_STR)
        return conn
    # If the connection fails, it shows a critical error message and returns None.
    except pyodbc.Error as ex:
        QMessageBox.critical(
            None, "Database Error",
            f"FATAL ERROR: Could not connect to the database on '{SERVER_NAME}'.\n\n"
            f"Please check your config.py file and ensure the database server is running.\n\n"
            f"ODBC Error: {ex.args[0]}"
        )
        return None

# Base class for frames with background images
class BaseVisualFrame(QWidget):
    # Initializes the base frame with a controller and base directory for assets.
    def __init__(self, controller, basedir):
        super().__init__()
        self.controller = controller
        self.basedir = basedir
        # Makes the widget background transparent to allow the main window background to show through.
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setup_background_images()

    # Loads and configures background car images.
    def setup_background_images(self):
        # Creates a QLabel for the first car image.
        self.car1_label = QLabel(self)
        car1_pixmap = QPixmap(os.path.join(self.basedir, 'car_1.png'))
        if not car1_pixmap.isNull():
            self.car1_label.setPixmap(car1_pixmap.scaledToWidth(850, Qt.SmoothTransformation))
            self.car1_label.setFixedSize(self.car1_label.pixmap().size())
            self.car1_label.lower()  # Puts the image behind other widgets.

        # Creates a QLabel for the second car image.
        self.car2_label = QLabel(self)
        car2_pixmap = QPixmap(os.path.join(self.basedir, 'car_2.png'))
        if not car2_pixmap.isNull():
            self.car2_label.setPixmap(car2_pixmap.scaledToWidth(850, Qt.SmoothTransformation))
            self.car2_label.setFixedSize(self.car2_label.pixmap().size())
            self.car2_label.lower() # Puts the image behind other widgets.

    # Event handler that repositions the car images when the window is resized.
    def resizeEvent(self, event):
        super().resizeEvent(event)
        margin = 0
        # Positions car1 at the bottom-right corner.
        if hasattr(self, 'car1_label') and self.car1_label.pixmap():
            car1_x = self.width() - self.car1_label.width() - margin
            car1_y = self.height() - self.car1_label.height() - margin
            self.car1_label.move(car1_x, car1_y)
        # Positions car2 at the bottom-left corner.
        if hasattr(self, 'car2_label') and self.car2_label.pixmap():
            car2_x = margin
            car2_y = self.height() - self.car2_label.height() - margin
            self.car2_label.move(car2_x, car2_y)

# UI frame for new customer registration.
class RegistrationFrame(BaseVisualFrame):
    # Initializes the registration frame.
    def __init__(self, controller, basedir):
        super().__init__(controller, basedir)
        self.setup_ui()

    # Creates and arranges all UI elements for the registration form.
    def setup_ui(self):
        layout = QVBoxLayout(self); layout.setAlignment(Qt.AlignCenter)
        frame = QFrame(); frame.setFixedWidth(500)
        form_layout = QFormLayout(frame); form_layout.setSpacing(15); form_layout.setContentsMargins(20, 20, 20, 20)
        title = QLabel("Nieuw Account Registreren"); title.setObjectName("header_label"); form_layout.addRow(title)
        # Input fields for user details.
        self.voornaam_entry = QLineEdit(); self.voornaam_entry.setMaxLength(50)
        self.tussenvoegsel_entry = QLineEdit(); self.tussenvoegsel_entry.setMaxLength(20)
        self.achternaam_entry = QLineEdit(); self.achternaam_entry.setMaxLength(50)
        self.email_entry = QLineEdit(); self.email_entry.setMaxLength(100)
        self.password_entry = QLineEdit(); self.password_entry.setEchoMode(QLineEdit.Password)
        self.confirm_password_entry = QLineEdit(); self.confirm_password_entry.setEchoMode(QLineEdit.Password)
        # Adds rows with labels and corresponding input fields to the form.
        form_layout.addRow("Voornaam:", self.voornaam_entry)
        form_layout.addRow("Tussenvoegsel (optioneel):", self.tussenvoegsel_entry)
        form_layout.addRow("Achternaam:", self.achternaam_entry)
        form_layout.addRow("E-mailadres:", self.email_entry)
        form_layout.addRow("Wachtwoord:", self.password_entry)
        form_layout.addRow("Bevestig Wachtwoord:", self.confirm_password_entry)
        # Buttons for registration and returning to the login screen.
        register_button = QPushButton("Registreren"); register_button.clicked.connect(self.controller.attempt_registration)
        back_button = QPushButton("Terug naar Login"); back_button.setObjectName("secondary_button"); back_button.clicked.connect(lambda: self.controller.show_frame(self.controller.customer_login_frame))
        button_layout = QHBoxLayout(); button_layout.addWidget(back_button); button_layout.addStretch(); button_layout.addWidget(register_button)
        form_layout.addRow(button_layout); layout.addWidget(frame)

    # Gathers data from input fields and returns it as a dictionary.
    def get_details(self):
        return {"voornaam": self.voornaam_entry.text().strip(), "tussenvoegsel": self.tussenvoegsel_entry.text().strip() or None,
                "achternaam": self.achternaam_entry.text().strip(), "email": self.email_entry.text().strip(),
                "password": self.password_entry.text(), "confirm_password": self.confirm_password_entry.text()}

    # Clears all input fields on the registration form.
    def refresh(self):
        self.voornaam_entry.clear()
        self.tussenvoegsel_entry.clear()
        self.achternaam_entry.clear()
        self.email_entry.clear()
        self.password_entry.clear()
        self.confirm_password_entry.clear()

# UI frame for customer login.
class CustomerLoginFrame(BaseVisualFrame):
    # Initializes the customer login frame.
    def __init__(self, controller, basedir):
        super().__init__(controller, basedir); self.setup_ui()

    # Creates and arranges UI elements for the customer login screen.
    def setup_ui(self):
        layout = QVBoxLayout(self); layout.setAlignment(Qt.AlignCenter); layout.setSpacing(15)
        # F1 Logo
        logo_label = QLabel()
        pixmap = QPixmap(os.path.join(self.basedir, 'f1_logo.png'))
        if not pixmap.isNull(): logo_label.setPixmap(pixmap.scaled(400, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo_label.setAlignment(Qt.AlignCenter); layout.addWidget(logo_label)
        # Title and input form
        title = QLabel("Klant Login"); title.setObjectName("title_label"); layout.addWidget(title, alignment=Qt.AlignCenter)
        form_frame = QFrame(); form_frame.setFixedWidth(400)
        form_layout = QFormLayout(form_frame); form_layout.setContentsMargins(20, 20, 20, 20); form_layout.setSpacing(10)
        self.email_entry = QLineEdit(); self.email_entry.setPlaceholderText("uw.email@adres.nl"); form_layout.addRow("E-mailadres:", self.email_entry)
        self.password_entry = QLineEdit(); self.password_entry.setPlaceholderText("Uw wachtwoord"); self.password_entry.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Wachtwoord:", self.password_entry); layout.addWidget(form_frame)
        # Action buttons
        login_button = QPushButton("Inloggen"); login_button.setFixedSize(400, 60); login_button.clicked.connect(self.controller.attempt_customer_login)
        layout.addWidget(login_button, alignment=Qt.AlignCenter)
        register_button = QPushButton("Nieuw Account Aanmaken"); register_button.setObjectName("secondary_button"); register_button.setFixedSize(400, 50)
        register_button.clicked.connect(lambda: self.controller.show_frame(self.controller.registration_frame)); layout.addWidget(register_button, alignment=Qt.AlignCenter)
        back_button = QPushButton("Terug naar Hoofdmenu"); back_button.setObjectName("secondary_button"); back_button.setFixedSize(400, 50)
        back_button.clicked.connect(lambda: self.controller.show_frame(self.controller.start_frame)); layout.addWidget(back_button, alignment=Qt.AlignCenter)

    # Retrieves the entered email and password.
    def get_credentials(self): 
        return self.email_entry.text().strip(), self.password_entry.text()

    # Clears the email and password fields.
    def clear_fields(self): 
        self.email_entry.clear(); self.password_entry.clear()

# Main application window, acting as the controller.
class F1TicketApp(QMainWindow):
    # Initializes the main application window.
    def __init__(self):
        super().__init__()
        # Establishes database connection, exits if it fails.
        self.conn = get_db_connection()
        if not self.conn: sys.exit(1)
        # Sets up paths and current user state variables.
        self.basedir = os.path.dirname(__file__)
        self.current_user_role = None; self.current_customer_id = None; self.current_customer_email = None
        # Configures window properties, background, and theme.
        self.setWindowTitle("F1 Tickets 4U Application"); self.setGeometry(100, 100, 1280, 800)
        self.setup_background(); self.setup_theme()
        # Creates a stacked widget to manage different frames/pages.
        self.stacked_widget = QStackedWidget(self); self.setCentralWidget(self.stacked_widget)
        # Initializes all the frames (pages) of the application.
        self.start_frame = StartFrame(self, self.basedir)
        self.customer_login_frame = CustomerLoginFrame(self, self.basedir)
        self.registration_frame = RegistrationFrame(self, self.basedir)
        self.customer_menu_frame = CustomerMenuFrame(self, self.basedir)
        self.agent_menu_frame = AgentMenuFrame(self, self.basedir)
        self.order_frame = OrderFrame(self)
        self.show_orders_frame = ShowOrdersFrame(self)
        self.show_all_orders_frame = ShowAllOrdersFrame(self)
        # Adds all frames to the stacked widget.
        for frame in [self.start_frame, self.customer_login_frame, self.registration_frame, self.customer_menu_frame,
                      self.agent_menu_frame, self.order_frame, self.show_orders_frame, self.show_all_orders_frame]:
            self.stacked_widget.addWidget(frame)
        # Shows the initial start frame.
        self.show_frame(self.start_frame)
        # Connects the application's quit signal to the database closing function.
        QApplication.instance().aboutToQuit.connect(self.close_connection)

    # Overrides the default close event to prevent accidental closing.
    def closeEvent(self, event):
        # The window will not close when the 'X' is clicked. Closing is handled by a button.
        event.ignore()

    # Handles the login process for an agent/employee.
    def attempt_agent_login(self):
        dialog = LoginDialog(self)
        # Shows the login dialog and proceeds if the user clicks "Ok".
        if dialog.exec_() == QDialog.Accepted:
            username, password = dialog.get_credentials()
            try:
                cursor = self.conn.cursor()
                # Fetches the stored password for the given username.
                cursor.execute("SELECT wachtwoord FROM medewerkers WHERE gebruikersnaam = ?", (username,))
                result = cursor.fetchone()
                # Checks if the password matches (note: plain text comparison, not ideal).
                if result and result[0] == password:
                    QMessageBox.information(self, "Login Succesvol", f"Welkom, {username}!"); self.current_user_role = 'agent'
                    self.show_frame(self.agent_menu_frame)
                else: QMessageBox.warning(self, "Login Mislukt", "Ongeldige gebruikersnaam of wachtwoord.")
            except pyodbc.Error as e: QMessageBox.critical(self, "Database Fout", f"Fout bij inloggen: {e}")

    # Handles the login process for a customer.
    def attempt_customer_login(self):
        email, password = self.customer_login_frame.get_credentials()
        if not email or not password:
            QMessageBox.warning(self, "Login Mislukt", "Voer zowel een e-mailadres als een wachtwoord in."); return
        try:
            cursor = self.conn.cursor()
            # Fetches the customer's ID and hashed password from the database.
            cursor.execute("SELECT klant_id, wachtwoord FROM klanten WHERE email = ?", (email,))
            result = cursor.fetchone()
            # Verifies the provided password against the stored hash.
            if result and verify_password(result.wachtwoord, password):
                QMessageBox.information(self, "Login Succesvol", "Welkom terug!")
                # Sets the application state for the logged-in customer.
                self.current_user_role = 'customer'; self.current_customer_id = result.klant_id; self.current_customer_email = email
                self.customer_login_frame.clear_fields(); self.show_frame(self.customer_menu_frame)
            else: QMessageBox.warning(self, "Login Mislukt", "De combinatie van e-mail en wachtwoord is onjuist.")
        except pyodbc.Error as e: QMessageBox.critical(self, "Database Fout", f"Fout bij inloggen: {e}")

    # Handles the registration process for a new customer.
    def attempt_registration(self):
        details = self.registration_frame.get_details()
        # Validates that all required fields are filled.
        if not all([details['voornaam'], details['achternaam'], details['email'], details['password']]):
            QMessageBox.warning(self, "Registratie Mislukt", "Vul alstublieft alle verplichte velden in."); return
        # Validates that the passwords match.
        if details['password'] != details['confirm_password']:
            QMessageBox.warning(self, "Registratie Mislukt", "De ingevoerde wachtwoorden komen niet overeen."); return
        try:
            cursor = self.conn.cursor()
            # Checks if the email address is already registered.
            cursor.execute("SELECT 1 FROM klanten WHERE email = ?", (details['email'],))
            if cursor.fetchone():
                QMessageBox.warning(self, "Registratie Mislukt", "Dit e-mailadres is al in gebruik."); return
            # Hashes the password before storing it.
            hashed_pw = hash_password(details['password'])
            # Inserts the new customer record into the database.
            sql = "INSERT INTO klanten (voornaam, tussenvoegsel, achternaam, email, wachtwoord) VALUES (?, ?, ?, ?, ?)"
            cursor.execute(sql, details['voornaam'], details['tussenvoegsel'], details['achternaam'], details['email'], hashed_pw); self.conn.commit()
            QMessageBox.information(self, "Registratie Succesvol", "Uw account is aangemaakt. U kunt nu inloggen.")
            self.show_frame(self.customer_login_frame)
        except pyodbc.Error as e:
            self.conn.rollback(); QMessageBox.critical(self, "Database Fout", f"Fout bij registratie: {e}")

    # Logs out the current user and returns to the start screen.
    def logout(self):
        self.current_user_role = None; self.current_customer_id = None; self.current_customer_email = None
        self.show_frame(self.start_frame)

    # Navigates the user back to their respective menu (customer or agent).
    def go_back_to_menu(self):
        if self.current_user_role == 'agent': self.show_frame(self.agent_menu_frame)
        elif self.current_user_role == 'customer': self.show_frame(self.customer_menu_frame)
        else: self.logout()

    # Navigation function to show the order screen for an agent.
    def show_order_screen_as_agent(self): 
        self.current_user_role = 'agent'; self.order_frame.set_mode('agent'); self.show_frame(self.order_frame)
    # Navigation function to show the order screen for a customer.
    def show_order_screen_as_customer(self): 
        self.current_user_role = 'customer'; self.order_frame.set_mode('customer', self.current_customer_id); self.show_frame(self.order_frame)
    # Navigation function to show the order history for a customer.
    def show_history_screen_as_customer(self): 
        self.current_user_role = 'customer'; self.show_orders_frame.refresh(self.current_customer_email); self.stacked_widget.setCurrentWidget(self.show_orders_frame)
    # Navigation function to show the order search screen for an agent.
    def show_search_screen_as_agent(self): 
        self.current_user_role = 'agent'; self.show_orders_frame.refresh(); self.stacked_widget.setCurrentWidget(self.show_orders_frame)
    # Navigation function to show all orders for an agent.
    def show_all_orders_screen_as_agent(self): 
        self.current_user_role = 'agent'; self.show_frame(self.show_all_orders_frame)

    # Switches the currently visible frame in the stacked widget.
    def show_frame(self, widget):
        self.stacked_widget.setCurrentWidget(widget)
        # Calls the 'refresh' method on the widget if it exists, to update its data.
        if hasattr(widget, 'refresh'):
            if not isinstance(widget, OrderFrame): widget.refresh()

    # Returns the active database connection.
    def get_connection(self): 
        return self.conn
    # Closes the database connection.
    def close_connection(self):
        if self.conn: self.conn.close(); print("Database connection closed.")
    
    # Sets the main window's background image.
    def setup_background(self):
        self.background_label = QLabel(self); self.background_label.setScaledContents(True)
        pixmap = QPixmap(os.path.join(self.basedir, 'background.png'))
        if not pixmap.isNull(): self.background_label.setPixmap(pixmap)
        self.background_label.lower() # Puts the background image behind all other widgets.

    # Event handler to resize the background image when the window is resized.
    def resizeEvent(self, event):
        super().resizeEvent(event); self.background_label.resize(self.size())
    
    # Sets the visual theme (stylesheet) for the entire application.
    def setup_theme(self):
        # Loads custom fonts from files.
        for font in ["TitilliumWeb-Regular.ttf", "TitilliumWeb-Bold.ttf"]:
            QFontDatabase.addApplicationFont(os.path.join(self.basedir, font))
        # Applies a global QSS (like CSS) stylesheet for a consistent look and feel.
        self.setStyleSheet("""
            QWidget { background-color: transparent; color: #ffffff; font-family: 'Titillium Web', sans-serif; } QDialog { background-color: #1f1f27; }
            QFrame { background-color: rgba(31, 31, 39, 190); border: 1px solid #38383f; border-radius: 5px; }
            QLabel { background-color: transparent; border: none; font-size: 11pt; }
            QLabel#title_label { color: #ffffff; font-size: 28pt; font-weight: bold; }
            QLabel#header_label { font-size: 16pt; font-weight: bold; color: #e10600; padding-bottom: 10px; }
            QPushButton { background-color: #e10600; color: #ffffff; border: none; padding: 10px 20px; font-size: 12pt; font-weight: bold; border-radius: 5px; }
            QPushButton:hover { background-color: #ff1e1e; } QPushButton:pressed { background-color: #b30500; }
            QPushButton#secondary_button { background-color: #38383f; } QPushButton#secondary_button:hover { background-color: #50505a; }
            QLineEdit { background-color: #38383f; border: 1px solid #50505a; padding: 8px; border-radius: 3px; font-size: 11pt; }
            QLineEdit:focus { border: 1px solid #e10600; } QTableView { background-color: rgba(31, 31, 39, 230); border: 1px solid #38383f; gridline-color: #38383f; font-size: 11pt; }
            QHeaderView::section { background-color: #e10600; color: #ffffff; padding: 8px; border: 1px solid #e10600; font-weight: bold; font-size: 11pt; }
        """)

# A simple dialog box for agent login.
class LoginDialog(QDialog):
    # Initializes the login dialog.
    def __init__(self, parent=None):
        super().__init__(parent); self.setWindowTitle("Medewerker Login")
        # Input fields for username and password.
        self.username_input = QLineEdit(self); self.password_input = QLineEdit(self); self.password_input.setEchoMode(QLineEdit.Password)
        form_layout = QFormLayout(); form_layout.addRow("Gebruikersnaam:", self.username_input); form_layout.addRow("Wachtwoord:", self.password_input)
        # Standard OK and Cancel buttons.
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept); button_box.rejected.connect(self.reject)
        main_layout = QVBoxLayout(self); main_layout.addLayout(form_layout); main_layout.addWidget(button_box)
    
    # Retrieves the entered username and password.
    def get_credentials(self): 
        return self.username_input.text(), self.password_input.text()

# The initial frame of the application (welcome screen).
class StartFrame(BaseVisualFrame):
    # Initializes the start frame.
    def __init__(self, controller, basedir):
        super().__init__(controller, basedir); self.setup_ui()
    
    # Creates and arranges UI elements for the start screen.
    def setup_ui(self):
        layout = QVBoxLayout(self); layout.setAlignment(Qt.AlignCenter); layout.setSpacing(20)
        # F1 Logo
        logo_label = QLabel()
        pixmap = QPixmap(os.path.join(self.basedir, 'f1_logo.png'))
        if not pixmap.isNull(): logo_label.setPixmap(pixmap.scaled(500, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo_label.setAlignment(Qt.AlignCenter); layout.addWidget(logo_label)
        # Titles
        title = QLabel("F1 Tickets 4U"); title.setObjectName("title_label"); title.setAlignment(Qt.AlignCenter); layout.addWidget(title)
        subtitle = QLabel("Selecteer uw rol"); subtitle.setStyleSheet("font-size: 16pt; color: #aaa;"); layout.addWidget(subtitle, alignment=Qt.AlignCenter)
        layout.addSpacing(30)
        # Role selection buttons.
        customer_button = QPushButton("Ik ben een Klant"); customer_button.setFixedSize(400, 70); customer_button.clicked.connect(lambda: self.controller.show_frame(self.controller.customer_login_frame))
        layout.addWidget(customer_button, alignment=Qt.AlignCenter)
        agent_button = QPushButton("Ik ben een Medewerker"); agent_button.setFixedSize(400, 70); agent_button.clicked.connect(self.controller.attempt_agent_login)
        layout.addWidget(agent_button, alignment=Qt.AlignCenter)

# The main menu for a logged-in customer.
class CustomerMenuFrame(BaseVisualFrame):
    # Initializes the customer menu frame.
    def __init__(self, controller, basedir):
        super().__init__(controller, basedir)
        self.setup_ui()
    
    # Creates and arranges the UI for the customer menu.
    def setup_ui(self):
        layout = QVBoxLayout(self); layout.setAlignment(Qt.AlignCenter); layout.setSpacing(20)
        # F1 Logo
        logo_label = QLabel()
        pixmap = QPixmap(os.path.join(self.basedir, 'f1_logo.png'))
        if not pixmap.isNull():
            logo_label.setPixmap(pixmap.scaled(400, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(logo_label)
        # Menu title and action buttons.
        title = QLabel("Klantmenu"); title.setObjectName("title_label"); layout.addWidget(title, alignment=Qt.AlignCenter); layout.addSpacing(30)
        order_button = QPushButton("Nieuwe Bestelling Plaatsen"); order_button.setFixedSize(350, 60); order_button.clicked.connect(self.controller.show_order_screen_as_customer)
        layout.addWidget(order_button, alignment=Qt.AlignCenter)
        history_button = QPushButton("Mijn Bestellingen Bekijken"); history_button.setFixedSize(350, 60); history_button.clicked.connect(self.controller.show_history_screen_as_customer)
        layout.addWidget(history_button, alignment=Qt.AlignCenter)
        back_button = QPushButton("Uitloggen"); back_button.setObjectName("secondary_button"); back_button.setFixedSize(350, 60); back_button.clicked.connect(self.controller.logout)
        layout.addWidget(back_button, alignment=Qt.AlignCenter)

# The main menu for a logged-in agent.
class AgentMenuFrame(BaseVisualFrame):
    # Initializes the agent menu frame.
    def __init__(self, controller, basedir):
        super().__init__(controller, basedir); self.setup_ui()
    
    # Creates and arranges the UI for the agent menu.
    def setup_ui(self):
        center_layout = QVBoxLayout(self); center_layout.setAlignment(Qt.AlignCenter); center_layout.setSpacing(20)
        # F1 Logo
        logo_label = QLabel()
        pixmap = QPixmap(os.path.join(self.basedir, 'f1_logo.png'))
        if not pixmap.isNull(): logo_label.setPixmap(pixmap.scaled(500, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo_label.setAlignment(Qt.AlignCenter); center_layout.addWidget(logo_label)
        # Menu title and action buttons.
        title_label = QLabel("F1 Tickets 4U - Medewerker Portaal"); title_label.setObjectName("title_label"); title_label.setAlignment(Qt.AlignCenter)
        center_layout.addWidget(title_label); center_layout.addSpacing(40)
        button1 = QPushButton("Bestellen voor Klant"); button1.setFixedSize(300, 50); button1.clicked.connect(self.controller.show_order_screen_as_agent)
        center_layout.addWidget(button1, alignment=Qt.AlignCenter)
        button2 = QPushButton("Zoek Klantbestellingen"); button2.setFixedSize(300, 50); button2.clicked.connect(self.controller.show_search_screen_as_agent)
        center_layout.addWidget(button2, alignment=Qt.AlignCenter)
        button4 = QPushButton("Toon Alle Bestellingen"); button4.setFixedSize(300, 50); button4.clicked.connect(self.controller.show_all_orders_screen_as_agent)
        center_layout.addWidget(button4, alignment=Qt.AlignCenter)
        button3 = QPushButton("Uitloggen"); button3.setObjectName("secondary_button"); button3.setFixedSize(300, 50); button3.clicked.connect(self.controller.logout)
        center_layout.addWidget(button3, alignment=Qt.AlignCenter)
        
        # Button to close the entire application.
        close_button = QPushButton("Applicatie Sluiten"); close_button.setObjectName("secondary_button"); close_button.setFixedSize(300, 50)
        close_button.clicked.connect(QApplication.instance().quit)
        center_layout.addWidget(close_button, alignment=Qt.AlignCenter)

# Frame for placing a new ticket order.
class OrderFrame(QWidget):
    # Initializes the order frame.
    def __init__(self, controller):
        super().__init__(); self.controller = controller; self.current_klant_id = None; self.setup_ui()

    # Configures the frame for either 'agent' or 'customer' mode.
    def set_mode(self, mode, customer_id=None):
        self.clear_fields()
        if mode == 'agent':
            # In agent mode, customer fields are editable.
            self.current_klant_id = None
            self.set_identity_fields_readonly(False)
            self.email_entry.setPlaceholderText("E-mail van klant om op te zoeken...")
        elif mode == 'customer':
            # In customer mode, customer data is pre-filled and read-only.
            self.current_klant_id = customer_id
            self.populate_customer_data_from_id()
            self.set_identity_fields_readonly(True)
        # Refreshes the list of available Grand Prix events.
        self.refresh_gp_list()

    # Creates and arranges the extensive UI for the order form.
    def setup_ui(self):
        layout = QVBoxLayout(self); layout.setContentsMargins(20, 20, 20, 20); layout.setSpacing(15)
        # Frame for customer details.
        details_frame = QFrame(); details_layout = QGridLayout(details_frame)
        header1 = QLabel("1. Klantgegevens"); header1.setObjectName("header_label"); details_layout.addWidget(header1, 0, 0, 1, 4, Qt.AlignLeft)
        # Input fields for all customer data.
        self.voornaam_entry = QLineEdit(); self.voornaam_entry.setMaxLength(50)
        self.achternaam_entry = QLineEdit(); self.achternaam_entry.setMaxLength(50)
        self.email_entry = QLineEdit(); self.email_entry.setMaxLength(100)
        self.telefoon_entry = QLineEdit(); self.telefoon_entry.setMaxLength(20)
        self.tussenvoegsel_entry = QLineEdit(); self.tussenvoegsel_entry.setMaxLength(20)
        self.straat_entry = QLineEdit(); self.straat_entry.setMaxLength(100)
        self.huisnummer_entry = QLineEdit(); self.huisnummer_entry.setMaxLength(10); self.huisnummer_entry.setValidator(QIntValidator())
        self.toevoeging_entry = QLineEdit(); self.toevoeging_entry.setMaxLength(10)
        self.postcode_entry = QLineEdit(); self.postcode_entry.setMaxLength(20)
        self.woonplaats_entry = QLineEdit(); self.woonplaats_entry.setMaxLength(50)
        self.land_entry = QLineEdit(); self.land_entry.setMaxLength(20)
        # Connects the email field's finished editing signal to find the customer (for agents).
        self.email_entry.editingFinished.connect(self.agent_find_customer)
        # Adds all fields to the grid layout.
        details_layout.addWidget(QLabel("Voornaam:"), 1, 0); details_layout.addWidget(self.voornaam_entry, 1, 1)
        details_layout.addWidget(QLabel("Tussenvoegsel:"), 2, 0); details_layout.addWidget(self.tussenvoegsel_entry, 2, 1)
        details_layout.addWidget(QLabel("Achternaam:"), 3, 0); details_layout.addWidget(self.achternaam_entry, 3, 1)
        details_layout.addWidget(QLabel("E-mailadres:"), 1, 2); details_layout.addWidget(self.email_entry, 1, 3)
        details_layout.addWidget(QLabel("Telefoonnummer:"), 2, 2); details_layout.addWidget(self.telefoon_entry, 2, 3)
        details_layout.addWidget(QLabel("Straatnaam:"), 4, 0); details_layout.addWidget(self.straat_entry, 4, 1)
        details_layout.addWidget(QLabel("Huisnummer:"), 5, 0); details_layout.addWidget(self.huisnummer_entry, 5, 1)
        details_layout.addWidget(QLabel("Toevoeging:"), 6, 0); details_layout.addWidget(self.toevoeging_entry, 6, 1)
        details_layout.addWidget(QLabel("Postcode:"), 4, 2); details_layout.addWidget(self.postcode_entry, 4, 3)
        details_layout.addWidget(QLabel("Woonplaats:"), 5, 2); details_layout.addWidget(self.woonplaats_entry, 5, 3)
        details_layout.addWidget(QLabel("Land:"), 6, 2); details_layout.addWidget(self.land_entry, 6, 3)
        layout.addWidget(details_frame)
        # Frame for Grand Prix selection.
        gp_frame = QFrame(); gp_layout = QVBoxLayout(gp_frame)
        header2 = QLabel("2. Kies een Grand Prix"); header2.setObjectName("header_label")
        gp_layout.addWidget(header2, 0, Qt.AlignLeft)
        self.gp_table = QTableView(); self.gp_model = QStandardItemModel()
        self.gp_table.setModel(self.gp_model); self.gp_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.gp_table.setSelectionBehavior(QAbstractItemView.SelectRows); self.gp_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.gp_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        gp_layout.addWidget(self.gp_table); layout.addWidget(gp_frame, 1)
        # Layout for actions like setting ticket quantity and placing the order.
        action_layout = QHBoxLayout()
        action_layout.addStretch()
        self.total_price_label = QLabel("Totaalprijs: €0.00"); self.total_price_label.setStyleSheet("font-size: 14pt; font-weight: bold;")
        action_layout.addWidget(self.total_price_label); action_layout.addSpacing(20); action_layout.addWidget(QLabel("Aantal tickets:"))
        self.aantal_tickets_entry = QLineEdit(); self.aantal_tickets_entry.setValidator(QIntValidator(1, 99)); self.aantal_tickets_entry.setFixedWidth(100)
        action_layout.addWidget(self.aantal_tickets_entry)
        plaats_bestelling_button = QPushButton("Bestelling Plaatsen"); plaats_bestelling_button.clicked.connect(self.plaats_bestelling)
        action_layout.addWidget(plaats_bestelling_button)
        back_button = QPushButton("Terug"); back_button.setObjectName("secondary_button"); back_button.clicked.connect(self.controller.go_back_to_menu)
        action_layout.addWidget(back_button); layout.addLayout(action_layout)
        # Connect signals to update the total price dynamically.
        self.gp_table.selectionModel().selectionChanged.connect(self.update_total_price)
        self.aantal_tickets_entry.textChanged.connect(self.update_total_price)

    # Sets key customer identification fields to be read-only (or not).
    def set_identity_fields_readonly(self, readonly):
        self.voornaam_entry.setReadOnly(readonly); self.tussenvoegsel_entry.setReadOnly(readonly)
        self.achternaam_entry.setReadOnly(readonly); self.email_entry.setReadOnly(readonly)
        style = "background-color: #555; color: #bbb;" if readonly else ""
        for field in [self.voornaam_entry, self.tussenvoegsel_entry, self.achternaam_entry, self.email_entry]:
            field.setStyleSheet(style)

    # Calculates and displays the total order price based on selection and quantity.
    def update_total_price(self):
        selected_indexes = self.gp_table.selectionModel().selectedRows()
        num_tickets_str = self.aantal_tickets_entry.text()
        if not selected_indexes or not num_tickets_str:
            self.total_price_label.setText("Totaalprijs: €0.00"); return
        try:
            num_tickets = int(num_tickets_str)
            if num_tickets <= 0: self.total_price_label.setText("Totaalprijs: €0.00"); return
            selected_row = selected_indexes[0].row()
            price_item = self.gp_model.item(selected_row, 4) # Price is in the 5th column
            if price_item is None: self.total_price_label.setText("Totaalprijs: €0.00"); return
            price_per_ticket = float(price_item.text().replace(',', '.'))
            total_price = price_per_ticket * num_tickets
            self.total_price_label.setText(f"Totaalprijs: €{total_price:.2f}")
        except ValueError: self.total_price_label.setText("Totaalprijs: €0.00")

    # Fills the form fields with data from a customer object.
    def populate_customer_data(self, customer_data):
        self.current_klant_id = customer_data.klant_id; self.voornaam_entry.setText(customer_data.voornaam)
        self.achternaam_entry.setText(customer_data.achternaam); self.email_entry.setText(customer_data.email)
        self.tussenvoegsel_entry.setText(customer_data.tussenvoegsel or ""); self.telefoon_entry.setText(customer_data.telefoonnummer or "")
        self.straat_entry.setText(customer_data.straatnaam or ""); self.huisnummer_entry.setText(str(customer_data.huisnummer) if customer_data.huisnummer is not None else "")
        self.toevoeging_entry.setText(customer_data.huisnummer_toevoeging or ""); self.postcode_entry.setText(customer_data.postcode or "")
        self.woonplaats_entry.setText(customer_data.woonplaats or ""); self.land_entry.setText(customer_data.land or "")
    
    # Finds a customer by email (used by agents).
    def agent_find_customer(self):
        # This function only runs if an agent is logged in and the email field is editable.
        if self.controller.current_user_role != 'agent' or self.email_entry.isReadOnly(): return
        email = self.email_entry.text().strip()
        if not email: self.clear_fields(keep_email=True); return
        try:
            cursor = self.controller.get_connection().cursor()
            cursor.execute("SELECT * FROM klanten WHERE email = ?", (email,))
            customer = cursor.fetchone()
            if customer: self.populate_customer_data(customer)
            else: self.clear_fields(keep_email=True); self.current_klant_id = None
        except pyodbc.Error as e: QMessageBox.critical(self, "Database Fout", f"Kon klant niet vinden: {e}")
    
    # Fetches and populates customer data based on the stored customer ID.
    def populate_customer_data_from_id(self):
        if not self.current_klant_id: return
        try:
            cursor = self.controller.get_connection().cursor()
            cursor.execute("SELECT * FROM klanten WHERE klant_id = ?", self.current_klant_id)
            customer = cursor.fetchone()
            if customer: self.populate_customer_data(customer)
        except pyodbc.Error as e: QMessageBox.critical(self, "Database Fout", f"Kon klantgegevens niet ophalen: {e}")
    
    # Reloads the list of available Grand Prix events from the database.
    def refresh_gp_list(self):
        self.gp_model.clear(); self.gp_model.setHorizontalHeaderLabels(["ID", "Naam", "Circuit", "Datum", "Prijs (€)", "Beschikbaar"])
        try:
            cursor = self.controller.get_connection().cursor()
            # Selects GPs that have not yet occurred.
            cursor.execute("SELECT gp_id, naam, circuit, datum, ticket_prijs, tickets_beschikbaar FROM gps WHERE datum >= GETDATE() ORDER BY datum")
            for gp in cursor.fetchall():
                row_data = [QStandardItem(str(gp.gp_id)), QStandardItem(gp.naam), QStandardItem(gp.circuit),
                            QStandardItem(gp.datum.strftime('%d-%m-%Y')), QStandardItem(f"{gp.ticket_prijs:.2f}"), QStandardItem(str(gp.tickets_beschikbaar))]
                self.gp_model.appendRow(row_data)
            self.gp_table.hideColumn(0) # Hides the internal GP ID from the user.
        except pyodbc.Error as e: QMessageBox.critical(self, "Database Error", f"Could not load the Grand Prix list: {e}")
    
    # Handles the logic for placing a new order.
    def plaats_bestelling(self):
        if not self.current_klant_id:
            QMessageBox.warning(self, "Geen Klant Geselecteerd", "Voor agenten: zoek eerst een klant op via e-mail.\nNieuwe klanten moeten zich eerst registreren."); return
        selected_indexes = self.gp_table.selectionModel().selectedRows()
        if not selected_indexes or not self.aantal_tickets_entry.text():
            QMessageBox.warning(self, "Ontbrekende Gegevens", "Selecteer een Grand Prix en voer het aantal tickets in."); return
        # Gathers all necessary data from the form.
        aantal_tickets = int(self.aantal_tickets_entry.text()); selected_row = selected_indexes[0].row()
        gekozen_gp_id = int(self.gp_model.item(selected_row, 0).text()); gp_naam = self.gp_model.item(selected_row, 1).text()
        gp_prijs = float(self.gp_model.item(selected_row, 4).text().replace(',', '.')); tickets_beschikbaar = int(self.gp_model.item(selected_row, 5).text())
        # Checks for ticket availability.
        if tickets_beschikbaar < aantal_tickets:
            QMessageBox.warning(self, "Niet Genoeg Tickets", f"Er zijn nog maar {tickets_beschikbaar} tickets beschikbaar."); return
        totaalprijs = gp_prijs * aantal_tickets
        # Asks for user confirmation.
        reply = QMessageBox.question(self, "Bevestig Bestelling", f"Totaalprijs: €{totaalprijs:.2f}\n\nWilt u doorgaan?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.No: return
        conn = self.controller.get_connection(); cursor = conn.cursor()
        try:
            # First, update the customer's address details in the database.
            update_sql = "UPDATE klanten SET voornaam=?, tussenvoegsel=?, achternaam=?, telefoonnummer=?, straatnaam=?, huisnummer=?, huisnummer_toevoeging=?, postcode=?, woonplaats=?, land=? WHERE klant_id=?"
            params = (self.voornaam_entry.text(), self.tussenvoegsel_entry.text() or None, self.achternaam_entry.text(), self.telefoon_entry.text() or None,
                      self.straat_entry.text() or None, int(self.huisnummer_entry.text()) if self.huisnummer_entry.text() else None,
                      self.toevoeging_entry.text() or None, self.postcode_entry.text() or None, self.woonplaats_entry.text() or None,
                      self.land_entry.text() or None, self.current_klant_id)
            cursor.execute(update_sql, params)
            # Second, insert the new order record.
            sql_bestelling = "INSERT INTO bestellingen (klant_id, gp_id, aantal_tickets, grand_prix, totaalprijs) VALUES (?, ?, ?, ?, ?)"
            cursor.execute(sql_bestelling, self.current_klant_id, gekozen_gp_id, aantal_tickets, gp_naam, totaalprijs)
            # Third, update the number of available tickets for the GP.
            cursor.execute("UPDATE gps SET tickets_beschikbaar = tickets_beschikbaar - ? WHERE gp_id = ?", (aantal_tickets, gekozen_gp_id))
            # Commits the transaction to make all changes permanent.
            conn.commit()
            QMessageBox.information(self, "Bestelling Succesvol", "De bestelling is verwerkt!"); self.controller.go_back_to_menu()
        except pyodbc.Error as e:
            # If any step fails, roll back the entire transaction.
            conn.rollback(); QMessageBox.critical(self, "Database Fout", f"Bestelling kon niet worden opgeslagen: {e}")
    
    # Resets all fields in the order form.
    def clear_fields(self, keep_email=False):
        self.current_klant_id = None
        if not keep_email: self.email_entry.clear()
        for field in [self.voornaam_entry, self.tussenvoegsel_entry, self.achternaam_entry, self.telefoon_entry, self.straat_entry,
                      self.huisnummer_entry, self.toevoeging_entry, self.postcode_entry, self.woonplaats_entry, self.land_entry, self.aantal_tickets_entry]:
            field.clear()
        self.gp_table.clearSelection()

# Frame to show a list of orders.
class ShowOrdersFrame(QWidget):
    # Initializes the show orders frame.
    def __init__(self, controller):
        super().__init__(); self.controller = controller; self.setup_ui()
    
    # Helper function to create a table item with centered text.
    def _create_centered_item(self, text):
        item = QStandardItem(str(text)); item.setTextAlignment(Qt.AlignCenter); return item
    
    # Creates and arranges the UI for displaying orders.
    def setup_ui(self):
        layout = QVBoxLayout(self); layout.setContentsMargins(20, 20, 20, 20); layout.setSpacing(15)
        # Search bar, primarily for agents.
        self.search_frame = QFrame(); search_layout = QHBoxLayout(self.search_frame)
        search_layout.addWidget(QLabel("Zoek op e-mail:")); self.search_input = QLineEdit()
        search_layout.addWidget(self.search_input); self.search_button = QPushButton("Zoek"); self.search_button.clicked.connect(self.search_by_email)
        search_layout.addWidget(self.search_button); layout.addWidget(self.search_frame)
        # Title label.
        self.title_label = QLabel("Bestellingen"); self.title_label.setObjectName("header_label"); self.title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title_label)
        # Table to display order data.
        self.orders_table = QTableView(); self.orders_model = QStandardItemModel()
        self.orders_table.setModel(self.orders_model); self.orders_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.orders_table.horizontalHeader().setStretchLastSection(True); layout.addWidget(self.orders_table, 1)
        # Bottom layout with a back button.
        bottom_layout = QHBoxLayout(); bottom_layout.addStretch()
        back_button = QPushButton("Terug naar Menu"); back_button.setObjectName("secondary_button"); back_button.clicked.connect(self.controller.go_back_to_menu)
        bottom_layout.addWidget(back_button); layout.addLayout(bottom_layout)
    
    # Refreshes the frame's content.
    def refresh(self, email=None):
        self.orders_model.clear(); self.orders_model.setHorizontalHeaderLabels(["Naam Klant", "Bestel ID", "Datum", "Grand Prix", "Tickets", "Totaalprijs (€)"])
        # If an email is provided (customer mode), hide search and load their orders.
        if email: self.search_frame.hide(); self.load_orders(email)
        # Otherwise (agent mode), show the search bar.
        else: self.search_frame.show(); self.search_input.clear(); self.title_label.setText("Zoek Bestellingen op E-mail")
    
    # Initiates a search for orders by the entered email.
    def search_by_email(self):
        email = self.search_input.text().strip()
        if email: self.load_orders(email)
        else: QMessageBox.warning(self, "Invoer Vereist", "Voer een e-mailadres in.")
    
    # Fetches and displays orders for a specific customer email.
    def load_orders(self, email):
        self.orders_model.clear(); self.orders_model.setHorizontalHeaderLabels(["Naam Klant", "Bestel ID", "Datum", "Grand Prix", "Tickets", "Totaalprijs (€)"])
        try:
            cursor = self.controller.get_connection().cursor()
            # Joins bestellingen and klanten tables to get full details.
            query = "SELECT k.voornaam, k.achternaam, b.* FROM bestellingen b JOIN klanten k ON b.klant_id = k.klant_id WHERE k.email = ? ORDER BY b.besteldatum DESC"
            bestellingen = cursor.execute(query, email).fetchall()
            if not bestellingen: self.title_label.setText(f"Geen bestellingen voor {email}")
            else:
                self.title_label.setText(f"Bestellingen voor {bestellingen[0].voornaam} {bestellingen[0].achternaam}")
                for b in bestellingen:
                    row_data = [self._create_centered_item(f"{b.voornaam} {b.achternaam}"), self._create_centered_item(b.bestelling_id),
                                             self._create_centered_item(b.besteldatum.strftime('%d-%m-%Y %H:%M')), self._create_centered_item(b.grand_prix),
                                             self._create_centered_item(b.aantal_tickets), self._create_centered_item(f"{b.totaalprijs:.2f}")]
                    self.orders_model.appendRow(row_data)
        except pyodbc.Error as e: QMessageBox.critical(self, "Database Fout", f"Kon bestellingen niet ophalen: {e}")

# Frame for agents to view all orders in the system.
class ShowAllOrdersFrame(QWidget):
    # Initializes the 'show all orders' frame.
    def __init__(self, controller):
        super().__init__(); self.controller = controller; self.setup_ui()
    
    # Helper function to create a table item with centered text.
    def _create_centered_item(self, text):
        item = QStandardItem(str(text)); item.setTextAlignment(Qt.AlignCenter); return item
    
    # Creates and arranges the UI for displaying all orders.
    def setup_ui(self):
        layout = QVBoxLayout(self); layout.setContentsMargins(20, 20, 20, 20); layout.setSpacing(15)
        title_label = QLabel("Alle Bestellingen"); title_label.setObjectName("header_label"); title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        # Table to display order data.
        self.orders_table = QTableView(); self.orders_model = QStandardItemModel()
        self.orders_table.setModel(self.orders_model); self.orders_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.orders_table.horizontalHeader().setStretchLastSection(True); layout.addWidget(self.orders_table, 1)
        # Bottom layout with a back button.
        bottom_layout = QHBoxLayout(); bottom_layout.addStretch()
        back_button = QPushButton("Terug naar Menu"); back_button.setObjectName("secondary_button"); back_button.clicked.connect(self.controller.go_back_to_menu)
        bottom_layout.addWidget(back_button); layout.addLayout(bottom_layout)
    
    # Fetches and displays all orders from the database.
    def refresh(self):
        self.orders_model.clear()
        self.orders_model.setHorizontalHeaderLabels(["Naam Klant", "E-mail", "Bestel ID", "Datum", "Grand Prix", "Tickets", "Totaalprijs (€)"])
        try:
            cursor = self.controller.get_connection().cursor()
            # Selects all orders, joining with customer table to get names and emails.
            query = "SELECT k.voornaam, k.achternaam, k.email, b.* FROM bestellingen b JOIN klanten k ON b.klant_id = k.klant_id ORDER BY b.besteldatum DESC"
            for b in cursor.execute(query).fetchall():
                row_data = [self._create_centered_item(f"{b.voornaam} {b.achternaam}"), self._create_centered_item(b.email),
                                         self._create_centered_item(b.bestelling_id), self._create_centered_item(b.besteldatum.strftime('%d-%m-%Y %H:%M')),
                                         self._create_centered_item(b.grand_prix), self._create_centered_item(b.aantal_tickets), self._create_centered_item(f"{b.totaalprijs:.2f}")]
                self.orders_model.appendRow(row_data)
        except pyodbc.Error as e: QMessageBox.critical(self, "Database Fout", f"Kon de bestellingen niet ophalen: {e}")

# Entry point of the application.
if __name__ == '__main__':
    # Creates the QApplication instance.
    app = QApplication(sys.argv)
    # Creates the main window of the application.
    main_window = F1TicketApp()
    # Shows the main window in full screen mode.
    main_window.showFullScreen()
    # Starts the application's event loop.
    sys.exit(app.exec_())