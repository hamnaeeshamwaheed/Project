import mysql.connector,sys
import datetime
from mysql.connector import Error
from flask import Flask, request, jsonify, render_template,redirect,session,url_for
from random import randint

app = Flask(__name__)
app.secret_key = 'abc_123'

@app.route('/')
def renderLoginPage():
    return render_template('login.html')


"""@app.route('/login', methods = ['POST'])
def verifyAndRenderRespective():
	username = request.form['username']
	password = request.form['password']

	try:
		if username == 'cashier' and password == 'cashier123':

			res = runQuery('call delete_old()')
			return render_template('cashier.html')

		elif username == 'manager' and password == 'Password@123':

			res = runQuery('call delete_old()')
			return redirect('/manager')


		else:
			return render_template('loginfail.html')
	except Exception as e:
		print(e)
		return render_template('loginfail.html')
"""
@app.route('/login', methods=['POST'])
def verifyAndRenderRespective():
    username = request.form['username']
    password = request.form['password']

    try:
        if username == 'cashier' and password == 'cashier123':
            runQuery('call delete_old()')
            return render_template('cashier.html')

        elif username == 'manager' and password == 'Password@123':
            runQuery('call delete_old()')
            return redirect('/manager')

        else:
            # Check if user is in the database
            query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
            user = runQuery(query)

            if user:
                return render_template('cashier.html')  # All normal users go to cashier
            else:
                return render_template('loginfail.html')

    except Exception as e:
        print(e)
        return render_template('loginfail.html')






@app.route('/cashier', methods=['GET'])
def cashier():
    if 'username' not in session:
        return redirect(url_for('renderLoginPage'))  # change this to your actual login page route name
    return render_template('cashier.html', username=session['username'])


@app.route('/signup', methods=['POST'])
def signup():
    try:
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        # Check if username already exists
        check = runQuery("SELECT * FROM users WHERE username = %s", (username,))
        if check:
            return jsonify({"success": False, "message": "Username already exists."})

        # Insert new user
        runQuery(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, password)
        )

        return jsonify({"success": True, "message": "Signup successful!"})

    except Exception as e:
        return jsonify({"success": False, "message": f"Error: {str(e)}"})


# Routes for cashier
@app.route('/cashierPage', methods=['GET'])
def cashierPage():
    return render_template('cashier.html')

@app.route('/getMoviesShowingOnDate', methods = ['POST'])
def moviesOnDate():
	date = request.form['date']

	res = runQuery("SELECT DISTINCT movie_id,movie_name,type FROM movies NATURAL JOIN shows WHERE Date = '"+date+"'")

	if res == []:
		return '<h4>No Movies Showing</h4>'
	else:
		return render_template('movies.html',movies = res)


@app.route('/getTimings', methods = ['POST'])
def timingsForMovie():
	date = request.form['date']
	movieID = request.form['movieID']
	movieType = request.form['type']

	res = runQuery("SELECT time FROM shows WHERE Date='"+date+"' and movie_id = "+movieID+" and type ='"+movieType+"'")
	
	list = []

	for i in res:
		list.append( (i[0], int(i[0]/100), i[0]%100 if i[0]%100 != 0 else '00' ) )

	return render_template('timings.html',timings = list) 


@app.route('/getShowID', methods = ['POST'])
def getShowID():
	date = request.form['date']
	movieID = request.form['movieID']
	movieType = request.form['type']
	time = request.form['time']

	res = runQuery("SELECT show_id FROM shows WHERE Date='"+date+"' and movie_id = "+movieID+" and type ='"+movieType+"' and time = "+time)
	return jsonify({"showID" : res[0][0]})


