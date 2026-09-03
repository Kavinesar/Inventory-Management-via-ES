from flask import Flask,render_template,jsonify,request
import serial,threading,time,json,os

app=Flask(__name__)

PORT="COM14"
BAUD=57600
DB_FILE="tag_db.json"

buffer=b""
tags={}
last_seen={}
ser=None
TIMEOUT=5

def load_db():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE,"r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE,"w") as f:
        json.dump(data,f,indent=4)

tag_map=load_db()

for epc in tag_map:
    if not isinstance(tag_map[epc],dict):
        tag_map[epc]={"name":tag_map[epc],"category":"Unassigned"}
    else:
        tag_map[epc].setdefault("name","Unassigned")
        tag_map[epc].setdefault("category","Unassigned")

def connect_serial():
    global ser
    while True:
        try:
            ser=serial.Serial(PORT,BAUD,timeout=1)
            print("RFID Connected")
            break
        except:
            print("Waiting for RFID...")
            time.sleep(2)

def read_rfid():
    global buffer,ser
    while True:
        if ser is None or not ser.is_open:
            connect_serial()
        try:
            data=ser.read(64)
            if data:
                buffer+=data
                while len(buffer)>=8:
                    tag=buffer[:8]
                    buffer=buffer[8:]
                    epc=tag.hex().upper()
                    now=time.time()
                    print("TAG:",epc)

                    last_seen[epc]=now

                    if epc not in tag_map:
                        tag_map[epc]={"name":"Unassigned","category":"Unassigned"}
                        save_db(tag_map)

                    tags[epc]={
                        "status":"FOUND",
                        "time":time.strftime("%H:%M:%S"),
                        "last":now
                    }
        except:
            print("Serial Error")
            ser=None
        time.sleep(0.05)

def update_status():
    while True:
        now=time.time()
        for epc in list(tags.keys()):
            if now-last_seen.get(epc,0)>TIMEOUT:
                tags[epc]["status"]="NOT FOUND"
        time.sleep(1)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/data")
def data():
    now=time.time()
    all_tags=set(list(tags.keys())+list(tag_map.keys()))
    return jsonify({
        epc:{
            "name":tag_map.get(epc,{}).get("name","Unassigned"),
            "category":tag_map.get(epc,{}).get("category","Unassigned"),
            "status":tags.get(epc,{}).get("status","NOT FOUND"),
            "time":tags.get(epc,{}).get("time","-"),
            "seconds":int(now-tags.get(epc,{}).get("last",now))
        } for epc in all_tags
    })

@app.route("/updateField",methods=["POST"])
def update_field():
    data=request.json
    epc=data.get("epc")
    field=data.get("field")
    value=data.get("value")
    if epc in tag_map and field in ["name","category"]:
        tag_map[epc][field]=value
        save_db(tag_map)
    return jsonify({"ok":1})

@app.route("/delete",methods=["POST"])
def delete():
    epc=request.json.get("epc")
    if epc in tags:
        del tags[epc]
    return jsonify({"ok":1})

threading.Thread(target=read_rfid,daemon=True).start()
threading.Thread(target=update_status,daemon=True).start()

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000,debug=True,use_reloader=False)
