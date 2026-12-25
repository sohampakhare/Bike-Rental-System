# SmartRide – Smart Bike Rental System

## 1. Project Overview
SmartRide is a web-based Smart Bike Rental System developed using Python and Django. It connects bike owners who want to rent out their bikes with customers who need bikes for temporary use.

The system provides role-based access for Admin, Bike Owner, and Customer.

## 2. User Roles

### Admin
- Manage users, bike owners, and customers.
- Approve or reject bike listings.
- Manage bookings and reviews.
- Monitor platform statistics and rental revenue.

### Bike Owner
- Register and manage profile.
- Add, edit, and delete bike listings.
- Manage incoming booking requests.
- Accept or reject booking requests.
- View rental history.
- Mark rentals as completed.

### Customer
- Register and log in.
- Browse available bikes.
- Search bikes by category and location.
- View bike details and customer reviews.
- Book bikes for selected dates.
- View and cancel pending bookings.
- Submit reviews after completed rentals.

## 3. Technology Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Django
- **Database:** MySQL
- **Development Tools:** Visual Studio Code, MySQL Workbench, Git and GitHub

## 4. Project Structure

```text
Bike-Rental-System/
│
├── backend/
│   ├── config/
│   ├── accounts/
│   │   ├── migrations/
│   │   ├── templates/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── forms.py
│   │   ├── urls.py
│   │   └── admin.py
│   └── manage.py
│
├── frontend/
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```

## 5. Installation and Setup

### Step 1: Clone Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Bike-Rental-System
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory.

```env
DB_NAME=smart_bike_rental
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
```

Replace `your_mysql_password` with your local MySQL password.

### Step 5: Create MySQL Database

Create a database in MySQL:

```sql
CREATE DATABASE smart_bike_rental;
```

### Step 6: Run Migrations

```bash
cd backend
python manage.py migrate
```

### Step 7: Create Admin Account

```bash
python manage.py createsuperuser
```

### Step 8: Start Development Server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

Admin Panel:

http://127.0.0.1:8000/admin/

## 6. Database Models

The project contains four main custom models:

1. **UserProfile** – Stores user roles and profile information.
2. **Bike** – Stores bike details, rental prices, images, and approval status.
3. **Booking** – Stores customer booking and rental information.
4. **Review** – Stores customer ratings and feedback.

Django's built-in User model is used for authentication.

## 7. Key Features

- Role-based authentication and dashboards.
- Bike listing and management.
- Admin bike approval system.
- Bike search and discovery.
- Booking date availability validation.
- Booking request management.
- Rental completion management.
- Customer reviews and ratings.
- Dashboard statistics.

## 8. Future Enhancements

- Online payment gateway integration.
- GPS-based bike tracking.
- Mobile application.
- Automated identity verification.
- AI-based bike recommendations.

## 9. Project Information

**Project Name:** SmartRide – Smart Bike Rental System  
**Project Type:** MCA Academic Project  
**Backend:** Python Django  
**Database:** MySQL