import MySQLdb
from flask import Flask, render_template, request, redirect, flash, session, make_response
from datetime import datetime, timedelta, date

app = Flask(__name__)

app.secret_key = "boxoffi"

db = MySQLdb.connect(

    host="localhost",

    user="root",

    passwd="root",

    database="boxoffice"

)

cursor = db.cursor()


@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        role = request.form['role']

        email = request.form['email']

        password = request.form['password']

        if role == "" or email == "" or password == "":

            flash("All Fields Are Mandatory")

            return redirect('/')

        if "@" not in email or ".com" not in email:

            flash("Invalid Email Format")

            return redirect('/')

        has_upper = False

        has_lower = False

        has_special = False

        for i in password:

            if i.isupper():

                has_upper = True

            elif i.islower():

                has_lower = True

            elif not i.isalnum():

                has_special = True

        if not has_upper or not has_lower or not has_special:

            flash("Password must contain uppercase, lowercase and special character")

            return redirect('/')

        query = """SELECT * FROM user WHERE BINARY email_address=%s AND BINARY password=%s AND role=%s"""

        cursor.execute(query, (email, password, role))

        user = cursor.fetchone()

        if user:

            session['role'] = user[7]

            session['name'] = user[1]

            session['email'] = user[0]

            if user[7] == "admin":

                return redirect('/adminhome')

            elif user[7] == "tech_admin":

                return redirect('/tech_admin')

            elif user[7] == "user":

                return redirect('/customerhome')

        else:

            flash("Invalid Credentials / User Not Registered")

            return redirect('/')

    return render_template('login.html')


@app.route('/adminhome')
def adminhome():

    if session.get('role') != 'admin':

        return redirect('/')

    return render_template("adminhotel.html", name=session['name'])


@app.route('/customerhome')
def customerhome():

    if session.get('role') != 'user':

        return redirect('/')

    return render_template("customer-home.html", name=session['name'])


@app.route('/logout')
def logout():

    session.clear()

    flash("Logged Out Successfully")

    return redirect('/')


@app.route('/addmovie', methods=['GET', 'POST'])
def addmovie():

    if session.get('role') != 'admin':

        return redirect('/')

    if request.method == 'POST':

        movie_name = request.form['movie_name']

        language = request.form['language']

        category = request.form['category']

        release_date = request.form['release_date']

        if movie_name == "" or language == "" or category == "" or release_date == "":

            flash("Please fill all the fields!")

            return redirect('/addmovie')

        for i in movie_name:

            if not i.isalnum() and i != " ":

                flash("Movie Name accepts alphabets and digits only")

                return redirect('/addmovie')

        selected_date = datetime.strptime(release_date, "%Y-%m-%d").date()

        if selected_date < datetime.today().date() + timedelta(days=5):

            flash("Release Date must be at least 5 days greater than current date")

            return redirect('/addmovie')

        cursor.execute(
            "SELECT * FROM movie WHERE movie_name=%s", (movie_name,))

        data = cursor.fetchone()

        if data:

            flash("Movie already exists.")

            return redirect('/addmovie')

        cursor.execute(

            "INSERT INTO movie VALUES(%s,%s,%s,%s)",

            (movie_name, language, category, release_date)

        )

        db.commit()

        flash("Movie added successfully!", "success")

        return redirect('/addmovie')

    return render_template('addmovie.html', name=session['name'])


@app.route('/deletemovie', methods=['GET', 'POST'])
def deletemovie():

    if session.get('role') != 'admin':

        return redirect('/')

    cur = db.cursor()

    if request.method == 'POST':

        movie_name = request.form.get('movie_name')

        if not movie_name:

            flash("Please select the movie to be deleted", "error")

            return redirect('/deletemovie')

        cur.execute("DELETE FROM booking WHERE movie_name=%s", (movie_name,))

        cur.execute("DELETE FROM schedule WHERE movie_name=%s", (movie_name,))

        cur.execute("DELETE FROM movie WHERE movie_name=%s", (movie_name,))

        db.commit()

        flash("Movie deleted successfully!", "success")

        return redirect('/deletemovie')

    cur.execute("SELECT * FROM movie")

    movies = cur.fetchall()

    cur.close()

    return render_template('deletemovie.html', movies=movies, name=session.get('name'))


