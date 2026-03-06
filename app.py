from flask import Flask, render_template, request
import base64
import numpy as np
import cv2
from tensorflow.keras.models import load_model
from tensorflow.keras.applications.resnet50 import preprocess_input

app = Flask(__name__)

# -------- LOAD MODELS --------
denom_model = load_model("models/Currency_Model.h5")
fake_model = load_model("models/FC_dataset_resnet50.h5")

labels = ['10','100','20','200','50','500','Background']

last_spoken = ""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():

    global last_spoken

    data = request.json["image"]
    encoded = data.split(",")[1]
    img_bytes = base64.b64decode(encoded)

    npimg = np.frombuffer(img_bytes, dtype=np.uint8)
    frame = cv2.imdecode(npimg, 1)

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # -------- DENOMINATION --------
    denom_img = cv2.resize(frame_rgb, (224, 224))
    denom_img = np.expand_dims(denom_img, axis=0)
    denom_img = preprocess_input(denom_img)

    preds = denom_model.predict(denom_img)
    class_id = np.argmax(preds)
    label = labels[class_id]
    confidence = float(np.max(preds))

    print("Denomination:", label, "Confidence:", confidence)

    speech_text = ""

    if confidence > 0.60:

        if label == "Background":
            speech_text = "This is not a currency note"
            last_spoken = "Background"

        else:
            # -------- FAKE MODEL --------
            fake_img = cv2.resize(frame_rgb, (224, 224))
            fake_img = fake_img / 255.0
            fake_img = np.expand_dims(fake_img, axis=0)

            fake_preds = fake_model.predict(fake_img)
            fake_class = np.argmax(fake_preds)

            print("Fake model raw:", fake_preds)

            authenticity = "fake" if fake_class == 0 else "real"

            result_key = f"{label}_{authenticity}"

            if last_spoken != result_key:

                speech_text = "This is a currency note. "

                if authenticity == "fake":
                    speech_text += "Warning. This is fake currency. "
                else:
                    speech_text += "This is real currency. "

                speech_text += f"This is {label} rupees note."

                last_spoken = result_key

    return {
        "result": label,
        "speech": speech_text
    }

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)