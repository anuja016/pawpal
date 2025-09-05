# PawPal

#### Video Demo: <https://youtu.be/9N89FUWu7E0>

#### Description:
Dog Social is a social media web application for dog lovers that empowers dog owners to interact with each other and find friends for their dogs. Each user can create a profile for their dog, including details such as name, breed, age, and contact information. Users can also upload photos to their own gallery, explore other users' profiles, and send private messages.

The goal of this project is to combine database management using the SQL module from the CS50 library, server-side logic with Flask and Python, and client-side design using HTML, Javascript and CSS to simulate using  a functioning social network but specialized for pets.

---

### Project Structure

- **app.py**
  The main Flask application. Contains all route definitions, database queries, and login/session management. app.py contains a total of 15 routes which use POST-only, GET-only and both GET and POST in combination.

  Design choices related to app.py include:
  1. Use of @login_required Decorator - This ensures only authenticated users can access private pages and actions
  2. Restful approach to resource handling - /profile/`<int:id>` cleanly identifies a specific user’s profile, /delete/`<int:photo_id>` targets a specific photo to delete, /message/`<int:receiver_id>` is used for one-on-one messaging, while /mail lists all messages.
  3. Combination of GET and POST for Forms - /login, /register, /edit, and /add accept both. This separates form display from form processing.
  4. Dedicated Routes for JSON Responses - /search returns JSON instead of rendering a template, making it suitable for live search with AJAX
  5. User-friendly redirections.

- **helpers.py**
  helpers.py contains helper functions like apology() for error messages and login_required decorator for route protection.

  Design Choices Related to helpers.py include:
  1. Implementation of a custom @login_required decorator instead of checking login status inside every route.
  2. Handling of potential errors using custom apology function.

- **dogs.db**
  This SQLite database consists of three tables, users, messages and photos storing all user data, profiles, photos, and messages.

  **Design Choices Related to dogs.db**
  - Your dogs.db uses three main tables: users, messages, and photos.
  - Users store profile and login details with unique usernames and hashed passwords.
  - Messages link senders and receivers via foreign keys with automatic timestamps.
  - Photos store filenames tied to users, also timestamped. Storing only filenames instead of the actual images prevents database bloat.
  - This data was enough to access the photo actually stored in the uploads folder in static with the use of a few functions in os.

- **templates/**
  HTML templates using Jinja:
  - `layout.html` – Base layout shared across pages.
  - `login.html` – Login form.
  - `register.html` – Registration form.
  - `homepage.html` – Main feed after login.
  - `profile.html` – Displays a dog’s profile.
  - `edit.html` – Edit profile details.
  - `add_photo.html` – Upload new photos.
  - `delete_photo.html` – Remove photos.
  - `mail.html` – Inbox for messages.
  - `message.html` – Compose message.
  - `view_message.html` – View individual messages.
  - `explore.html` – Explore other users’ profiles.

  **Design Choices Related to HTML templates**
  - The layout.html design emphasizes responsive, user-friendly navigation using Bootstrap, with a dynamic navbar showing links based on login state. Branding is colorful and prominent, flash messages are clearly displayed, and a central container ensures content is neatly centered and readable across devices.
  - The homepage.html design focuses on user-centric presentation: a profile card highlights the user and their dog with picture, name, and description, while action buttons enable quick photo management. The gallery grid is responsive, using Bootstrap’s rows and columns, with uniform, cropped images for a clean, organized look.
  - The mail.html design emphasizes readability and message context: messages are displayed as cards with color-coded backgrounds—blue for outgoing, light for incoming. Each card shows sender/receiver, a message preview, and timestamp, with clickable links for detailed views.
  - The explore.html design prioritizes interactive user discovery: a centered search bar with live AJAX search displays matching users dynamically in a responsive list, with hover effects for clarity and clickable links to profiles, ensuring a smooth, user-friendly exploration experience.
  - The edit.html design emphasizes flexible, user-driven profile updates: a clear form lets users choose which field to modify, enter new text or upload a profile picture, with Bootstrap styling for readability and a prominent submit button to save changes.
  - All other HTML files follow similar design patterns.

- **static/**
  - `styles.css` – Custom CSS styling.
  - `logo.webp` – Logo for branding.
  - `uploads/` – User-uploaded images.

---

### Features

- **User Authentication**: Registration, login, and session tracking.
- **Profile Pages**: Each user creates a profile for their dog.
- **Photo Gallery**: Upload, display, and delete dog photos.
- **Messaging System**: Users can send and view messages.
- **Explore**: Browse other dog profiles.
- **Flash Messages**: User feedback for actions.
- **Database-backed**: All user and photo data is persisted in the SQLite database dogs.db.

---

### Design Choices Summarized.

- Used **Flask** for lightweight server-side management.
- Database handled with **SQLite** for simplicity and portability.
- **Jinja2 templates** to avoid redundancy in HTML.
- Navigation logic (showing *Login/Register* or *Logout/Profile*) handled via session variables.
- Separated **static** files (CSS, images, uploads) from templates for cleaner organization.
- A minimal use of JavaScript keeps the focus on Flask and SQL for server-side functionality.

---

### How to Run

1. Clone the repository.
2. Ensure Python, Flask, and CS50 Library are installed.
3. Run `flask run`.
4. Open the provided localhost URL in a browser.

---

### Future Improvements
- Add password reset system.
- Support comments and likes on photos.
- Add search functionality for profiles.
- Enhance UI with more responsive design.