@app.route('/getAvailableSeats', methods = ['POST'])
def getSeating():
	showID = request.form['showID']

	res = runQuery("SELECT class,no_of_seats FROM shows NATURAL JOIN halls WHERE show_id = "+showID)

	totalGold = 0
	totalStandard = 0

	for i in res:
		if i[0] == 'gold':
			totalGold = i[1]
		if i[0] == 'standard':
			totalStandard = i[1]

	res = runQuery("SELECT seat_no FROM booked_tickets WHERE show_id = "+showID)

	goldSeats = []
	standardSeats = []

	for i in range(1, totalGold + 1):
		goldSeats.append([i,''])

	for i in range(1, totalStandard + 1):
		standardSeats.append([i,''])

	for i in res:
		if i[0] > 1000:
			goldSeats[ i[0] % 1000 - 1 ][1] = 'disabled'
		else:
			standardSeats[ i[0] - 1 ][1] = 'disabled'

	return render_template('seating.html', goldSeats = goldSeats, standardSeats = standardSeats)


@app.route('/getPrice', methods = ['POST'])
def getPriceForClass():
	showID = request.form['showID']
	seatClass = request.form['seatClass']

	res = runQuery("INSERT INTO halls VALUES(-1,'-1',-1)");

	res = runQuery("DELETE FROM halls WHERE hall_id = -1")

	res = runQuery("SELECT price FROM shows NATURAL JOIN price_listing WHERE show_id = "+showID)

	if res == []:
		return '<h5>Prices Have Not Been Assigned To This Show, Please Try Again Later!</h5>'

	price = int(res[0][0])
	if seatClass == 'gold':
		price = price * 1.5

	return '<h5>Ticket Price: $ '+str(price)+'</h5>\
	<button onclick="confirmBooking()" class="btn-warning">Confirm Booking</button>'


"""@app.route('/insertBooking', methods = ['POST'])
def createBooking():
	showID = request.form['showID']
	seatNo = request.form['seatNo']
	seatClass = request.form['seatClass']

	if seatClass == 'gold':
		seatNo = int(seatNo) + 1000

	ticketNo = 0
	res = None

	while res != []:
		ticketNo = randint(0, 2147483646)
		res = runQuery("SELECT ticket_no FROM booked_tickets WHERE ticket_no = "+str(ticketNo))
	
	res = runQuery("INSERT INTO booked_tickets VALUES("+str(ticketNo)+","+showID+","+str(seatNo)+")")

	if res == []:
		return '<h5>Ticket Has Been Booked Successfully!</h5>\
		<h6>Ticket Number: '+str(ticketNo)+'</h6>'
	
"""


@app.route('/insertBooking', methods=['POST'])
def createBooking():
    try:
        showID = request.form['showID']
        seatNo = request.form['seatNo']
        seatClass = request.form['seatClass']
        customerName = request.form['customerName']  # MATCH form input "name"
        customerEmail = request.form['customerEmail']
        customerPhone = request.form['customerPhone']

        # Adjust seat number if it's gold class
        if seatClass == 'gold':
            seatNo = int(seatNo) + 1000

        ticketNo = randint(0, 2147483646)
        while runQuery(f"SELECT ticket_no FROM booked_tickets WHERE ticket_no = {ticketNo}"):
            ticketNo = randint(0, 2147483646)

        # Insert into booked_tickets
        runQuery(f"""
            INSERT INTO booked_tickets (ticket_no, show_id, seat_no)
            VALUES ({ticketNo}, {showID}, {seatNo})
        """)

        # Insert into customers
        runQuery(f"""
            INSERT INTO customers (ticket_no, name, email, phone)
            VALUES ({ticketNo}, '{customerName}', '{customerEmail}', '{customerPhone}')
        """)

        return f'''
            <h5 style="color: green;">✅ Ticket Booked Successfully!</h5>
            <h6>🎟️ Ticket Number: <strong>{ticketNo}</strong></h6>
        '''
    
    except Exception as e:
        return f"<p style='color:red;'>❌ Error: {str(e)}</p>"



# Routes for manager
@app.route('/getShowsShowingOnDate', methods = ['POST'])
def getShowsOnDate():
	date = request.form['date']

	res = runQuery("SELECT show_id,movie_name,type,time FROM shows NATURAL JOIN movies WHERE Date = '"+date+"'")
	
	if res == []:
		return '<h4>No Shows Showing</h4>'
	else:
		shows = []
		for i in res:
			x = i[3] % 100
			if i[3] % 100 == 0:
				x = '00'
			shows.append([ i[0], i[1], i[2], int(i[3] / 100), x ])

		return render_template('shows.html', shows = shows)

