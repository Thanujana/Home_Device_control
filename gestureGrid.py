import cv2
import mediapipe as mp
from PIL import Image, ImageTk, ImageDraw
import firebase_admin
from firebase_admin import credentials
from firebase_admin import db
import tkinter as tk
from tkinter import Label
import math
import os;

# Firebase configuration 
firebase_config = {
  # Config data
}

# Declaration_Firebase database 
cred = credentials.Certificate(firebase_config)
firebase_admin.initialize_app(cred, {
    # Database url
    'databaseURL': 'https://py********************db.firebaseio.com'
})

# Declaration_Firebase reference
ref = db.reference('py/')
users_ref = ref.child('D1')

# Initialization_Video capture device 
cap = cv2.VideoCapture(0)
# Video capture size setting
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1100)  
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 800) 

# Initialization_ Mediapipe Hands with max_num_hands=2 (For identifying both hands)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
draw = mp.solutions.drawing_utils

# Initialization_ previous coordinates/states
prev_index_finger_coords=None
prev_total_fingers=None
prev_state=None
total_fingers=None
total_fingersL=None
state = None

# Finger tip landmarks definition
tip_ids = [4, 8, 12, 16, 20]

# Tkinter window setup
root = tk.Tk()
root.title("GestureGrid 1.0")

# Declaration_ Window size 
root.geometry("800x600")
root.resizable(False, False)

# Function_ to centering the window on the screen
def center_window(window, width, height):
    # Screen width and height getting
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    # Position for the center calculation
    position_top = int(screen_height / 2 - height / 2)
    position_left = int(screen_width / 2 - width / 2)
    # Window position setup
    window.geometry(f'{width}x{height}+{position_left}+{position_top}')

# Main window centering
center_window(root, 800, 600)
root.tk_setPalette(background='#1A0646')
label = Label(root)
label.pack()

# "About" label adding
about_label = Label(root, text="About", fg="#F4F2F9", bg="#1A0646", font=("Helvetica", 10, "bold"), cursor="hand2")
about_label.pack(padx=50, pady=100) 
about_label.place(x=740, y=15)

# Function to display the "About" window
def show_about():
    about_window = tk.Toplevel(root)
    about_window.title("About")
    about_window.geometry("580x480")
    about_window.resizable(False, False)
    # "About" window centering with "center_window" function call
    center_window(about_window, 580, 480)

    # Function to Load and display the image with round corners
    def add_rounded_corners(image, radius):
        # Creating a mask with rounded corners
        mask = Image.new('L', image.size, 255)
        draw = ImageDraw.Draw(mask)
        draw.rectangle(
            (0, 0, image.width, image.height),
            fill=0
        )
        draw.rounded_rectangle(
            (0, 0, image.width, image.height), 
            radius=radius, 
            fill=255
        )
        # Applying the mask to the image
        image.putalpha(mask)
        return image

    # Try catch block for displaying image
    try:
        # Link for the image 
        image = Image.open(r"D:\v\vvv\x\gestureGridIns.png")
        image = image.resize((540, 360)) 
        image = add_rounded_corners(image, radius=8)
        img = ImageTk.PhotoImage(image)
        image_label = Label(about_window, image=img)
        image_label.image = img 
        image_label.pack(pady=10)
    except FileNotFoundError:
        print("Image not found. Please check the path.")
    
    # Plain text
    about_text = "©GestureGrid 1.0\n\nEC/2020/067, EC/2020/018, EC/2020/030\nEC/2020/045, EC/2020/060"
    about_label = Label(about_window, text=about_text, fg="#F4F2F9", font=("Helvetica", 10))
    about_label.pack(pady=10)

# OnClick event setup for "About" label/button
about_label.bind("<Button-1>", lambda event: show_about())

