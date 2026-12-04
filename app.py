from cs50 import SQL
from io import BytesIO
from PIL import Image
import io
import magic,secrets,random,re
from datetime import datetime
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask import Flask, send_file,jsonify, send_from_directory,flash, redirect, render_template, request, session,url_for
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from flask_socketio import SocketIO, join_room
from helpers import login_required, haversine

app = Flask(__name__)
socketio = SocketIO(app)

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

#  limit account creations to 5 per hour to prevent abuse
limiter = Limiter(key_func = get_remote_address, app = app)

# Limit file upload to 6 Megabytes

app.config['MAX_CONTENT_LENGTH'] =  6 * 1024 * 1024

# global variables
db = SQL("sqlite:///zulboni.db")

# assign id to different deleting actions   i.e. assgn id to deleting posts, removing user
# the id's are random  and have no meaning

POST_DIFF = "g5g5g59tr83pp"
APPLICANT_DIFF = "st53h592aa"

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.route("/")
@login_required
def index():
    posts = db.execute("""
    SELECT * FROM(
    SELECT *,
    6371.0 * 2.0 * ASIN(
    SQRT(
        POWER( SIN(RADIANS(latitude - ?) / 2.0), 2)
        +
       COS(RADIANS(?))
       * COS(RADIANS(latitude))
       * POWER( SIN(RADIANS(longitude - ?) / 2.0), 2)
    )
   ) AS distance
   FROM users
   JOIN posts
   ON posts.owner_url_token = users.url_token
   LEFT JOIN applications
   ON applications.post_token_key = posts.post_token
   AND applications.applicant_id = ? )
   WHERE distance < max_km
   AND applications_count < max_candidates
   ORDER BY timestamp DESC""", session["latitude"], session["latitude"], session["longitude"], session['user_id'])
   
  
    return render_template("index.html", posts = posts)

@app.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per hour")
def register():
    """Register user"""
    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")
        name =  request.form.get("name")
        surname =  request.form.get("surname")
        confirmation = request.form.get("confirmation")

        if not name:
            return render_template("register.html",messege = "Must provide name")
        if not surname:
             return render_template("register.html",messege = "Must provide surname", name = name)
        if not email:
            return render_template("register.html",messege = "Must provide email",name = name, surname = surname)
        # check lenght 
        if len(email) > 254:
            return render_template("register.html",messege = "Email exceeded maximum length",name = name, surname = surname)

        # use regex to check if it is an actual email
        email_regex = r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*$"
        
        if not re.fullmatch(email_regex, email):
            return render_template("register.html",messege = "Must provide valid email",name = name, surname = surname)
    
        if not password:
            return render_template("register.html",messege = "Must provide password", name = name, surname = surname, email = email)
        if len(password) < 8:
            return render_template("register.html",messege = "Password must atleast be 8 characters", name = name, surname = surname, email = email)

        if not confirmation:
            return render_template("register.html",messege = "Must 'confirm' password", name = name, surname = surname, email = email)
        # check if passwords match
        if password != confirmation:
             return render_template("register.html",messege = "Passwords do not match :(", name = name, surname = surname, email = email)
        
        # generate random UUID
        url_token = secrets.token_hex(16)
        # get tmp session
        saved_location = session.get('temp_location')
        if not saved_location:
            return render_template("register.html",messege = "Registration failed: Location access was not verified." , name = name, surname = surname, email = email)

        lat = saved_location['lat']
        lng = saved_location['lng']

        try:
            lat_float = float(lat)
            lng_float = float(lng)
        except ValueError:
            return  render_template("register.html", messege = "Invalid coordinates.")

        if not (-90.0 <= lat_float <= 90.0) or not (-180.0 <= lng_float <= 180.0):
           return render_template("register.html", messege = "Invalid coordinates.")
        
        if lat_float == 0.0 and lng_float == 0.0:
           return render_template("register.html", messege = "Invalid coordinates.")

        try:
            #db.execute("BEGIN TRANSACTION")
            db.execute("""INSERT INTO users 
            (name, surname, email, hash,url_token, latitude, longitude) 
            VALUES (?,?,?,?,?,?,?)""",
                    name.capitalize(), surname.capitalize(),email.lower(), generate_password_hash(password),url_token,lat_float,lng_float)
            #db.execute("COMMIT")

            session.pop('temp_location', None)
            return render_template("login.html")
        except ValueError:
            return render_template("register.html",messege = "Account already exists :(")
    else:
        return render_template("register.html")