@app.route('/viewmovie', methods=['GET', 'POST'])
def viewmovie():

    if session.get('role') != 'admin':

        return redirect('/')

    cur = db.cursor()

    query = "SELECT * FROM movie WHERE 1F=1"

    filters = []

    if request.method == 'POST':

        movie = request.form.get('movie_name')

        lang = request.form.get('language')

        cat = request.form.get('category')

        date = request.form.get('release_date')

        if movie:

            query += " AND movie_name=%s"

            filters.append(movie)

        if lang:

            query += " AND language=%s"

            filters.append(lang)

        if cat:

            query += " AND category=%s"

            filters.append(cat)

        if date:

            query += " AND release_date=%s"

            filters.append(date)

    cur.execute(query, filters)

    movies = cur.fetchall()

    cur.execute("SELECT movie_name FROM movie")

    movie_names = [i[0] for i in cur.fetchall()]

    if not movies:

        flash("No movies found for the selected filters", "error")

    return render_template("viewmovie.html", movies=movies, movie_names=movie_names, name=session.get('name'))


@app.route('/addtheater', methods=['GET', 'POST'])
def addtheater():

    if session.get('role') != 'admin':

        return redirect('/')

    if request.method == 'POST':

        name = request.form['theater_name']

        email = request.form['owner_email']

        show = request.form['show_time']

        capacity = request.form['capacity']

        price = request.form['price']

        if not name or not email or not show or not capacity or not price:

            flash("Please fill all the fields")

            return redirect('/addtheater')

        if not name.replace(" ", "").isalnum():

            flash("Theater name must contain only letters and numbers")

            return redirect('/addtheater')

        valid_times = ["10AM to 1PM", "2PM to 5PM", "6PM to 9PM"]

        if show not in valid_times:

            flash("Invalid show time")

            return redirect('/addtheater')

        cur = db.cursor()

        cur.execute(
            "SELECT * FROM user WHERE email_address=%s AND role=%s", (email, 'tech_admin'))

        user = cur.fetchone()

        if not user:

            flash("Owner email must belong to a registered Tech Admin.")

            return redirect('/addtheater')

        cur.execute("SELECT * FROM theater WHERE theater_name=%s", (name,))

        exists = cur.fetchone()

        if exists:

            flash("Theater already exists.")

            return redirect('/addtheater')

        if int(capacity) < 0:

            flash("Capacity must be non-negative")

            return redirect('/addtheater')

        if float(price) < 0:

            flash("Price must be non-negative")

            return redirect('/addtheater')

        cur.execute(

            "INSERT INTO theater(theater_name, owner_email, show_time, seat_capacity, price_per_ticket) VALUES(%s,%s,%s,%s,%s)",

            (name, email, show, capacity, price)

        )

        db.commit()

        cur.close()

        flash("Theater added successfully!")

        return redirect('/addtheater')

    return render_template('addtheater.html', name=session.get('name'))


@app.route('/viewtheater', methods=['GET', 'POST'])
def viewtheater():

    if session.get('role') != 'admin':

        return redirect('/')

    cur = db.cursor()

    if request.method == 'POST':

        name = request.form.get('theater_name') or ""

        email = request.form.get('owner_email') or ""

        cur.execute(

            "SELECT * FROM theater WHERE theater_name LIKE %s AND owner_email LIKE %s",

            ('%' + name + '%', '%' + email + '%')

        )

        theaters = cur.fetchall()

        if not theaters:

            flash("No theaters found.")

    else:

        cur.execute("SELECT * FROM theater")

        theaters = cur.fetchall()

    return render_template("viewtheater.html", theaters=theaters, name=session.get('name'))


