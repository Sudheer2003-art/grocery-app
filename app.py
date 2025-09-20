# app.py

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt

app = Flask(__name__)
bcrypt = Bcrypt(app)

# --- CONFIGURATION ---
app.secret_key = 'your_very_secret_key' # Change this!

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root' # Your MySQL username
app.config['MYSQL_PASSWORD'] = 'sudheer' # Your MySQL password
app.config['MYSQL_DB'] = 'grocery_db'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor' # Returns results as dictionaries

mysql = MySQL(app)

# --- ROUTES ---

@app.route('/')
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT p.id, p.name, p.price, p.image_url, v.store_name FROM products p JOIN vendors v ON p.vendor_id = v.id WHERE v.is_approved = TRUE")
    products = cur.fetchall()
    cur.close()
    return render_template('index.html', products=products)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Get form fields
        name = request.form['name']
        email = request.form['email']
        role = request.form['role']
        password = request.form['password']
        
        # Hash the password
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        cur = mysql.connection.cursor()
        
        # Check if user already exists
        cur.execute("SELECT * FROM users WHERE email = %s", [email])
        if cur.fetchone():
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))

        # Insert new user
        cur.execute("INSERT INTO users(name, email, password, role) VALUES(%s, %s, %s, %s)", (name, email, hashed_password, role))
        user_id = cur.lastrowid
        
        # If the user is a vendor, create a vendor entry
        if role == 'vendor':
            store_name = request.form['store_name']
            cur.execute("INSERT INTO vendors(user_id, store_name) VALUES (%s, %s)", (user_id, store_name))

        mysql.connection.commit()
        cur.close()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password_candidate = request.form['password']
        
        cur = mysql.connection.cursor()
        result = cur.execute("SELECT * FROM users WHERE email = %s", [email])
        
        if result > 0:
            user = cur.fetchone()
            cur.close()
            # Compare passwords
            if bcrypt.check_password_hash(user['password'], password_candidate):
                # Passwords match, set session
                session['logged_in'] = True
                session['user_id'] = user['id']
                session['name'] = user['name']
                session['role'] = user['role']
                
                flash('You are now logged in', 'success')
                
                # Redirect based on role
                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user['role'] == 'vendor':
                    return redirect(url_for('vendor_dashboard'))
                else:
                    return redirect(url_for('index'))
            else:
                flash('Invalid password', 'danger')
                return redirect(url_for('login'))
        else:
            flash('Email not found', 'danger')
            return redirect(url_for('login'))
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You are now logged out', 'success')
    return redirect(url_for('login'))
    
# --- VENDOR DASHBOARD ---
@app.route('/vendor/dashboard')
def vendor_dashboard():
    # Check if user is a logged-in vendor
    if 'logged_in' in session and session['role'] == 'vendor':
        # Fetch products for this vendor
        user_id = session['user_id']
        cur = mysql.connection.cursor()
        
        # First get vendor_id from user_id
        cur.execute("SELECT id FROM vendors WHERE user_id = %s", [user_id])
        vendor = cur.fetchone()

        if vendor:
            vendor_id = vendor['id']
            cur.execute("SELECT * FROM products WHERE vendor_id = %s", [vendor_id])
            products = cur.fetchall()
            cur.close()
            return render_template('vendor_dashboard.html', products=products)
        else:
            flash('Vendor profile not found.', 'danger')
            return redirect(url_for('index'))

    else:
        flash('Unauthorized. Please login as a vendor.', 'danger')
        return redirect(url_for('login'))

# --- ADMIN DASHBOARD ---
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'logged_in' in session and session['role'] == 'admin':
         cur = mysql.connection.cursor()
         cur.execute("SELECT v.id, v.store_name, u.name, u.email, v.is_approved FROM vendors v JOIN users u ON v.user_id = u.id")
         vendors = cur.fetchall()
         cur.close()
         return render_template('admin_dashboard.html', vendors=vendors)
    else:
        flash('Unauthorized. Please login as an admin.', 'danger')
        return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)