"""@app.route('/manager' , methods=['GET', 'POST'])
def manager_dashboard():
    query = 
        SELECT c.name, c.email, c.phone, b.ticket_no, b.show_id, b.seat_no
        FROM booked_tickets b
        JOIN customers c ON b.ticket_no = c.ticket_no
    
    rows = runQuery(query)
    print("---- BOOKINGS FROM DATABASE ----")

    print("Bookings:", rows)
    return render_template("manager.html", bookings=rows)

"""

@app.route('/manager', methods=['GET', 'POST'])
def manager_dashboard():
    if request.method == 'POST':
        manager_email = request.form['manager_email']
    else:
        manager_email = 'manager@theater.com'  # default or handle error

    query = """
        SELECT c.name, c.email, c.phone, b.ticket_no, b.show_id, b.seat_no
        FROM booked_tickets b
        JOIN customers c ON b.ticket_no = c.ticket_no
    """
    rows = runQuery(query)

    return render_template("manager.html", bookings=rows, manager_email=manager_email)


@app.route('/getBookedWithShowID', methods = ['POST'])
def getBookedTickets():
	showID = request.form['showID']

	res = runQuery("SELECT ticket_no,seat_no FROM booked_tickets WHERE show_id = "+showID+" order by seat_no")

	if res == []:
		return '<h5>No Bookings!!</h5>'

	tickets = []
	for i in res:
		if i[1] > 1000:
			tickets.append([i[0], i[1] - 1000, 'Gold'])
		else:
			tickets.append([i[0], i[1], 'Standard'])

	return render_template('bookedtickets.html', tickets = tickets)


@app.route('/fetchMovieInsertForm', methods = ['GET'])
def getMovieForm():
	return render_template('movieform.html')

@app.route('/insertMovie', methods = ['POST'])
def insertMovie():
	movieName = request.form['movieName']
	movieLen = request.form['movieLen']
	movieLang = request.form['movieLang']
	types = request.form['types']
	startShowing = request.form['startShowing']
	endShowing = request.form['endShowing']

	# Check if same movie already exists
	res = runQuery('SELECT * FROM movies')
	for i in res:
		if i[1] == movieName and i[2] == int(movieLen) and i[3] == movieLang \
		 and i[4].strftime('%Y/%m/%d') == startShowing and i[5].strftime('%Y/%m/%d') == endShowing:
			return '<h5>The Same Movie Already Exists</h5>'

	# Generate unique movieID
	movieID = 0
	res = None
	while res != []:
		movieID = randint(0, 2147483646)
		res = runQuery("SELECT movie_id FROM movies WHERE movie_id = "+str(movieID))

	# Insert into movies table
	res = runQuery("INSERT INTO movies VALUES("+str(movieID)+",'"+movieName+"',"+movieLen+\
		",'"+movieLang+"','"+startShowing+"','"+endShowing+"')")

	if res is None:
		print("Movie inserted.")
		subTypes = types.split(' ')
		print("SubTypes received:", subTypes)

		# Ensure there are 3 values
		while len(subTypes) < 3:
			subTypes.append('NUL')

		# Insert into types table
		res = runQuery("INSERT INTO types VALUES("+str(movieID)+",'"+subTypes[0]+"','"+subTypes[1]+"','"+subTypes[2]+"')")

		if res is None:
			return '<h5>Movie Added Successfully!</h5>\
			<h6>Movie ID: '+str(movieID)+'</h6>'
		else:
			print("Error while inserting into types:", res)
	else:
		print("Error while inserting into movies:", res)

	return '<h5>Something went wrong</h5>'