@app.route('/change-password', methods=['GET', 'POST'])
def change_password():

    if request.method == 'POST':

        email = request.form['email']

        old = request.form['old_password']

        new = request.form['new_password']

        confirm = request.form['confirm_password']

        if not email or not old or not new or not confirm:

            flash("All fields are mandatory")

            return redirect('/change-password')

        cursor.execute(

            "SELECT * FROM user WHERE email_address=%s AND password=%s",

            (email, old)

        )

        if not cursor.fetchone():

            flash("Invalid username or password")

            return redirect('/change-password')

        if new != confirm:

            flash("Passwords do not match")

            return redirect('/change-password')

        cursor.execute(

            "UPDATE user SET password=%s WHERE email_address=%s",

            (new, email)

        )

        db.commit()

        flash("Password updated")

        return redirect('/')

    return render_template('update.html')


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']

        email = request.form['email']

        mobile = request.form['mobile']

        dob = request.form['dob']

        password = request.form['password']

        confirm = request.form['confirm']

        question = request.form['question']

        answer = request.form['answer']

        if not username or not email or not mobile or not dob or not password or not confirm or not question or not answer:

            flash("All fields are mandatory")

            return redirect('/register')

        if password != confirm:

            flash("Passwords do not match")

            return redirect('/register')

        if not mobile.isdigit() or len(mobile) != 10:

            flash("Invalid mobile number")

            return redirect('/register')

        if dob > datetime.now().strftime("%Y-%m-%d"):

            flash("Invalid DOB")

            return redirect('/register')

        cursor.execute("SELECT * FROM user WHERE email_address=%s", (email,))

        if cursor.fetchone():

            flash("Email already exists")

            return redirect('/register')

        cursor.execute("SELECT * FROM user WHERE mobile_number=%s", (mobile,))

        if cursor.fetchone():

            flash("Mobile already exists")

            return redirect('/register')

        query = """

        INSERT INTO user

        (email_address, user_name, mobile_number, date_of_birth, password, security_question, security_answer, role)

        VALUES (%s,%s,%s,%s,%s,%s,%s,'user')

        """

        cursor.execute(query, (email, username, mobile,
                       dob, password, question, answer))

        db.commit()

        flash("Registered successfully")

        return redirect('/')

    return render_template('register.html')


@app.route('/tech_admin')
def tech_admin():

    if session.get('role') != 'tech_admin':

        return redirect('/')

    return render_template("tech_home.html", name=session['name'])


@app.route('/schedule', methods=['GET', 'POST'])
def schedule():

    if session.get('role') != 'tech_admin':

        return redirect('/')

    cursor = db.cursor()

    cursor.execute("SELECT movie_name, release_date FROM movie")

    movies = cursor.fetchall()

    cursor.execute("SELECT theater_name FROM theater")

    theaters = cursor.fetchall()

    today = date.today()

    if request.method == 'POST':

        movie_name = request.form['movie_name']

        theater_name = request.form['theater_name']

        start_date = request.form['start_date']

        end_date = request.form['end_date']

        if movie_name == "" or theater_name == "" or start_date == "" or end_date == "":

            flash("All fields are mandatory", "error")

            return render_template('schedule_movie.html', movies=movies, theaters=theaters, name=session['name'])

        start_obj = datetime.strptime(start_date, "%Y-%m-%d").date()

        end_obj = datetime.strptime(end_date, "%Y-%m-%d").date()

        cursor.execute(
            "SELECT release_date FROM movie WHERE movie_name=%s", (movie_name,))

        release_date = cursor.fetchone()[0]

        if start_obj <= today or start_obj <= release_date:

            flash(
                "Start Date must be greater than today's date and movie release date", "error")

            return render_template('schedule_movie.html', movies=movies, theaters=theaters, name=session['name'])

        if end_obj <= today or end_obj <= start_obj:

            flash("End Date must be greater than today's date and start date", "error")

            return render_template('schedule_movie.html', movies=movies, theaters=theaters, name=session['name'])

        days_diff = (end_obj - start_obj).days

        if days_diff < 10 or days_diff > 30:

            flash("Duration must be minimum 10 days and maximum 30 days", "error")

            return render_template('schedule_movie.html', movies=movies, theaters=theaters, name=session['name'])

        cursor.execute("""

            SELECT * FROM schedule

            WHERE movie_name=%s AND theater_name=%s AND start_date=%s

        """, (movie_name, theater_name, start_date))

        duplicate = cursor.fetchone()

        if duplicate:

            flash("This schedule already exists.", "error")

            return render_template('schedule_movie.html', movies=movies, theaters=theaters, name=session['name'])

        cursor.execute("""

            INSERT INTO schedule (theater_name, movie_name, start_date, end_date)

            VALUES (%s, %s, %s, %s)

        """, (theater_name, movie_name, start_date, end_date))

        db.commit()

        flash("Movie scheduled successfully!", "success")

        return render_template('schedule_movie.html', movies=movies, theaters=theaters, name=session['name'])

    return render_template('schedule_movie.html', movies=movies, theaters=theaters, name=session['name'], today=today.strftime("%Y-%m-%d"))