# login
@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure email was submitted
        email = request.form.get("email")
        if not email:
            return render_template("login.html",messege = "Must provide email")

        # Ensure password was submitted
        elif not request.form.get("password"):
            return render_template("login.html",messege = "Must provide password", email = email)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE email = ?", request.form.get("email").lower()
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return render_template("login.html",messege = "invalid email and/or password", email = email)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]
        # remember the user url_token
        session["url_token"] = rows[0]["url_token"]

        #remember latitude and longitude

        session['latitude'] = rows[0]["latitude"]
        session['longitude'] = rows[0]["longitude"]

        # Redirect user to home page
        return redirect("/")
    else:
        return render_template("login.html")

# logout
@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")

@app.route("/profile")
@login_required
def profile():
    # retrieve user info from the database
    dict_user = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])
    dict_user = dict_user[0]
    return render_template("profile.html", dict = dict_user )

@app.route("/pic", methods = ["GET", "POST"])
@login_required
def pic():
    if request.method == "POST":

        if "img" not in request.files:
            # querry db
            dict_per = db.execute("""SELECT * FROM users 
            WHERE id = ?""", session["user_id"])
            dict_per = dict_per[0]
            return render_template("edit_profile.html", dict = dict_per, message3 = "No file part")

        img = request.files["img"]
        # only query if error occurs
        if not img:
            dict_per = db.execute("""SELECT * FROM users 
            WHERE id = ?""", session["user_id"])
            dict_per = dict_per[0]
            return render_template("edit_profile.html", dict = dict_per, message3 = "No selected file")
        # ensure file uploades is the correct file
        image_mimetypes = [ "image/jpeg","image/png", "image/gif", "image/webp", "image/avif",
        "image/svg+xml", "image/bmp","image/tiff","image/x-icon","image/heic"]

        if img.filename == "":
            dict_per = db.execute("""SELECT * FROM users 
            WHERE id = ?""", session["user_id"])
            dict_per = dict_per[0]
            return render_template("edit_profile.html", dict = dict_per, message3 = "No file selected")

        # read the contents of the file and return raw bytes
        blob_img = img.read()
        # striclty read the file to ensure it the correct ty
        mimetype = magic.from_buffer(blob_img, mime=True)
        if mimetype not in image_mimetypes:
            # file not supported
            dict_per = db.execute("""SELECT * FROM users 
            WHERE id = ?""", session["user_id"])
            dict_per = dict_per[0]
            return  render_template("edit_profile.html", dict = dict_per  ,message3 = "File not supported")
       # resize the image
        try:
           img = Image.open(io.BytesIO(blob_img))
            # read and decode pixel data
           img.load()
           # check image mode 
           if img.mode not in ("RGB", "RGBA"):
              img = img.convert("RGB")

            # resize img to 256 * 256
           img_r = img.resize((256,256))
           # borrow memory from RAM to save img
           img_byte_arr = io.BytesIO()

            # save img
           img_r.save(img_byte_arr, format = "PNG")

            # retrieve raw byte for storage in DB
           blob_img_output = img_byte_arr.getvalue()
           mimetype = "image/png"

        except Exception as e:
            dict_per = db.execute("""SELECT * FROM users 
            WHERE id = ?""", session["user_id"])
            dict_per = dict_per[0]
            return render_template("edit_profile.html", dict = dict_per, message3 = "error processing image")

        rows = db.execute("SELECT * FROM imgs WHERE user_url_token = ?", session["url_token"])
    # if exist update
        if rows:
               #db.execute("BEGIN TRANSACTION")
               db.execute("""UPDATE imgs 
               SET img = ?, mimetype = ? 
               WHERE user_url_token = ?""", blob_img_output,mimetype, session["url_token"])
              # db.execute("COMMIT")
    # else insert
        else:
            #db.execute("BEGIN TRANSACTION")
            db.execute("""INSERT INTO imgs 
            (user_url_token,img,mimetype) 
            VALUES (?,?,?) """, session["url_token"], blob_img_output, mimetype)
            #db.execute("COMMIT")
    return redirect("/profile")


 # retrieve imgs from the database