"""
@app.route('/insertMovie', methods = ['POST'])
def insertMovie():
	movieName = request.form['movieName']
	movieLen = request.form['movieLen']
	movieLang = request.form['movieLang']
	types = request.form['types']
	startShowing = request.form['startShowing']
	endShowing = request.form['endShowing']

	res = runQuery('SELECT * FROM movies')

	for i in res:
		if i[1] == movieName and i[2] == int(movieLen) and i[3] == movieLang \
		 and i[4].strftime('%Y/%m/%d') == startShowing and i[5].strftime('%Y/%m/%d') == endShowing:
			return '<h5>The Same Movie Already Exists</h5>'

	movieID = 0
	res = None

	while res != []:
		movieID = randint(0, 2147483646)
		res = runQuery("SELECT movie_id FROM movies WHERE movie_id = "+str(movieID))
	
	res = runQuery("INSERT INTO movies VALUES("+str(movieID)+",'"+movieName+"',"+movieLen+\
		",'"+movieLang+"','"+startShowing+"','"+endShowing+"')")

	if res == []:
		print("Was able to add movie")
		subTypes = types.split(' ')
		print("SubTypes received:", subTypes)

		while len(subTypes) < 3:
			subTypes.append('NUL')

		res = runQuery("INSERT INTO types VALUES("+str(movieID)+",'"+subTypes[0]+"','"+subTypes[1]+"','"+subTypes[2]+"')")

		if res == []:
			return '<h5>Movie Added Successfully!</h5>\
			<h6>Movie ID: '+str(movieID)+'</h6>'
		else:
			print(res)
	else:
		print(res)

	return '<h5>something went wrong</h5>'

from flask import flash, redirect, url_for

@app.route('/insertMovie', methods=['GET','POST'])
def insert_movie():
    try:
        movie_name = request.form['movie_name']
        movie_description = request.form['movie_description']
        genre = request.form['genre']
        duration = request.form['duration']

        cursor = conn.cursor()
        cursor.execute("INSERT INTO movies (movie_name, movie_description, genre, duration) VALUES (%s, %s, %s, %s)",
                       (movie_name, movie_description, genre, duration))
        conn.commit()

        flash('Movie inserted successfully!', 'success')
        return redirect(url_for('manager_dashboard'))  # Or wherever you want to go next

    except Exception as e:
        flash('Something went wrong while inserting the movie.', 'danger')
        return redirect(url_for('manager_dashboard'))  # Still redirect to keep UI clean
"""

"""@app.route('/getValidMovies', methods = ['POST'])
def validMovies():
	showDate = request.form['showDate']

	res = runQuery("SELECT movie_id,movie_name,length,language FROM movies WHERE show_start <= '"+showDate+\
		"' and show_end >= '"+showDate+"'")

	if res == []:
		return '<h5>No Movies Available for Showing On Selected Date</h5>'

	movies = []

	for i in res:
		subTypes = runQuery("SELECT * FROM types WHERE movie_id = "+str(i[0]) )

		t = subTypes[0][1]

		if subTypes[0][2] != 'NUL':
			t = t + ' ' + subTypes[0][2]
		if subTypes[0][3] != 'NUL':
			t = t + ' ' + subTypes[0][3]

		movies.append( (i[0],i[1],t,i[2],i[3]) )

	return render_template('validmovies.html', movies = movies)

"""
@app.route('/getValidMovies', methods=['POST'])
def validMovies():
    showDate = request.form['showDate']

    res = runQuery("SELECT movie_id, movie_name, length, language FROM movies WHERE show_start <= '"+showDate+\
        "' and show_end >= '"+showDate+"'")

    if not res:
        return '<h5>No Movies Available for Showing On Selected Date</h5>'

    movies = []

    for i in res:
        subTypes = runQuery("SELECT * FROM types WHERE movie_id = " + str(i[0]))

        # Safely handle empty subTypes
        if subTypes and len(subTypes[0]) >= 4:
            t = subTypes[0][1]

            if subTypes[0][2] != 'NUL':
                t += ' ' + subTypes[0][2]
            if subTypes[0][3] != 'NUL':
                t += ' ' + subTypes[0][3]
       

        movies.append((i[0], i[1], t, i[2], i[3]))

    return render_template('validmovies.html', movies=movies)

