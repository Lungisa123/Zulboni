from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField,SubmitField
from wtforms.validators import DataRequired, regexp, Length, NumberRange

# login class
class login(FlaskForm):
    email = StringField('email', validators=[DataRequired(),
    Regexp(r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*$"),Length(max = 254)
    ])

    password = StringField('Password', validators=[DataRequired()
    Length(min=8)])

# register class
class register(login):
    name  = StringField('Name', validators=[DataRequired()])
    surname = StringField('Surname', validators=[DataRequired()])
    confirm_password = StringField('Confirm Password', validators=[DataRequired(), Length(min = 8)])

# upload photo class
class upload_photo(FlaskForm):
    upload = FileField('Upload image', validators=[
        FileRequired(),
        FileAllowed(images, 'Images only!')
    ])

# messaging class
class message(FlaskForm):
    message = StringField('Type here', validators =[DataRequired()])

# post(job) class
class post(FlaskForm):
    title = StringFiled('Title', Validators = [DataRequired()])
    content = StringField("Description", validators = [DataRequired()])
    max_candidates = IntegerField('Max Candidates', validators = [NumberRange(min=1, max= 30, message="Number must be between 1 and 30.")])
    max_km = IntegerField('Max Kilometers', validators = [NumberRange(min=1, max= 30, message="Number must be between 1 and 30.")])

# to be edited
class edit_profile(FlaskForm):
    name = StringFiled(validators = [DataRequired()])
    surname = StringField(validators = [DataRequired()])
    bio = StringField()
    my_skills = StringFiled()