@app.route("/get_img/<url_token>")
@login_required
def img_re(url_token):

    rows = db.execute("SELECT img,mimetype FROM imgs WHERE user_url_token = ?", url_token)

    if not rows:
        # show default img
        return send_from_directory('static', 'img.png')

    blob_data = rows[0]["img"]
    mimetype = rows[0]["mimetype"]
    return send_file(
        BytesIO(blob_data),
        mimetype = mimetype)

@app.route("/pr2/<url_token>")
@login_required
def pr2(url_token):
    person = db.execute("SELECT * FROM users WHERE url_token = ?", url_token)
    if not person:
        return redirect("/")

    if person:
        return render_template("profile_2.html", person = person)

@app.route("/search", methods = ["GET", "POST"])
@login_required
def search():
    if request.method == "POST":
        #users
        search = request.form.get("search")
        if search:
            #people query
            dict_people = db.execute("""SELECT * 
            FROM users 
            WHERE name LIKE ? 
            OR surname LIKE ? 
            OR skills LIKE ?
            OR bio LIKE ?

            ""","%" + search + "%","%" + search + "%","%" + search + "%","%" + search + "%" )

            for person in dict_people:
               
                person_lat = float(person["latitude"])
                person_long = float(person["longitude"])

                # person distance in km relative to the person serching
                distance = haversine(session["latitude"], session['longitude'] , person_lat, person_long)
                person["distance"] = round(distance, 1)

            # return "posted" jobs query

            dict_jobs = db.execute("""SELECT * FROM posts 
            JOIN users
            ON posts.owner_url_token = users.url_token 
            LEFT JOIN applications
            ON applications.post_token_key = posts.post_token
            AND applications.applicant_id = ?  
            WHERE applications_count < max_candidates
            AND ( posts.content LIKE ? OR posts.title LIKE ?)

            ORDER BY posts.timestamp DESC""", 
            session["user_id"], "%" + search + "%", "%" + search + "%")

            # sort people by distance 
            dict_people = sorted(dict_people, key = lambda person:person["distance"])

            s_type = request.form.get("type", "all")

            # filtering search
            if s_type == 'people':
                results = dict_people 

            elif s_type == 'jobs':
                results = dict_jobs
            else:
                # combine results
                all_items = dict_jobs +  dict_people
                # shuffle 
                random.shuffle(all_items)
                results = all_items
            # ensure results exist else return message   
            if (results):
                return render_template("search.html", people = results, query = search)
            else:
                return render_template("search.html", query = search, message = "No results found")

    return render_template("/search.html", message  = "Search Something")

# open connection for logged in user   
@socketio.on("connect")
def on_connect():
    if session.get("url_token"):
        join_room(session["url_token"])

