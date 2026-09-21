CREATE TABLE users(
    "id" INTEGER PRIMARY KEY,
    "name" TEXT NOT NULL,
    "surname" TEXT NOT NULL,
    "email" TEXT NOT NULL UNIQUE,
    "hash" TEXT NOT NULL,
    "url_token" TEXT UNIQUE,
    "latitude"  REAL NOT NULL,
    "longitude" REAL NOT NULL,
    "bio" TEXT,
    "Skills" TEXT,
    "my_work" TEXT
);
-- verification??
 --"skills" TEXT NOT NULL
    --"bio" TEXT

CREATE TABLE imgs(
    "user_url_token" TEXT NOT NULL UNIQUE,
    "img" BLOB NOT NULL,
    "mimetype" TEXT NOT NULL,
   FOREIGN KEY(user_url_token) REFERENCES users(url_token)
);

CREATE TABLE messages(
    "message_id" INTEGER NOT NULL PRIMARY KEY,
    "sender_id" INTEGER NOT NULL,
    "recipient_url_token" TEXT NOT NULL,
    "content" TEXT NOT NULL,
    "timestamp" TEXT NOT NULL,
    FOREIGN KEY(sender_id) REFERENCES users(id),
    FOREIGN KEY(recipient_url_token) REFERENCES users(url_token)
);


CREATE TABLE posts(
    "post_id" INTEGER NOT NULL PRIMARY KEY,
    "owner_url_token" INTEGER NOT NULL,
    "title" TEXT NOT NULL,
    "content" TEXT NOT NULL,
    "max_km" INTEGER NOT NULL,
    "max_candidates" INTEGER NOT NULL,
    "timestamp" TEXT NOT NULL,
    "post_token" INTEGER  UNIQUE NOT NULL,
    "applications_count" INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY(owner_url_token) REFERENCES users(url_token)

);

-- people selected
CREATE TABLE applications
(

    "post_token_key" INTEGER NOT NULL,
    "applicant_id" INTEGER NOT NULL,
    FOREIGN KEY (post_token_key) REFERENCES posts(post_token),
    FOREIGN KEY (applicant_id) REFERENCES users(id)
);


CREATE TABLE experience(
   "user_id" TEXT,
   "bio" TEXT,
   "Skills" TEXT,
   "my_work" TEXT,
   FOREIGN KEY(user_id) REFERENCES users(id)
);