@app.route('/delete', methods=['GET', 'POST'])
def delete_schedule():

    if session.get('role') != 'tech_admin':

        return redirect('/')

    cursor = db.cursor()

    cursor.execute("SELECT movie_name FROM movie")

    movies = cursor.fetchall()

    cursor.execute("SELECT theater_name FROM theater")

    theaters = cursor.fetchall()

    if request.method == 'POST':

        movie_name = request.form['movie_name']

        theater_name = request.form['theater_name']

        start_date = request.form['start_date']

        if movie_name == "" or theater_name == "" or start_date == "":

            flash("No Data Available", "error")

            return render_template('delete_schedule.html', movies=movies, theaters=theaters, name=session['name'])

        cursor.execute("""

            SELECT schedule_id FROM schedule

            WHERE movie_name=%s AND theater_name=%s AND start_date=%s

            LIMIT 1

        """, (movie_name, theater_name, start_date))

        row = cursor.fetchone()

        if row:

            schedule_id = row[0]

            cursor.execute(

                "DELETE FROM schedule WHERE schedule_id=%s",

                (schedule_id,)

            )

            db.commit()

            flash("Schedule deleted successfully!", "success")

        else:

            flash("No matching schedule found.", "error")

        return redirect('/delete')

    return render_template('delete_schedule.html', movies=movies, theaters=theaters, name=session['name'])


@app.route('/view', methods=['GET', 'POST'])
def view_schedule():

    if 'email' not in session:

        return redirect('/')

    cursor = db.cursor()

    cursor.execute("SELECT movie_name FROM movie")

    movies = cursor.fetchall()

    cursor.execute("SELECT theater_name FROM theater")

    theaters = cursor.fetchall()

    schedules = []

    if request.method == 'POST':

        movie_name = request.form['movie_name']

        theater_name = request.form['theater_name']

        start_date = request.form['start_date']

        if movie_name == "" or theater_name == "":

            flash("No Data Available", "error")

            return render_template('view_schedule.html', movies=movies, theaters=theaters, schedules=schedules, name=session['name'])

        if start_date != "":

            cursor.execute("""

                SELECT movie_name, theater_name, start_date, end_date

                FROM schedule

                WHERE movie_name=%s AND theater_name=%s AND start_date=%s

            """, (movie_name, theater_name, start_date))

        else:

            cursor.execute("""

                SELECT movie_name, theater_name, start_date, end_date

                FROM schedule

                WHERE movie_name=%s AND theater_name=%s

            """, (movie_name, theater_name))

        schedules = cursor.fetchall()

        if not schedules:

            flash("No schedules found.", "error")

    return render_template('view_schedule.html', movies=movies, theaters=theaters, schedules=schedules, name=session['name'])


