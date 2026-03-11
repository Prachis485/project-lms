from flask import *
from models import *
from flask_migrate import *
from sqlalchemy import text
from config import Config
from db import *
from routes.students_routes import student_bp
from routes.authors_routes import author_bp

app = Flask(__name__)
app.secret_key="this_is_my_library_app"
app.config.from_object(Config)
db.init_app(app)
migrate = Migrate(app, db)


@app.route("/db-health")
def db_health():
    try:
        db.session.execute(text("SELECT 1"))
        return {"status":"ok","database":"Connected"}
    except Exception as e:
        return {"status":str(e)}

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/user-login",methods=["POST","GET"])
def user_login():
    if request.method=="POST":
        email=request.form.get("user_email")
        password=request.form.get("user_password")

        form_email=request.form.get("email")
        form_password=request.form.get("password")

        # check email in student table
        stu_data=Student.query.filter_by(stu_email=form_email).first()
        if stu_data and bcrypt.check_password_hash(stu_data.stu_password,form_password):
            session["user_id"]=stu_data.id
            session["user_role"]=stu_data.role
            return redirect(url_for("student.all_students_data"))
        
        # check email in author table
        author_data=Author.query.filter_by(author_email=form_email).first()
        if author_data and bcrypt.check_password_hash(author_data.author_password,form_password):
            session["user_id"]=author_data.id
            session["user_role"]=author_data.role
            return redirect(url_for("author.all_authors_data"))
        
        flash("Invalid email or password")
        return redirect(url_for("user_login"))
    return render_template("login.html")
           

app.register_blueprint(student_bp, url_prefix="/student")
app.register_blueprint(author_bp, url_prefix="/author")

if __name__ == "__main__":
    app.run(debug=True)