# UUID (UNIVERSAL UNIQUE ID)
# 32 random hexedecimal charcters- they are unpredictable hence we use them rather than ID i.e. this is done to increase security
@app.route("/send/<url_token>", methods=["GET", "POST"])
@login_required
def send(url_token):

    receiver_data = db.execute("SELECT id, name, surname FROM users WHERE url_token = ?", url_token)
    if not receiver_data:
        return redirect("/")
    rec_numeric_id = receiver_data[0]["id"]
    receiver = receiver_data[0]

    if request.method == "POST":
        message = (request.form.get("message") or "").strip()
        time_stamp = None


        if message:
            time_stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # tobe changed
           # db.execute("BEGIN TRANSACTION")
            db.execute(
                """INSERT INTO messages 
                (content, timestamp, sender_id, recipient_url_token) 
                VALUES (?,?,?,?)""",
                message, time_stamp, session["user_id"], url_token )
            socketio.emit(
               "new_message",
                {
                   "text": message,
                   "timestamp": time_stamp,
                   "sender_token": session["url_token"],
                },
                to=url_token,
                )
           # db.execute("COMMIT")
           # show message rather than redirecting
            if request.headers.get("X-Requested-With") == "fetch":
               return {"ok": bool(message), "timestamp": time_stamp}
        return redirect(url_for("send", url_token = url_token))


    my_token = session['url_token']

    chat_history = db.execute(
        """
        SELECT content, timestamp, sender_id
        FROM messages
        WHERE (sender_id = ? AND recipient_url_token = ?)
        OR (sender_id = ? AND recipient_url_token = ?)
        ORDER BY timestamp ASC 
        """, session["user_id"], url_token, rec_numeric_id,my_token
    )
    receiver = db.execute("SELECT name, surname FROM users WHERE url_token = ?", url_token)

    return render_template("messages.html", chat_history=chat_history, rec_id=url_token, reciever = receiver)

@app.route("/receive")
def receive():

    url_token = session["url_token"] 

    mess = db.execute(
        """
        SELECT content, timestamp, sender_id
        FROM messages
        WHERE recipient_url_token = ?
        ORDER BY timestamp DESC
        """,url_token
    )

    if mess:
        return render_template("messages.html", content = mess)
    else:
        return render_template("messages.html", content = "None" )

# post
# post jobs public.. and show them in the index page where other users can see
@app.route("/post", methods = ["GET","POST"])
@login_required
def post():
    if request.method == 'POST':
        # get content from the form
        content = request.form.get("content_value")
        title  = request.form.get("title")
        max_candidates = request.form.get("max_applicants")
        max_km = request.form.get("max_km")

    # check if title valid
        if not title or title.strip() == "":
            return render_template("post.html", messege = "Missing  Title")

        # esure content exist and is not empty spaces
        tmp_strip = content.strip()
        if tmp_strip == "":
            return render_template("post.html", messege = "Write something")

        if len(tmp_strip) > 1000:
            return render_template("post.html", messege = "Could not post, content exceeded limit")

        # number of candidates allowed
        # if no input set dafault else if > 30 set to default
        if not max_candidates:
            max_candidates = 15

        # ensure max_cand is a integer
        try:
            max_candidates = int(max_candidates)
        except ValueError:
                return render_template("post.html", messege = " n must be an Integer")
        
        if max_candidates > 30 or max_candidates < 1:
            max_candidates = 15

        # people within km
        # if no input or km < 1 or km > 30 set to default 
        if not max_km:
            max_km = 5
        try:
            max_km = int(max_km)
        except ValueError:
            return render_template("post.html", messege = " x KM must be an Integer")

        if max_km < 1 or max_km > 30:
            max_km = 5

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        post_token = secrets.token_hex(16)
           # insert content in the db
           # db.execute("BEGIN TRANSACTION")
        db.execute("""
            INSERT INTO posts 
            (title,content,owner_url_token,timestamp, max_km, max_candidates, post_token) 
            VALUES (?, ?, ?, ?, ?, ?, ?)""", title.upper(), content.capitalize(), session["url_token"], timestamp, max_km, max_candidates, post_token)
           # db.execute("COMMIT")
        return redirect("/")


    return render_template("post.html")


# chats
# this shows history of people that were contacted
@app.route("/chats")
@login_required

def chats():
# get recipient url_token
    url_token = session['url_token']
