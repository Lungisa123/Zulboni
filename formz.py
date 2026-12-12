from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField,SubmitField, PasswordField
from wtforms.validators import DataRequired, Email, Length, NumberRange,EqualTo
from flask_wtf.file import FileField, FileAllowed, FileRequired
# todo install email validator
# login class
class sign_in(FlaskForm):
    email = StringField('Email', validators=[DataRequired(),
    Email(),Length(max = 254)])
    password = PasswordField('Password', validators=[DataRequired(),
    Length(min=8)])
    submit = SubmitField("Sign in")

# register class
class sign_up(sign_in):
    name  = StringField('Name', validators=[DataRequired()])
    surname = StringField('Surname', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password'), Length(min = 8)])
    submit = SubmitField("Create New Account")

# upload photo class
class upload_photo(FlaskForm):
    upload = FileField('Upload image', validators=[
        FileRequired(),
        FileAllowed(["jpg", "jpeg", "png", "webp"], 'Images only!')
    ])

# messaging class
class messaging(FlaskForm):
    message = StringField('Type here', validators =[DataRequired()])

# post(job) class
class post(FlaskForm):
    title = StringField('Title', Validators = [DataRequired()])
    content = StringField("Description", validators = [DataRequired()])
    max_candidates = IntegerField('Max Candidates', validators = [NumberRange(min=1, max= 30, message="Number must be between 1 and 30.")])
    max_km = IntegerField('Max Kilometers', validators = [NumberRange(min=1, max= 30, message="Number must be between 1 and 30.")])

# to be edited
class edit_profile(FlaskForm):
    name = StringField(validators = [DataRequired()])
    surname = StringField(validators = [DataRequired()])
    bio = StringField()
    my_skills = StringField()


class searc_h(FlaskForm):
    query = StringField(validators = [DataRequired(), Length(min = 2, max = 50)] ,filters=[lambda v: v.strip() if v else v])


