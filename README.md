# ERISA Recovery Claims Management Demo

A lightweight, functional web application built for the ERISA Recovery Dev Challenge. This demo mimics the core workflow of analyzing insurance claims, featuring a dynamic list view, detailed claim inspection, and user annotation capabilities—all without full page reloads thanks to HTMX.

**Live Demo Preview:** 

- Render Demo: https://erisa-project.onrender.com/
- Replit Demo: https://replit.com/join/mkxyxpwbzq-pathakishan333


**Demo Admin Credentials:** 

- **Render**: admin / Eris@123
- **Replit**: admin / admin123


---
## 🎯 Features Overview

### ✅ Core Requirements
- **Data Ingestion**: Management command (`load_claims` and `load_details`) to seamlessly load initial claim data from CSV/JSON into SQLite.
- **Claims List View**: Clean table displaying Claim ID, Patient, Billed Amount, Paid Amount, Status, Insurer, and Discharge Date.
- **HTMX Detail View**: Click "View" on any claim to instantly load its details (CPT Codes, Denial Reason, Notes) in a modal/side panel without reloading the page.
- **Flag & Annotate**: Authenticated users can:
    - **Flag claims** for review (stored in DB with user and timestamp).
    - **Add custom notes** to claims for collaboration and analysis.
- **Search & Filter**: Real-time search by Claim ID and Insurer Name, with advanced filters for Flagged Status, Insurer, Discharge Date, Billed Amount, Paid Amount, and Claim Status.


### ✅ Bonus Features
- **Admin Dashboard**: Extended Django Admin interface with basic statistics:
    - Total number of claims, flagged claims, and denied claims.
    - Calculated underpayment amount (`billed_amount - paid_amount`).
    - Charts and graphs showing claim statistics
- **User Authentication**: Full login/logout system. All user-generated flags and notes are attributed to the logged-in user.

---

## 🛠️ Tech Stack

*   **Backend:** Django 
*   **Database:** SQLite
*   **Frontend:** HTML5, CSS3
*   **Interactivity:** HTMX, Alpine.js
*   **Data visualization:** Chart.js
*   **Styling:** Custom CSS with Flexbox/Grid (Lightweight, no heavy framework)
*   **Package Management:** pip, requirements.txt

---

# 📦 Installation & Setup

Follow these steps to get the project running on your local machine.

### Prerequisites
*   Python 3.9+
*   pip
*   Git

### 1. Clone the Repository
```bash
git clone https://github.com/ishanpathak3/erisa_project.git
cd erisa_project
```

### 2. Create Virtual Environment
```bash
# Create virtual environment
python -m venv erisa_env

# Activate virtual environment
# On Windows:
erisa_env\Scripts\activate
# On macOS/Linux:
source erisa_env/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database Setup
```bash
# Run migrations
python manage.py migrate

# Create superuser (for admin access)
python manage.py createsuperuser
```

### 5. Load Sample Data
```bash
# Load claims data (supports both CSV and JSON)
python manage.py load_claims claims/data/claims.csv
# OR
python manage.py load_claims claims/data/claims.json

# Load claim details (supports both CSV and JSON)
python manage.py load_details claims/data/details.csv
# OR
python manage.py load_details claims/data/details.json
```

### 6. Run Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to view the application.

---

## 🎮 Usage Guide

### Basic Workflow

#### 1. **Browse Claims**
- View all claims in a paginated table.
- **Table displays**: Claim ID, Patient Name, Billed Amount, Paid Amount, Status, Insurer, and Discharge Date
- **Navigate Pages**: Use "Previous" and "Next" buttons to browse through large datasets


#### 2. **Search & Filter** 
- **Real-time Search**: Use the search bar to instantly find claims by Claim ID or Name
- **Advanced Filters**: Apply multiple filters simultaneously:
  - Filter by Claim Status (Paid, Denied, Under Review)
  - Filter by Insurer (United Healthcare, Aetna, Cigna, etc.)
  - Filter by Flagged Status (Show only flagged claims)
  - Filter by Discharge Date
  - Amount range filtering for Billed/Paid amounts
- **Combined Power**: Search and filters work together - search for "United" then filter by "Denied" status
- **Instant Results**: All filtering happens without page reloads thanks to HTMX


#### 3. **View Claim Details** 
- **Click "View"**: Click the "View" button on any claim row
- **HTMX Modal**: Details load instantly in a modal/side panel without page refresh
- **Detailed Information**: See extended data including:
  - CPT Codes (medical procedure codes)
  - Denial Reasons (if applicable)
  - All user-generated notes and flags


#### 4. **Interactive Annotations**
- **Flag Claims**: Click "Flag for Review" to mark claims requiring attention
  - Flags are stored with your username and timestamp
  - Only admin can unflag all flags, users are restricted to only their own flag.
- **Add Notes**: Add custom annotations and comments
  - Each note shows who created it and when
- **View History**: See all flags and notes with:
  - **User Attribution**: Who created each flag/note
  - **Timestamps**: Exact date and time of creation
  - **Chronological Order**: Notes and flags displayed in timeline format

#### 5. **Admin Dashboard** 
- **Access**: Navigate to the Dashboard link in the main navigation
- **Desktop Only**: Dashboard is optimized for desktop viewing and disabled on mobile devices
- **Statistics Overview**:
  - Total Claims count
  - Flagged Claims count
  - Average Underpayment calculations
- **Visual Analytics**: Charts and graphs showing:
  - Claims distribution by insurer
  - Monthly trends and patterns


### Key Features
- **Zero Page Reloads**: HTMX powers all interactions for seamless user experience
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile (except dashboard)
- **User Tracking**: Every flag and note is attributed to the logged-in user
- **Real-time Updates**: Search, filter, and detail views update instantly
- **Collaboration Ready**: Multiple users can flag and annotate the same claims
- **Audit Trail**: Complete history of who did what and when


# 👨‍💻 Author

**Ishan Pathak**  
*Full-Stack Developer & Student*

📧 **Email:** pathakishan333@gmail.com  
🔗 **GitHub:** [github.com/ishanpathak3](https://github.com/ishanpathak3)  
💼 **LinkedIn:** [linkedin.com/in/ishan-pathak333](https://www.linkedin.com/in/ishan-pathak333/)  


# 🏆 Challenge Submission

**Submission Date:**  September 3, 2025
**Challenge:** ERISA Recovery Dev Challenge 2025  

**Challenge Requirements Met:**
- ✅ Data Ingestion via Management Commands
- ✅ Claims List View with All Required Fields
- ✅ HTMX Detail View (No Page Reloads)
- ✅ Flag & Annotate Functionality
- ✅ Search & Filter Implementation
- ✅ **Bonus:** Admin Dashboard with Statistics
- ✅ **Bonus:** User Authentication System

---


## 🤝 Contributing

This project was built for the ERISA Recovery Dev Challenge. If you'd like to suggest improvements:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📄 License

This project is created for the ERISA Recovery Dev Challenge and is intended for demonstration purposes.

---



