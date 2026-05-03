from flask import Flask, render_template, flash, request, session, send_file, redirect, url_for
import datetime
import mysql.connector
import sys
import os
import pickle
import pandas as pd
import numpy as np
from werkzeug.utils import secure_filename
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
app = Flask(__name__)
app.config['DEBUG']
app.config['SECRET_KEY'] = '7d441f27d441f27567d441f2b6176a'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Create uploads folder if it doesn't exist
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Load pre-trained model info
def load_model_info():
    try:
        model_path = os.path.join(os.path.dirname(__file__), 'random_forest_model.pkl')
        if os.path.exists(model_path):
            return {'trained': True, 'accuracy': 'Pre-trained', 'timestamp': 'Ready'}
    except:
        pass
    return {'trained': False, 'accuracy': 0, 'timestamp': None}

model_info = load_model_info()

@app.route("/")
def homepage():

    return render_template('index.html')

@app.route("/AdminLogin")
def AdminLogin():

    return render_template('AdminLogin.html')

@app.route("/cbunk")
def cbunk():
    return render_template('cbunk.html')
@app.route("/vbunk")
def vbunk():
    conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
    # cursor = conn.cursor()
    cur1 = conn1.cursor()
    cur1.execute("SELECT * FROM bunk ")
    data1 = cur1.fetchall()
    return render_template('vbunk.html',data=data1)

@app.route("/AdminHome")
def AdminHome():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
    # cursor = conn.cursor()
    cur = conn.cursor()
    cur.execute("SELECT * FROM register ")
    data = cur.fetchall()

    return render_template('AdminHome.html', data=data)
@app.route("/viewrequest")
def viewrequest():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
    # cursor = conn.cursor()
    cur = conn.cursor()
    cur.execute("SELECT * FROM booking where status='Waiting'")
    data = cur.fetchall()
    return render_template('viewrequest.html', data=data)

@app.route("/citizenLogin")
def citizenLogin():
    return render_template('citizenLogin.html')
@app.route("/citizenlogin")
def citizenlogin():
    return render_template('citizenLogin.html')

@app.route("/citizenregister")
def citizenregister():
    return render_template('NewUser.html')

@app.route("/viewstatus")
def viewstatus():
    conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
    # cursor = conn.cursor()
    cur1 = conn1.cursor()
    cur1.execute("SELECT * FROM land where status='Accepted' and amount!=''")
    data1 = cur1.fetchall()

    return render_template('viewstatus.html',data1=data1)
@app.route("/UserHome")
def UserHome():
    uname=session['uname']
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
    # cursor = conn.cursor()
    cur = conn.cursor()
    cur.execute("SELECT * FROM register where uname='" + uname + "'")
    data = cur.fetchall()

    return render_template('UserHome.html', data=data)
    return render_template('UserHome.html')

@app.route("/adminlogin", methods=['GET', 'POST'])
def adminlogin():
    error = None
    if request.method == 'POST':
       if request.form['uname'] == 'admin' or request.form['password'] == 'admin':

           conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
           # cursor = conn.cursor()
           cur = conn.cursor()
           cur.execute("SELECT * FROM register ")
           data = cur.fetchall()

           return render_template('AdminHome.html' , data=data)

       else:
        return render_template('index.html', error=error)

@app.route("/userlogin", methods=['GET', 'POST'])
def userlogin():

    if request.method == 'POST':
        username = request.form['uname']
        password = request.form['password']
        session['uname'] = request.form['uname']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        cursor = conn.cursor()
        cursor.execute("SELECT * from register where uname='" + username + "' and password='" + password + "'")
        data = cursor.fetchone()
        if data is None:

            alert = 'Username or Password is wrong'
            return render_template('goback.html', data=alert)



        else:
            print(data[0])
            session['uid'] = data[0]
            conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
            # cursor = conn.cursor()
            cur = conn.cursor()
            cur.execute("SELECT * FROM register where uname='" + username + "' and password='" + password + "'")
            data = cur.fetchall()

            return render_template('UserHome.html', data=data )







