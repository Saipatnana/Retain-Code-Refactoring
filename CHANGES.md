## 🐛 Major Issues Identified

1. **SQL Injection Risk**  
   - Raw SQL queries were constructed using f-strings (e.g., `f"INSERT INTO users..."`)
   - ✅ **Fixed:** Replaced with parameterized queries (`cursor.execute(..., (?, ?, ?))`)

2. **No Password Hashing**  
   - Passwords were stored and compared as plain text.
   - ✅ **Fixed:** Implemented password hashing using `bcrypt`.

3. **Poor Code Structure**  
   - All logic was dumped in one file (`app.py`).
   - ✅ **Fixed:** Refactored routes into modular `Blueprints`, moved config/database/utils into separate files.

4. **No Input Validation**  
   - Data was loaded via `json.loads(request.get_data())`, which is brittle.
   - ✅ **Fixed:** Switched to `request.get_json()` and added field validation with proper error responses.

5. **No Error Handling**
   - Code crashed on bad input or database issues.
   - ✅ **Fixed:** Wrapped risky DB operations in try-except blocks and returned structured JSON error responses.

6. **No Response Format Standardization**
   - Returned raw strings or partial dicts.
   - ✅ **Fixed:** All responses now follow consistent JSON format with `status`, `message`, or `data` fields.

7. **Email Uniqueness Not Enforced**
   - Duplicate emails could be inserted.
   - ✅ **Fixed:** Added database uniqueness constraint and code-side pre-checks.

8. **Hardcoded Secrets**
   - JWT secret was hardcoded as `'super-secret-key'`.
   - ✅ **Fixed:** Moved to `.env` file and loaded with `python-dotenv`.

9. **JWT Not Implemented**
   - Authentication relied on plaintext or was missing.
   - ✅ **Fixed:** Integrated `Flask-JWT-Extended` for login token generation and protected routes.
---

## ✅ Changes Made
1. **Replaced Raw SQL with Parameterized Queries**  
   - Rewrote all SQL statements to use `?` placeholders to prevent SQL injection.
   - Example: `cursor.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)", (name, email, hashed_password))`

2. **Implemented Password Hashing**  
   - Added `bcrypt` for hashing user passwords before storing in the database.
   - Passwords are verified securely during login using `bcrypt.checkpw()`.

3. **Refactored Project Structure**  
   - Split monolithic `app.py` into modular components:
     - `routes.py` for API endpoints
     - `db.py` for database connection
     - `utils.py` for helpers like password functions
     - `models.py` for database creation and connection

4. **Improved Input Validation**  
   - Switched from `json.loads(request.get_data())` to `request.get_json()` for better parsing.
   - Added manual validation for required fields with proper 400 responses if missing.

5. **Added Error Handling**  
   - Wrapped all database and parsing operations with try-except blocks.
   - Returned standardized JSON error responses with appropriate status codes.

6. **Standardized API Responses**  
   - Introduced a consistent response format for all endpoints:
     ```json
     {
       "status": "success" | "error",
       "message": "string",
       "data": { ... } // optional
     }
     ```

7. **Enforced Email Uniqueness**  
   - Added a unique constraint to the `email` field in the `users` table.
   - Added a pre-check before inserting users to return an error if email already exists.

8. **Moved Secrets to `.env` File**  
   - Created a `.env` file and used `python-dotenv` to load environment variables.
   - JWT secret key and other sensitive config are no longer hardcoded.

9. **Integrated JWT for Authentication**  
   - Used `Flask-JWT-Extended` to implement secure login and token-based session management.
   - Added decorators like `@jwt_required()` to protect routes.
---

## ⚖️ Assumptions and Trade-offs

### 🔎 Assumptions

1. **Limited User Roles**  
   We assumed there are only two types of users: regular users and admins. More granular role management was not implemented due to scope constraints.

2. **Simple User Model**  
   We assumed basic user information (name, email, password) is sufficient for this system's current use case.

3. **Local Development Environment**  
   Assumed the app would be run in a local or small-scale environment (SQLite as the DB). No scaling or production concerns like load balancing or rate limiting were considered.

4. **Token Expiry and Refresh Not Required**  
   JWTs were implemented with basic expiration. No refresh token logic was added assuming short-lived sessions or periodic re-login is acceptable for now.

5. **No Frontend Integration Needed**  
   We assumed the API would be tested via tools like Postman or curl. Hence, no CORS, frontend error formatting, or frontend-specific headers were prioritized.

---

### ⚖️ Trade-offs

1. **Chose SQLite Over PostgreSQL or MySQL**  
   While SQLite is lightweight and easy to set up, it's not ideal for high-concurrency or production environments. We traded robustness for simplicity.

2. **Simple Error Handling Over Granular Exception Classes**  
   Instead of custom exception classes for different errors (e.g., `UserExistsError`, `ValidationError`), we opted for basic try-except with standard messages to keep things lightweight.

3. **bcrypt Instead of argon2**  
   While `argon2` is a newer, more secure password hashing algorithm, we chose `bcrypt` due to its widespread adoption, ease of use, and good security in most scenarios.

4. **Manual Validation Over Libraries**  
   We used simple Python code for validation instead of robust schema validators like Marshmallow or Pydantic. This saved setup time but may lead to more verbose validation logic.

5. **Minimal Logging**  
   We did not implement structured logging or error tracking tools (e.g., Sentry), assuming a developer would monitor logs manually during testing and development.

---

## 🚀 What I Would Do with More Time
1. **Implement Token Refresh Logic**
   - Add refresh tokens alongside access tokens for better session management and user experience.
2. **Add Pagination and Filtering**
   - Implement pagination and query filtering for list-based endpoints (e.g., `/users`) to improve scalability.
3. **Frontend Client**
   - Build a small React or Next.js frontend to demonstrate API integration and give a better user experience.