# Function to Update video frames and process hand gestures
def update_frame():
    global prev_index_finger_coords  

    # Capturing a frame from the camera
    success, img = cap.read()
    if not success:
        print("Failed to capture the image.")
        return

    # Flipping the image horizontally for a mirror view
    img = cv2.flip(img, 1)
    # Converting image to processing compatible format
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    # Processing the frame to detect hands
    results = hands.process(img_rgb)
    
    # If condition (if the hands are detected...)
    if results.multi_hand_landmarks and results.multi_handedness:
        # Looping for multiple hand marks
        for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            # Getting the label (Left or Right) for the detected hand 
            hand_label = handedness.classification[0].label

            # Defining styles for landmarks and connection drawings
            landmark_style = draw.DrawingSpec(color=(215, 201, 229), thickness=2, circle_radius=4)  # Green landmarks
            connection_style = draw.DrawingSpec(color=(70, 6, 26), thickness=3)  # Red connections
            # Drawing landmarks on the detected hand
            draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS,landmark_style, connection_style)

            # Getting image dimensions and calculating landmark positions
            h, w, c = img.shape
            landmarks = [(int(lm.x * w), int(lm.y * h)) for lm in hand_landmarks.landmark]

            # IF ELSE conditions according to hand labels "left" or "right"
            #if left hand is detected...
            if hand_label == "Left":
                # Array for appending detected raised fingers to getting the total raised finger count              
                fingersL = []
                # Counting raised fingers except thumb and pinky finger of left hand
                for i in range(1, 3): 
                    if landmarks[tip_ids[i]][1] < landmarks[tip_ids[i] - 2][1]:
                        # Appending to array
                        fingersL.append(1)
                    else:
                        fingersL.append(0)

                # Calculation of the total number of raised fingers
                total_fingersL = fingersL.count(1)

                # Condition checking for assigning value to "state" variable
                if(total_fingersL>1):
                    state=0
                else:
                    state=1
            
                # Text appearance changements
                font_scale = 0.8  
                text_color = (215, 201, 229)  
                border_color = (70, 6, 26)  
                thickness = 1
                # Border displaying
                cv2.putText(img, f"Left Hand: {total_fingersL}", (255, 130),
                            cv2.FONT_HERSHEY_DUPLEX, font_scale, border_color, thickness + 4)
                # Text displaying
                cv2.putText(img, f"Left Hand: {total_fingersL}", (255, 130),
                            cv2.FONT_HERSHEY_DUPLEX, font_scale, text_color, thickness)
                # Tracking movement of the index finger (landmark 8) for displaying hand label
                index_finger_x, index_finger_y = landmarks[8]
                # Hand label displaying
                cv2.putText(img, "Left Hand", (index_finger_x, index_finger_y - 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (70, 6, 26), 2)
            
            #if right hand is detected...
            elif hand_label == "Right":  
                # Array for appending detected raised fingers to getting the total raised finger count              
                fingers = []
                # Counting raised fingers except thumb in right hand
                for i in range(1, 5): 
                    if landmarks[tip_ids[i]][1] < landmarks[tip_ids[i] - 2][1]:
                        # Appending "1" to array
                        fingers.append(1)
                    else:
                        # Appending "0" to array
                        fingers.append(0)

                # Thumb handling of right hand
                if landmarks[tip_ids[0]][0] < landmarks[tip_ids[0] - 1][0]:  
                    fingers.append(1)
                else:
                    fingers.append(0)

                # Calculation of the total number of raised fingers in right hand (By counting "1" s in the array)
                total_fingers = fingers.count(1)

                # Text appearance changements
                font_scale = 0.8  
                text_color = (215, 201, 229)  
                border_color = (70, 6, 26)  
                thickness = 1
                # Border displaying
                cv2.putText(img, f"Right Hand: {total_fingers}", (255, 100),
                            cv2.FONT_HERSHEY_DUPLEX, font_scale, border_color, thickness + 4)
                # Text displaying
                cv2.putText(img, f"Right Hand: {total_fingers}", (255, 100),
                            cv2.FONT_HERSHEY_DUPLEX, font_scale, text_color, thickness)

                # Tracking movement of the index finger (landmark 8) for displaying hand label
                index_finger_x, index_finger_y = landmarks[8]
                # Hand label displaying
                cv2.putText(img, "Right Hand", (index_finger_x -120, index_finger_y - 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (70, 6, 26), 2)

            # Try-catch block for printing values
            try:
                val=int(str(total_fingers)+str(state))
                print(val)
                # Sending code to firebase
                users_ref.set(val)
            except:
                print("")

    # Converting image to Tkinter compatible format
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img_pil = Image.fromarray(img_rgb)
    img_tk = ImageTk.PhotoImage(image=img_pil)

    # Tkinter label updation with the new image
    label.img_tk = img_tk 
    label.config(image=img_tk)

    # "Update_Frame" Function shedulling to run again after 10 ms
    root.after(10, update_frame)

# Video feed starting and Main GUI loop
update_frame()
root.mainloop()
# Video capture releasing when the application is closed
cap.release()