@app.route("/newuser", methods=['GET', 'POST'])
def newuser():
    if request.method == 'POST':

        name1 = request.form['name']
        gender = request.form['gender']
        age = request.form['age']
        email = request.form['email']

        phone = request.form['phone']

        address = request.form['address']
        uname = request.form['uname']
        password = request.form['psw']


        conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO register VALUES ('','" + name1 + "','" + gender + "','" + age + "','"+ email+"','"+phone+"','" + address + "','" + uname + "','" + password + "')")
        conn.commit()
        conn.close()


    return render_template('citizenLogin.html')

@app.route("/action")
def action():
    id = request.args.get('id')
    act = request.args.get('act')
    if act=='Accept':
        conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        cursor = conn.cursor()
        cursor.execute("update booking set status='"+act+"' where id='"+id+"'")
        conn.commit()
        conn.close()
        conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        # cursor = conn.cursor()
        cur = conn.cursor()
        cur.execute("SELECT * FROM booking where status='Waiting'")
        data = cur.fetchall()
        return render_template('viewrequest.html', data=data)
    if act=='Reject':
        conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        cursor = conn.cursor()
        cursor.execute("update booking set status='" + act + "' where id='" + id + "'")
        conn.commit()
        conn.close()
        conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        # cursor = conn.cursor()
        cur = conn.cursor()
        cur.execute("SELECT * FROM booking where status='Waiting'")
        data = cur.fetchall()
        return render_template('viewrequest.html', data=data)









@app.route("/search", methods=['GET', 'POST'])
def search():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
    # cursor = conn.cursor()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT city FROM bunk ")
    data = cur.fetchall()
    print(data)

    return render_template("search.html",data1=data)

@app.route("/Send")
def Send():


         #categories=request.form['id']
         id=request.args.get('id')
         conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
         cursor = conn.cursor()

         conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
         # cursor = conn.cursor()
         cur1 = conn1.cursor()
         cur1.execute("SELECT * FROM land where id='"+id+"'")
         data = cur1.fetchall()
         return render_template("sendpaper.html", data=data)



@app.route("/accept")
def accept():


         #categories=request.form['id']
         id=request.args.get('id')
         act = request.args.get('act')


         return render_template("paperpub.html")
@app.route("/addbunk", methods=['GET', 'POST'])
def addbunk():

    if request.method == 'POST':
        name = request.form['name']
        city=request.form['city']
        location = request.form['location']
        solt = request.form['solt']
        amount = request.form['amount']


        conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        cursor = conn.cursor()
        cursor.execute(
            "insert into bunk values('','" + name + "','"+city+"','" + location + "','" + solt + "','" + amount + "')")
        conn.commit()
        conn.close()
        return render_template("cbunk.html")

@app.route("/searchbunk", methods=['GET', 'POST'])
def searchbunk():

        location = str(request.form['location'])
        conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        # cursor = conn.cursor()
        cur1 = conn1.cursor()
        sql = 'SELECT * FROM bunk where location LIKE %s'
        args = ['%'+location + '%']
        cur1.execute(sql, args)
        #cur1.execute("SELECT * FROM bunk where location LIKE (%s%)"%(location))
        data = cur1.fetchall()
        print(data)
        conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        # cursor = conn.cursor()
        cur1 = conn1.cursor()
        cur1.execute("SELECT DISTINCT city FROM bunk ")
        data1 = cur1.fetchall()



        return render_template("search.html",data=data)
@app.route("/request1")
def request1():


         #categories=request.form['id']
         id=request.args.get('id')
         conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
         # cursor = conn.cursor()
         cur1 = conn1.cursor()
         cur1.execute("SELECT * FROM bunk where id='"+id+"'")
         data1 = cur1.fetchall()



         return render_template("booking.html",data=data1)