# should show show people name, surname pic maybe
    people = db.execute("""
    SELECT users.id,name,surname,url_token,
    MAX(timestamp) AS latest_message_timestamp
    FROM messages
    JOIN users 
        ON (sender_id = ? AND recipient_url_token = url_token)
        OR (recipient_url_token = ? AND sender_id = users.id)
    GROUP BY users.id, name, surname, url_token
    ORDER BY latest_message_timestamp DESC""", session["user_id"], url_token)

    return render_template("chats.html", people = people)
    
# goal to configure profile uix such that we define who gets to see what
@app.route("/profile_red/<url_token>")

def profile_red(url_token):
    # if id  session == id then that means its the same person, hence show them profile with control
    if session["url_token"] == url_token:
        return redirect("/profile")
        #if id != show the person profile but with less control i.e.
    else:
        return redirect(url_for("pr2", url_token = url_token))

#location
@app.route('/location', methods=['POST'])
def save_location():
    data = request.get_json()
    
    # Extract coordinates from the incoming JavaScript JSON payload
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    
    if not latitude or not longitude:
        return jsonify({"error": "Invalid coordinates provided"}), 400
        
    # Store coordinates temporarily in Flask's session object
    session['temp_location'] = {
        'lat': latitude,
        'lng': longitude
    }
    
   # Return HTTP 200 OK so the frontend script undisables the button
    return jsonify({"message": "Location saved to session"}), 200

@app.route("/edit_profile", methods = ["GET","POST"])
def edit_profile():
    
    if request.method == "POST":
        name =  request.form.get("name")
        surname = request.form.get("surname")
        bio = request.form.get("bio")
        skills =  request.form.get("skills")
        my_work = request.form.get("my_work")
        # check if all essential fields exist
        # trim inputs
        # ensure correct values
        if not name:
            return render_template("edit_profile.html", 
            messege = "Must provide name",  name = " ", surname = surname, bio = bio, Skills = skills, my_work = my_work)
        if not surname:
             return render_template("edit_profile.html", messege = "Must provide surname", name = name,  surname = " ", bio = bio, Skills = skills, my_work = my_work)
        
            # update user in the db
        try:
            #db.execute("BEGIN TRANSACTION")
            db.execute("""
            UPDATE  users  
            SET name = ?, surname = ?, bio = ?, skills = ?, my_work = ? 
            WHERE id = ?""",name.capitalize(), surname.capitalize(), bio, skills, my_work, session["user_id"])
            #db.execute("COMMIT")

            # redirect user to main profile
            return redirect("/profile")
        except ValueError:
            return render_template("edit_profile.html",messege = "Email already exists :(",name = name, surname = surname)
    else:    
        dict_per = db.execute("""SELECT * FROM users 
        WHERE id = ?""", session["user_id"])
        dict_per = dict_per[0]
        return render_template("edit_profile.html", dict = dict_per)
# apply route when user clicks "interested"
@app.route("/apply", methods = ["POST"])
@login_required
def apply():
    #get post id
    post_id = request.form.get("post_id")
    user_id = session["user_id"]
    rows = db.execute("""SELECT * FROM applications
    WHERE post_token_key = ? 
    AND applicant_id = ?""", post_id, user_id)
    # change post button to uninterested
    if not rows:
       # db.execute("BEGIN TRANSACTION")
        db.execute("""INSERT INTO applications 
        (post_token_key, applicant_id) 
        VALUES (?, ?)""", post_id, user_id)
        # increment application count
        db.execute("UPDATE posts SET applications_count = applications_count + 1 WHERE post_token = ? ", post_id)
        
        #db.execute("COMMIT")

        return redirect("/")
    else:
        #db.execute("BEGIN TRANSACTION")
        db.execute("""DELETE FROM applications 
        WHERE post_token_key = ? 
        AND applicant_id = ?""", post_id, user_id)
        #decrement application count
        db.execute("UPDATE posts SET applications_count = applications_count - 1 WHERE post_token = ? ", post_id)
       #db.execute("COMMIT")
        #change post button to interested
        return redirect("/")
   
