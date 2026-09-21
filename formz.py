from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.validators import DataRequired

class login(FlaskForm):
    email = StringField('email', validators=[DataRequired(),
    Regexp(r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*$"),Length(max = 254)
    ])

    password = StringField('password', validators=[DataRequired()
    Length(min=8)])


class register(login):
    name  = StringField('name', validators=[DataRequired()])
    surname = StringField('surname', validators=[DataRequired()])
    confirm_password = StringField('confirm Password', validators=[DataRequired(), Length(min = 8)])

class upload_photo(FlaskForm):
    upload = FileField('image', validators=[
        FileRequired(),
        FileAllowed(images, 'Images only!')
    ])

class message(FlaskForm):
    message = StringField('Type here', validators =[DataRequired()])

class post(FlaskForm):
    title = StringFiled()
    content = StringField
    max_candidates = IntegerField('Max Candidates', validators = [NumberRange(min=1, max= 30, message="Number must be between 1 and 30.")])
    max_km = IntegerField('Max Kilometers', validators = [NumberRange(min=1, max= 30, message="Number must be between 1 and 30.")])

# to be edited
class edit_profile(FlaskForm):
    name = StringFiled()
    surname = StringField
    bio = StringField
    my_skills = StringFiled