@app.route("/booking", methods=['GET', 'POST'])
def booking():


        id = request.form['id']
        name = request.form['name']
        location = request.form['location']
        amount = request.form['amount']
        date = request.form['date']
        slot = request.form['slot']
        payment_method = request.form.get('payment_method', '')
        uname=session['uname']
        
        
        if payment_method == 'gpay':
            upi_id = request.form.get('upi_id', '')
            print(f"Processing GPay payment for {uname}: UPI ID {upi_id}")
        elif payment_method == 'card':
            card_number = request.form.get('card_number', '')
            expiry = request.form.get('expiry', '')
            cvv = request.form.get('cvv', '')
            print(f"Processing Card payment for {uname}: Card {card_number}, Expiry {expiry}, CVV {cvv}")
        
        conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
        # cursor = conn.cursor()
        cur1 = conn1.cursor()
        cur1.execute("SELECT * FROM booking where date='" + date + "' and slot='"+slot+"'")
        data1 = cur1.fetchone()
        if data1 is None:
            conn = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
            cursor = conn.cursor()
            cursor.execute(
                "insert into booking values('','" + id + "','" + name + "','" + location + "','" + amount + "','" + date + "','" + slot + "','" + uname + "','Waiting','')")
            conn.commit()
            conn.close()

            conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
            # cursor = conn.cursor()
            cur1 = conn1.cursor()
            cur1.execute("SELECT * FROM booking where uname='" + uname + "'")
            data1 = cur1.fetchall()

            return render_template("notification.html", data=data1)
        else:
            return "Slot Already Booked"











@app.route("/notifi")
def notifi():


         #categories=request.form['id']
         uname=session['uname']
         conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
         # cursor = conn.cursor()
         cur1 = conn1.cursor()
         cur1.execute("SELECT * FROM booking where uname='"+uname+"'")
         data1 = cur1.fetchall()



         return render_template("notification.html",data=data1)

@app.route("/viewbooking")
def viewbooking():


         #categories=request.form['id']
         uname=session['uname']
         conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
         # cursor = conn.cursor()
         cur1 = conn1.cursor()
         cur1.execute("SELECT * FROM booking where uname='"+uname+"' and status='Accept'")
         data1 = cur1.fetchall()
         conn11 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
         # cursor = conn.cursor()
         cur11 = conn11.cursor()
         cur11.execute("SELECT SUM(amount) FROM booking where uname='"+uname+"' and status='Accept' ")
         data11 = cur11.fetchall()
         print(data11[0])


         return render_template("viewbooking.html",data=data1,data11=data11)
@app.route("/vrecharge")
def vrecharge():
    if 'uname' not in session:
        return redirect(url_for('citizenLogin'))
    #categories=request.form['id']
    uname=session['uname']
    conn1 = mysql.connector.connect(user='root', password='', host='localhost', database='lams1')
    # cursor = conn.cursor()
    cur1 = conn1.cursor()
    cur1.execute("SELECT * FROM booking where status='Accept'")
    data1 = cur1.fetchall()

    return render_template("vrecharge.html",data=data1)

# ===================== ADMIN TRAINING ROUTES =====================

@app.route("/admin_train")
def admin_train():
    return render_template("AdminTrain.html", model_info=model_info)