@app.route('/getHallsAvailable', methods = ['POST'])
def getHalls():
	movieID = request.form['movieID']
	showDate = request.form['showDate']
	showTime = request.form['showTime']

	res = runQuery("SELECT length FROM movies WHERE movie_id = "+movieID)

	movieLen = res[0][0]

	showTime = int(showTime)

	showTime = int(showTime / 100)*60 + (showTime % 100)

	endTime = showTime + movieLen 

	res = runQuery("SELECT hall_id, length, time FROM shows NATURAL JOIN movies WHERE Date = '"+showDate+"'")

	unavailableHalls = set()

	for i in res:

		x = int(i[2] / 100)*60 + (i[2] % 100)

		y = x + i[1]

		if x >= showTime and x <= endTime:
			unavailableHalls = unavailableHalls.union({i[0]})

		if y >= showTime and y <= endTime:
			unavailableHalls = unavailableHalls.union({i[0]})

	res = runQuery("SELECT DISTINCT hall_id FROM halls")

	availableHalls = set()

	for i in res:

		availableHalls = availableHalls.union({i[0]})

	availableHalls = availableHalls.difference(unavailableHalls)

	if availableHalls == set():

		return '<h5>No Halls Available On Given Date And Time</h5>'

	return render_template('availablehalls.html', halls = availableHalls)

from flask import request
from random import randint

@app.route('/insertShow', methods=['POST'])
def insertShow():
    try:
        print("🔵 insertShow called")

        # Get form data
        hallID = request.form.get('hallID')
        movieID = request.form.get('movieID')
        movieType = request.form.get('movieType')
        showDate = request.form.get('showDate')
        showTime = request.form.get('showTime')

        print(f"📥 Form data received:\n  hallID: {hallID}\n  movieID: {movieID}\n  movieType: {movieType}\n  showDate: {showDate}\n  showTime: {showTime}")

        # Validate required fields
        if not all([hallID, movieID, movieType, showDate, showTime]):
            print("🔴 One or more fields are missing!")
            return '<h5>Missing form data!</h5>', 400

        # Generate unique show ID
        showID = 0
        res = [1]  # Dummy to enter loop
        while res != []:
            showID = randint(0, 2147483646)
            res = runQuery("SELECT show_id FROM shows WHERE show_id = %s", (showID,))
        print(f"✅ Generated unique showID: {showID}")

        # Insert query
        query = '''
        INSERT INTO shows (show_id, movie_id, hall_id, type, time, date)
        VALUES (%s, %s, %s, %s, %s, %s)
        '''
        params = (showID, movieID, hallID, movieType, showTime, showDate)
        print(f"🟡 Executing INSERT with params: {params}")

        res = runQuery(query, params)

        if res is None:  # ✅ success
            print("✅ Show inserted successfully!")
            return f'''
            <h5>Show Scheduled Successfully</h5>
            <h6>Show ID: {showID}</h6>
            '''
        else:
            print("❌ Insert error from runQuery:", res)
            return '<h5>Something Went Wrong During Insert!</h5>', 500

    except Exception as e:
        print("🔥 EXCEPTION in /insertShow route:", str(e))
        return f'<h5>Server Error! {str(e)}</h5>', 500