@app.route('/viewcs', methods=['GET', 'POST'])
def view():

    if 'email' not in session:

        return redirect('/login')

    cursor = db.cursor()

    cursor.execute("""

        SELECT s.schedule_id, m.movie_name, t.theater_name, m.language, m.category,

        t.seat_capacity, t.price_per_ticket

        FROM schedule s

        JOIN movie m ON s.movie_name = m.movie_name

        JOIN theater t ON s.theater_name = t.theater_name

    """)

    movies = cursor.fetchall()

    if request.method == 'POST':

        movie_id = request.form.get('movie_id')

        date = request.form.get('date')

        time = request.form.get('time')

        tickets = request.form.get('tickets')

        if not movie_id or not date or not time or not tickets:

            flash("All fields are mandatory")

            return redirect('/viewcs')

        today = datetime.now().date()

        selected_date = datetime.strptime(date, "%Y-%m-%d").date()

        if selected_date <= today:

            flash("Date must be greater than today")

            return redirect('/viewcs')

        if selected_date > today + timedelta(days=3):

            flash("Booking allowed only within 3 days")

            return redirect('/viewcs')

        tickets = int(tickets)

        if tickets < 1 or tickets > 100:

            flash("Tickets must be between 1 and 100")

            return redirect('/viewcs')

        cursor.execute(
            "SELECT movie_name, theater_name FROM schedule WHERE schedule_id=%s", (movie_id,))

        data = cursor.fetchone()

        if data is None:

            flash("Invalid movie selected")

            return redirect('/viewcs')

        movie_name, theater_name = data

        valid_times = ["10AM to 1PM", "2PM to 5PM", "6PM to 9PM"]

        if time not in valid_times:

            flash("Invalid show time")

            return redirect('/viewcs')

        cursor.execute("""

            SELECT t.seat_capacity - COALESCE(SUM(b.no_of_tickets_required),0)

            FROM theater t

            LEFT JOIN booking b

            ON t.theater_name = b.theater_name AND b.movie_name=%s

            WHERE t.theater_name=%s

            GROUP BY t.seat_capacity

        """, (movie_name, theater_name))

        row = cursor.fetchone()

        if not row:

            flash("No seats data found")

            return redirect('/viewcs')

        available = row[0]

        if tickets > available:

            flash("Not enough seats available")

            return redirect('/viewcs')

        cursor.execute(
            "SELECT price_per_ticket FROM theater WHERE theater_name=%s", (theater_name,))

        price = cursor.fetchone()[0]

        total = tickets * price

        cursor.execute("""

            INSERT INTO booking (email_address, movie_name, theater_name, date_of_booking, time_of_booking, no_of_tickets_required, total_amount, status)

            VALUES (%s,%s,%s,%s,%s,%s,%s,'Booked')

        """, (session['email'], movie_name, theater_name, date, time, tickets, total))

        db.commit()

        flash("✅ Movie booked successfully")

        return redirect('/viewcs')

    return render_template('view-customer.html', movies=movies, name=session['name'])


@app.route('/cancel', methods=['GET', 'POST'])
def cancel():

    if 'email' not in session:

        return redirect('/login')

    cursor = db.cursor()

    if request.method == 'POST':

        booking_id = request.form.get('booking')

        if not booking_id:

            flash("Please select at least one of the bookings")

            return redirect('/cancel')

        cursor.execute("""

            SELECT * FROM booking

            WHERE booking_id = %s

            AND email_address = %s

            AND date_of_booking > CURDATE()

            AND status = 'Booked'

        """, (booking_id, session['email']))

        data = cursor.fetchone()

        if data is None:

            flash("Invalid booking or already cancelled")

            return redirect('/cancel')

        cursor.execute("""

            UPDATE booking

            SET status = 'Canceled'

            WHERE booking_id = %s

        """, (booking_id,))

        db.commit()

        flash("Booking cancelled successfully!")

        return redirect('/cancel')

    cursor.execute("""

        SELECT b.booking_id, b.movie_name, b.theater_name, m.language, m.category,

        t.price_per_ticket, b.date_of_booking, b.time_of_booking,

        b.no_of_tickets_required, b.total_amount

        FROM booking b

        JOIN movie m ON b.movie_name = m.movie_name

        JOIN theater t ON b.theater_name = t.theater_name

        WHERE b.email_address = %s

        AND b.date_of_booking > CURDATE()

        AND b.status = 'Booked'

        ORDER BY b.date_of_booking DESC

        LIMIT 5

    """, (session['email'],))

    bookings = cursor.fetchall()

    return render_template('cancel-customer.html', bookings=bookings,  name=session['name'])


@app.route('/history')
def history():

    if 'email' not in session:

        return redirect('/login')

    email = session['email']

    cursor = db.cursor()

    cursor.execute("""

        SELECT b.booking_id, b.movie_name, b.theater_name, m.language, m.category,

        (b.total_amount / NULLIF(b.no_of_tickets_required,0)) AS price,

        b.date_of_booking, b.time_of_booking,

        b.no_of_tickets_required, b.total_amount, b.status

        FROM booking b

        JOIN movie m ON b.movie_name = m.movie_name

        WHERE b.email_address = %s

        ORDER BY b.booking_id DESC

        LIMIT 10

    """, (email,))

    data = cursor.fetchall()

    return render_template('history-customer.html', data=data,  name=session['name'])