@app.route("/train_model", methods=["POST"])
def train_model():
    try:
        if "file" not in request.files or request.files["file"].filename == "":
            return render_template("AdminTrain.html", error="No file selected", model_info=model_info)
        
        file = request.files["file"]
        if not file.filename.endswith(".csv"):
            return render_template("AdminTrain.html", error="Only CSV files allowed", model_info=model_info)
        
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], secure_filename(file.filename))
        file.save(filepath)
        
        df = pd.read_csv(filepath)
        required_cols = ["battery_health_%", "total_distance_km", "average_trip_speed_kmph", 
                        "ambient_temperature_C", "trip_duration_min", "charging_cycles", 
                        "fast_charging_ratio_%", "average_battery_temperature_C"]
        
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            return render_template("AdminTrain.html", error=f"Missing: {', '.join(missing)}", model_info=model_info)
        
        def categorize(x):
            return "Healthy" if x > 75 else "Moderate" if x >= 50 else "Unhealthy"
        
        df["category"] = df["battery_health_%"].apply(categorize)
        X = df.drop(columns=["battery_health_%", "category"])
        y = df["category"]
        
        le = LabelEncoder()
        y_encoded = le.fit_transform(y)
        X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded)
        
        model = RandomForestClassifier(n_estimators=100, max_depth=20, min_samples_split=5, min_samples_leaf=2, random_state=42, n_jobs=-1)
        model.fit(X_train, y_train)
        
        accuracy = accuracy_score(y_test, model.predict(X_test))
        
        model_path = os.path.join(os.path.dirname(__file__), 'random_forest_model.pkl')
        with open(model_path, "wb") as f:
            pickle.dump({"model": model, "encoder": le, "features": X.columns.tolist()}, f)
        
        model_info["trained"] = True
        model_info["accuracy"] = round(accuracy * 100, 2)
        model_info["timestamp"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        return render_template("AdminTrain.html", success=f"Trained! Accuracy: {model_info['accuracy']}%", model_info=model_info)
    
    except Exception as e:
        return render_template("AdminTrain.html", error=f"Error: {str(e)}", model_info=model_info)
# ===================== USER PREDICTION ROUTES =====================

@app.route("/battery_prediction")
def battery_prediction():
    if not model_info['trained']:
        return render_template("BatteryPrediction.html", model_trained=False, error="Model not trained yet")
    return render_template("BatteryPrediction.html", model_trained=True)

@app.route("/predict_battery", methods=['POST'])
def predict_battery():
    try:
        if not model_info['trained']:
            return render_template("BatteryPrediction.html", model_trained=False, error="Model not trained")
        
        model_path = os.path.join(os.path.dirname(__file__), 'random_forest_model.pkl')
        
        if not os.path.exists(model_path):
            return render_template("BatteryPrediction.html", model_trained=False, error="Model file not found. Please train model first.")
        
        with open(model_path, 'rb') as f:
            data = pickle.load(f)
        
        model = data['model']
        encoder = data['encoder']
        
        input_vals = {
            'total_distance_km': float(request.form.get('total_distance_km', 0)),
            'average_trip_speed_kmph': float(request.form.get('average_trip_speed_kmph', 0)),
            'ambient_temperature_C': float(request.form.get('ambient_temperature_C', 0)),
            'trip_duration_min': float(request.form.get('trip_duration_min', 0)),
            'charging_cycles': float(request.form.get('charging_cycles', 0)),
            'fast_charging_ratio_%': float(request.form.get('fast_charging_ratio_%', 0)),
            'average_battery_temperature_C': float(request.form.get('average_battery_temperature_C', 0))
        }
        
        X_input = pd.DataFrame([input_vals])
        pred = model.predict(X_input)[0]
        proba = model.predict_proba(X_input)[0]
        pred_label = encoder.inverse_transform([pred])[0]
        confidence = round(max(proba) * 100, 2)
        
        messages = {
            'Healthy': ('✓ HEALTHY', 'success', '🟢 Battery is in excellent condition. Maintain regular upkeep.'),
            'Moderate': ('⚡ MODERATE', 'warning', '🟡 Battery degraded. Schedule maintenance soon.'),
            'Unhealthy': ('⚠️ UNHEALTHY', 'danger', '🔴 Battery health critical. Visit service center immediately.')
        }
        
        status_text, color, recommendation = messages.get(pred_label, ('UNKNOWN', 'secondary', 'Check battery status'))
        
        result = {
            'status': f'Battery Status: {status_text}',
            'prediction': pred_label.upper(),
            'confidence': confidence,
            'color': color,
            'recommendation': recommendation,
            'input_data': input_vals
        }
        
        return render_template("BatteryPrediction.html", model_trained=True, result=result, prediction_made=True)
    
    except Exception as e:
        return render_template("BatteryPrediction.html", model_trained=True, error=f"Error: {str(e)}", prediction_made=False)



if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)