"""
from flask import request
from random import randint

@app.route('/insertShow', methods=['POST'])
def insertShow():
    try:
        print("🔵 insertShow called")

        # Get form data
        hallID = request.form.get('hallID')
        movieID = request.form.get('movieID')
        movieType = request.form.get('movieType')
        showDate = request.form.get('showDate')
        showTime = request.form.get('showTime')

        print(f"📥 Form data received:\n  hallID: {hallID}\n  movieID: {movieID}\n  movieType: {movieType}\n  showDate: {showDate}\n  showTime: {showTime}")

        # Validate required fields
        if not all([hallID, movieID, movieType, showDate, showTime]):
            print("🔴 One or more fields are missing!")
            return '<h5>Missing form data!</h5>', 400

        # Generate unique show ID
        showID = 0
        res = [1]  # Dummy value to enter loop
        while res != []:
            showID = randint(0, 2147483646)
            res = runQuery("SELECT show_id FROM shows WHERE show_id = %s", (showID,))
        print(f"✅ Generated unique showID: {showID}")

        # Insert show into database
        query = '''
        INSERT INTO shows (show_id, movie_id, hall_id, type, time, date)
        VALUES (%s, %s, %s, %s, %s, %s)
        '''
        params = (showID, movieID, hallID, movieType, showTime, showDate)
        print(f"🟡 Executing INSERT with params: {params}")

        res = runQuery(query, params)

        if res == True:
            print("✅ Show inserted successfully!")
            return f'''
            <h5>Show Scheduled Successfully</h5>
            <h6>Show ID: {showID}</h6>
            '''
        else:
            print("❌ Insert error from runQuery:", res)
            return '<h5>Something Went Wrong During Insert!</h5>', 500

    except Exception as e:
        print("🔥 EXCEPTION in /insertShow route:", str(e))
        return f'<h5>Server Error! {str(e)}</h5>', 500



@app.route('/insertShow', methods=['POST'])
def insertShow():
    try:
        # Get form data
        hallID = request.form['hallID']
        movieID = request.form['movieID']
        movieType = request.form['movieType']
        showDate = request.form['showDate']
        showTime = request.form['showTime']

        # Debug print
        print("Received data:", hallID, movieID, movieType, showDate, showTime)

        # Generate a unique show ID
        showID = 0
        res = [1]  # Force entry into the loop
        while res != []:
            showID = randint(0, 2147483646)
            res = runQuery("SELECT show_id FROM shows WHERE show_id = %s", (showID,))

        # Insert into database (REMOVED deleted_at)
        query = '''
        INSERT INTO shows (show_id, movie_id, hall_id, type, time, date)
        VALUES (%s, %s, %s, %s, %s, %s)
        '''
        params = (showID, movieID, hallID, movieType, showTime, showDate)
        print("Running insert with:", params)

        res = runQuery(query, params)

        # If insert successful, runQuery returns empty list
        if res == []:
            return f'''
            <h5>Show Scheduled Successfully</h5>
            <h6>Show ID: {showID}</h6>
            '''
        else:
            print("Insert error returned from runQuery:", res)
            return '<h5>Something Went Wrong While Inserting!</h5>'
    
    except Exception as e:
        print("Exception during insertShow:", str(e))
        return '<h5>Server Error! Please Check Console</h5>', 500



@app.route('/insertShow', methods = ['POST'])
def insertShow():
	hallID = request.form['hallID']
	movieID = request.form['movieID']
	movieType = request.form['movieType']
	showDate = request.form['showDate']
	showTime = request.form['showTime']

	showID = 0
	res = None

	while res != []:
		showID = randint(0, 2147483646)
		res = runQuery("SELECT show_id FROM shows WHERE show_id = "+str(showID))
	
	res = runQuery("INSERT INTO shows VALUES("+str(showID)+","+movieID+","+hallID+\
		",'"+movieType+"',"+showTime+",'"+showDate+"',NULL)")

	print(res)

	if res == []:
		return '<h5>Show Scheduled Successfully</h5>\
		<h6>Show ID: '+str(showID)+'</h6>'

	else:
		print(res)
	return '<h5>Something Went Wrong!!</h5>'


@app.route('/insertShow', methods=['POST'])
def insertShow():
    hallID = request.form['hallID']
    movieID = request.form['movieID']
    movieType = request.form['movieType']
    showDate = request.form['showDate']
    showTime = request.form['showTime']

    showID = 0
    res = [1]  # start with something non-empty to enter the loop

    while res != []:
        showID = randint(0, 2147483646)
        res = runQuery("SELECT show_id FROM shows WHERE show_id = %s", (showID,))

    query = '''
    INSERT INTO shows (show_id, movie_id, hall_id, type, time, date, deleted_at)
    VALUES (%s, %s, %s, %s, %s, %s, NULL)
    '''
    params = (showID, movieID, hallID, movieType, showTime, showDate)
    res = runQuery(query, params)

    if res == []:
        return f'''
        <h5>Show Scheduled Successfully</h5>
        <h6>Show ID: {showID}</h6>
        '''
    else:
        print("Insert error:", res)
        return '<h5>Something Went Wrong!!</h5>'
"""


