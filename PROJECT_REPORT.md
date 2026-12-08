
# PLACETRACK
## Campus Placement Management System

### 1. Introduction
PlaceTrack is a web-based campus placement management system developed to help students manage and track their job applications in one place.

Students can record company details, job roles, application dates and selection status. The system provides a dashboard to monitor placement progress.

### 2. Problem Statement
Students often apply to multiple companies during placement season. Managing application details manually can become difficult and may lead to missed updates.

PlaceTrack provides a centralized platform to organize and track these applications.

### 3. Objectives
- To develop a user-friendly placement tracking system.
- To maintain job application records.
- To provide search and filtering functionality.
- To display placement statistics.
- To allow students to manage their applications securely.
- To export application records in CSV format.

### 4. Technologies Used
- Frontend: HTML, CSS, JavaScript
- Backend: Python and Flask
- Database: SQLite
- Charts: Chart.js
- Authentication: Flask-Login

### 5. System Requirements

#### Hardware Requirements
- Computer or Laptop
- Minimum 4 GB RAM
- Minimum 500 MB free storage

#### Software Requirements
- Operating System: Windows 10/11
- Python 3.x
- Visual Studio Code
- Flask Framework
- SQLite Database
- Web Browser

### 6. Database Design

PlaceTrack uses an SQLite database named `placements.db`.

#### Table 1: Users
| Field | Description |
|---|---|
| id | Unique user ID |
| username | User's username |
| email | User's email |
| password | Hashed password |

#### Table 2: Applications
| Field | Description |
|---|---|
| id | Unique application ID |
| company | Company name |
| role | Job role |
| status | Application status |
| applied_date | Date of application |
| user_id | ID of the user who owns the application |

### 7. Main Modules

1. **User Authentication:** Registration, login and logout.
2. **Application Management:** Add, edit and delete applications.
3. **Search and Filter:** Find applications by company and status.
4. **Dashboard:** Display application statistics and success rate.
5. **Analytics:** Visualize placement progress using charts.
6. **CSV Export:** Download application records.

### 8. Testing

The following test cases are used to verify the functionality of PlaceTrack.

| Test Case | Expected Result |
|---|---|
| User Registration | Account created successfully |
| User Login | User logged in successfully |
| Add Application | Application saved in database |
| Edit Application | Application details updated |
| Delete Application | Application deleted |
| Search Company | Matching records displayed |
| Filter by Status | Filtered records displayed |
| CSV Export | CSV file downloaded |

### 9. Results

PlaceTrack successfully provides a platform for students to manage their placement applications.

The system displays application statistics, supports searching and filtering, and provides graphical analytics. Users can also export their application records.

### 10. Conclusion

PlaceTrack is a useful web-based application developed to simplify the campus placement tracking process.

It helps students maintain their application records, monitor their progress and manage placement activities efficiently.

### 11. Future Scope

The project can be improved in the future by adding:

- Email notifications for interview updates.
- Resume upload and management.
- Admin dashboard for placement coordinators.
- Placement eligibility checking.
- Automated job recommendations.