@app.route("/my_posts", methods = ["GET"])
@login_required
def my_posts():
     # select post posted by user
     # also all people who applied to thos posts
     # users, posts
    posts = db.execute("""SELECT * FROM posts
    JOIN users
    ON posts.owner_url_token = users.url_token
    WHERE users.id = ? 
    ORDER BY posts.timestamp DESC""",session["user_id"])

    if posts:

        # get applicants if user has posts
        applicants = db.execute("""
        SELECT * FROM applications 
        JOIN users
        ON applications.applicant_id = users.id
        WHERE post_token_key 
        IN (SELECT post_token  
        FROM posts 
        WHERE owner_url_token = ? AND applicant_id != ? ) ORDER BY post_token_key """,session["url_token"], session['user_id'])
        # if id's are similar then add the applicant

        for post in posts:
            post["applicants"] = []

            for applicant in applicants:
                if applicant["post_token_key"] == post["post_token"]:
                    post["applicants"].append(applicant)

        return render_template("my_posts.html", posts = posts, POST_DIFF = POST_DIFF, APPLICANT_DIFF = APPLICANT_DIFF)
    else:
        return render_template("my_posts.html", message = "You have no posts yet")

@app.route("/notifications")
@login_required
def notifications():

    # show user people interested in job_posts
    #users,posts,applications
    applicants = db.execute(""" 
    SELECT name, surname 
    FROM users 
    WHERE id 
    IN
    (
    SELECT applications.applicant_id
    FROM posts 
    JOIN users 
    ON posts.owner_url_token = users.url_token
    JOIN applications
    ON applications.post_token_key = posts.post_token 
    WHERE posts.owner_url_token = ? 
    AND applicant_id != ?
    )""",session['url_token'], session['user_id'])
    
    if applicants:
        return render_template("notifications.html", applicants = applicants)
    else:
        return render_template("notifications.html", message = "No Notifications")

# remove user from applicants/ delete post
@app.route("/remove", methods = ["POST"])
@login_required
def remove():

    # check if user has the right to delete/ owns contend being deleted
    # token1 is the owner id
    token1 = request.form.get("token1")

    if token1 == session["url_token"]:
    # token 2 is the applicant
    # token 3 is the post # tobe enabled

        post_id = request.form.get("post_id")
        differintiator = request.form.get("differentiator")

        if not post_id or not differintiator:
            return "NONSENSE"
    
        #  deleting/removing options
        match differintiator:
                # remove applicant
            case value if value == APPLICANT_DIFF:

                url = request.form.get("token2")   

                if not url:
                    return "Something went Wrong"

                id = db.execute("SELECT id FROM users WHERE url_token = ?",url)
                id = id[0]["id"]

                if not id:
                    return "NONSENSE"

                    #db.execute("BEGIN TRANSACTION")

                db.execute("""DELETE FROM applications 
                    WHERE post_token_key = ? 
                    AND applicant_id = ?""", post_id, id)
                db.execute("UPDATE posts SET applications_count = applications_count - 1 WHERE post_token = ? ", post_id)

                #db.execute("COMMIT")
                return redirect("/my_posts")

            # delete post  with everything related to it i.e. applications  
            case value if value == POST_DIFF:
    
                # 1. Delete all applications tied to this post first
                db.execute('''
                DELETE FROM applications 
                WHERE post_token_key = ?
                ''', post_id)

                # 2. Now you can safely delete the post
                db.execute('''
                DELETE FROM posts 
                WHERE post_token = ? 
                AND owner_url_token = ?
                ''', post_id, session["url_token"])

                return redirect("/my_posts")

            case _:
                return "Not found",404
    else: 
        return "ACCESS DENIED"


# to run flask in debug mode use this command
# flask run --debug