@app.route('/getPriceList', methods = ['GET'])
def priceList():
	res = runQuery("SELECT * FROM price_listing ORDER BY type")

	sortedDays = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']

	res = sorted( res, key = lambda x : sortedDays.index(x[2]) )
	return render_template('currentprices.html', prices = res)

@app.route('/setNewPrice', methods = ['POST'])
def setPrice():
	priceID = request.form['priceID']
	newPrice = request.form['newPrice']

	res = runQuery("UPDATE price_listing SET price = %s WHERE price_id = %s", (newPrice, priceID))

	if res is None:
		return '<h5>Price Updated Successfully</h5>\
			<h6>Standard: $ '+newPrice+'</h6>\
			<h6>Gold: $ '+str( int(int(newPrice) * 1.5) )+'</h6>'
	else:
		print("Update failed. runQuery returned:", res)
		return '<h5>Something Went Wrong!!</h5>'


"""@app.route('/setNewPrice', methods = ['POST'])
def setPrice():
	priceID = request.form['priceID']
	newPrice = request.form['newPrice']

	res = runQuery("UPDATE price_listing SET price = "+str(newPrice)+" WHERE price_id = "+str(priceID))

	if res == []:
		return '<h5>Price Updated Successfully</h5>\
			<h6>Standard: $ '+newPrice+'</h6>\
			<h6>Gold: $ '+str( int(int(newPrice) * 1.5) )+'</h6>'

	else:
		print(res)
	return '<h5>Something Went Wrong!!</h5>'
"""
"""@app.route('/get_movie_dates')
def get_movie_dates():
    # Fetch all unique dates from your movies table
    res = runQuery("SELECT DISTINCT date FROM movies")
    dates = [row['date'].strftime('%Y-%m-%d') for row in res]  # convert to string
    return jsonify(dates)



def runQuery(query):
	try:
		db = mysql.connector.connect(
			host='localhost',
			database='dbtheatre_new',
			user='root',
			password='')

		if db.is_connected():
			print("Connected to MySQL, running query: ", query)
			cursor = db.cursor(buffered = True)
			cursor.execute(query)
			db.commit()
			res = None
			try:
				res = cursor.fetchall()
			except Exception as e:
				print("Query returned nothing, ", e)
				return []
			return res

	except Exception as e:
		print(e)
		return e

	finally:
		db.close()

	print("Couldn't connect to MySQL Database")
    #Couldn't connect to MySQL
	return None


if __name__ == "__main__":
    app.run(host='0.0.0.0',
port=5050)
def runQuery(query, params=None):
    try:
        db = mysql.connector.connect(
            host='localhost',
            database='dbtheatre_1',
            user='root',
            password=''
        )

        if db.is_connected():
            print("Connected to MySQL, running query: ", query)
            cursor = db.cursor(buffered=True)
            cursor.execute(query)
            db.commit()
            try:
                res = cursor.fetchall()
                return res
            except Exception as e:
                print("Query returned nothing: ", e)
                return []
    except Exception as e:
        print("Database error:", e)
        return []
    finally:
        try:
            db.close()
        except:
            pass"""


@app.route('/deleteBooking', methods=['POST'])
def delete_booking():
    data = request.get_json()
    ticket_no = data.get('ticket_no')

    if not ticket_no:
        return 'Ticket number missing', 400

    try:
        runQuery("DELETE FROM booked_tickets WHERE ticket_no = %s", (ticket_no,))
        return '', 200
    except Exception as e:
        print("Delete Error:", e)
        return 'Internal Server Error', 500




def runQuery(query, params=None):
    import mysql.connector
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # your MySQL password here
        database= 'dbtheater_1'
    )
    cursor = conn.cursor()

    if params:
        cursor.execute(query, params)
    else:
        cursor.execute(query)

    if query.strip().lower().startswith("select"):
        result = cursor.fetchall()
        conn.close()
        return result
    else:
        conn.commit()
        conn.close()

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8080, debug=True)