ALTER TABLE posts RENAME COLUMN id TO message_id;
-- sho
db.execute("SELECT DISTINCT
name,surname,url_token,id
FROM users
JOIN messages ON (users.id = messages.sender_id OR users.id = messages.recipient_url_token)
 WHERE (messages.recipient_url_token = ? OR messages.sender_id = ?)
 AND user.id !=
 ORDER BY messages.timestamp DESC;" url_token, session["user_id"],session["user_id"] )


SELECT DISTINCT name, surname, url_token, id
FROM users
JOIN messages ON (users.id = messages.sender_id OR users.id = messages.recipient_url_token)
WHERE (messages.recipient_url_token = "eb9713e880a46f0619caeb2f61e069b0" OR messages.sender_id = 1)
  AND users.id != 1
ORDER BY messages.timestamp DESC;

CREATE INDEX imgr ON imgs (img,mimetype);
CREATE INDEX msgs ON messages (content,timestamp);
people = db.execute("SELECT DISTINCT name,surname,url_token,id FROM users JOIN messages ON users.id = messages.sender_id WHERE messages.recipient_url_token = ? ORDER BY messages.timestamp DESC", url_token)


select where i was the sender i want the recipient 

SELECT * FROM messages WHERE sender_id = 1;


SELECT name,surname,url_token,id
MAX(messages.timestamp)
FROM users 
JOIN  messages 
ON messages.recipient_url_token = users.url_token 
WHERE sender_id = 3
GROUP BY users.id
UNION
SELECT DISTINCT name,surname,url_token,id,messages.timestamp 
FROM users 
JOIN messages
ON users.id = messages.sender_id
WHERE messages.recipient_url_token = "4cfa7dc0aef39ee312aaa5372a342393"
ORDER BY messages.timestamp DESC;
db.execute("""
SELECT 
    users.id,
    name,
    surname,
    url_token,
    MAX(timestamp) AS latest_message_timestamp
FROM messages
JOIN users 
    ON (sender_id = ? AND recipient_url_token = url_token)
    OR (recipient_url_token = ? AND sender_id = users.id)
GROUP BY 
    users.id, 
    name, 
    surname, 
    url_token
ORDER BY latest_message_timestamp DESC""", session["user_id"], url_token)

;

4759bada0de608ed623e7a5cf6e5bb2e
SELECT name, surname 
FROM users WHERE id 
IN(
SELECT applications.applicant_id FROM posts 
JOIN users 
ON posts.owner_url_token = users.url_token
JOIN applications
ON applications.post_id_key = posts.post_id 
WHERE posts.owner_url_token = ?)
users, posts, applications
-- getting posts, applicant
SELECT * FROM applications 
JOIN posts 
ON applications.post_id_key = posts.post_id 
JOIN users
ON applications.applicant_id = users.id
WHERE posts.owner_url_token = '4759bada0de608ed623e7a5cf6e5bb2e'
GROUP BY post_id_key
ORDER BY posts.timestamp DESC;

SELECT COUNT(*) FROM applications JOIN users ON applications.applicant_id = users.id WHERE post_id_key IN(

SELECT post_id FROM posts WHERE owner_url_token = '4759bada0de608ed623e7a5cf6e5bb2e') GROUP BY post_id_key;


SELECT * FROM applications 
        JOIN users
        ON applications.applicant_id = users.id
        WHERE post_id_key 
        IN (SELECT post_id 
        FROM posts 
        WHERE owner_url_token ='4759bada0de608ed623e7a5cf6e5bb2e' ) ORDER BY post_id_key

-- show when max_cand not full
--(option1)
-- solution : add new column on posts "Applicatios_count" in
-- set the default to zero
-- when ever thr is an application increment it
-- else decrement if the user is no longer interested
-- then restructure the querry and only select where max_cand < applications_count

--(option2)
-- select posts
-- then select COUNT(*) and group by post_id in applications
-- then loop through posts and the groups (O(n^2))
-- if post id's are aqual
-- then check condition 
-- if max_cand >= count
-- countinue i.e. skip the post and the send the updated list of dictionaries where condtions are met to jinja

-- conclusion option1

-- harvesine formula as 

SELECT * FROM(
SELECT *
6371.0 * 2.0 * ASIN(
    SQRT(
        POWER( SIN(RADIANS(latitude - ?) / 2.0), 2)
        +
        COS(RADIANS(?))
        * COS(RADIANS(latitude))
        * POWER( SIN(RADIANS(longitude - ?) / 2.0), 2)
    )
) AS distance
FROM users)
WHERE distance < max_km;



-- edited query begins here
"""
SELECT * FROM (
SELECT *,
6371.0 * 2.0 * ASIN(
    SQRT(
        POWER( SIN(RADIANS(latitude - ?) / 2.0), 2)
        +
        COS(RADIANS(?))
        * COS(RADIANS(latitude))
        * POWER( SIN(RADIANS(longitude - ?  ) / 2.0), 2)
    )
) AS distance
FROM users
WHERE distance < max_km AS n
JOIN posts
ON posts.owner_url_token = n.url_token
LEFT JOIN applications
ON applications.post_id_key = posts.post_id
AND applications.applicant_id = ?
WHERE applications_count < max_candidates 
ORDER BY  timestamp DESC""", session["latitude"], session["latitude"], session["longitude"], session['user_id']
-- edited query ends here


CREATE TABLE distance(
    "user_id" INTEGER NOT NULL UNIQUE,
    "distance" REAL NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id)
)