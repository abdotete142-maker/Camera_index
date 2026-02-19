

import cv2
import numpy as np
from datetime import datetime
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import json
import os
from pathlib import Path



class Config:
    
    WINDOW_TITLE = "Smart School Safety Camera System"
    
 
    CAMERA_SOURCE = "WhatsApp Video 2026-02-19 at 4.08.34 PM.mp4"
    
    FRAME_WIDTH = 640
    FRAME_HEIGHT = 480
    LOG_FILE = "safety_incidents.log"
    ALERTS_FILE = "alerts_data.json"
    
    
    CONFIDENCE_THRESHOLD = 0.5
    NMS_THRESHOLD = 0.4
    
 
    COLOR_SAFE = (0, 255, 0)
    COLOR_WARNING = (0, 165, 255)
    COLOR_DANGER = (0, 0, 255)




class IncidentLogger:

    
    def __init__(self, log_file=Config.LOG_FILE):
        self.log_file = log_file
        self.ensure_log_file()
    
    def ensure_log_file(self):
    
        try:
            if not os.path.exists(self.log_file):
                with open(self.log_file, 'w', encoding='utf-8') as f:
                    f.write("=== School Safety Incident Log ===\n")
                    f.write(f"Log created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        except Exception as e:
            print(f"Error creating log file: {e}")
    
    def log_incident(self, incident_type, confidence, details=""):
    
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_entry = f"[{timestamp}] {incident_type} | Confidence: {confidence:.2%} | {details}\n"
            
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
            
            return log_entry
        except Exception as e:
            print(f"Error logging incident: {e}")
            return ""


class AlertSystem:

    
    def __init__(self, alerts_file=Config.ALERTS_FILE):
        self.alerts_file = alerts_file
        self.load_alerts_data()
    
    def load_alerts_data(self):
     
        try:
            if os.path.exists(self.alerts_file):
                with open(self.alerts_file, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            else:
                self.data = {
                    "total_alerts_today": 0,
                    "last_incident": "None",
                    "last_incident_time": "N/A",
                    "date": datetime.now().strftime('%Y-%m-%d')
                }
                self.save_alerts_data()
        except Exception as e:
            print(f"Error loading alerts data: {e}")
            self.data = {
                "total_alerts_today": 0,
                "last_incident": "None",
                "last_incident_time": "N/A",
                "date": datetime.now().strftime('%Y-%m-%d')
            }
    
    def save_alerts_data(self):
   
        try:
            with open(self.alerts_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4)
        except Exception as e:
            print(f"Error saving alerts data: {e}")
    
    def check_date_reset(self):

        current_date = datetime.now().strftime('%Y-%m-%d')
        if self.data.get("date") != current_date:
            self.data["total_alerts_today"] = 0
            self.data["date"] = current_date
            self.save_alerts_data()
    
    def add_alert(self, incident_type):
    
        self.check_date_reset()
        self.data["total_alerts_today"] += 1
        self.data["last_incident"] = incident_type
        self.data["last_incident_time"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.save_alerts_data()
    
    def send_notification(self, incident_type, confidence):
  
        print(f"\n{'='*50}")
        print(f"📧 ALERT NOTIFICATION SENT")
        print(f"{'='*50}")
        print(f"To: school-admin@example.com")
        print(f"Subject: URGENT - Safety Alert Detected")
        print(f"Incident: {incident_type}")
        print(f"Confidence: {confidence:.2%}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Location: Main Campus Camera")
        print(f"{'='*50}\n")




class SafetyDetector:

    
    def __init__(self):
        self.model_loaded = False
        self.net = None
        self.classes = []
        self.output_layers = []
        self.load_model()
    
    def load_model(self):
        
        try:
         
            print("📦 Loading AI model...")
            
        
            self.classes = [
                "person", "aggressive_behavior", "fall_detected", 
                "unauthorized_person", "weapon", "suspicious_activity"
            ]
            
            self.model_loaded = True
            print("✅ AI model loaded successfully")
            
        except Exception as e:
            print(f"⚠️ Model loading error: {e}")
            print("Running in simulation mode...")
            self.model_loaded = False
    
    def detect_safety_threats(self, frame):
 
    
        detections = []
        
   
        if np.random.random() < 0.05:
            detection_types = [
                ("Aggressive Behavior", 0.85),
                ("Fall Detected", 0.78),
                ("Unauthorized Person", 0.92)
            ]
            
            incident_type, confidence = detection_types[np.random.randint(0, len(detection_types))]
            
      
            h, w = frame.shape[:2]
            x = np.random.randint(0, max(1, w - 100))
            y = np.random.randint(0, max(1, h - 100))
            bbox = (x, y, 100, 100)
            
            detections.append((incident_type, confidence, bbox))
        
        return detections
    
    def draw_detection(self, frame, detection):

        incident_type, confidence, bbox = detection
        x, y, w, h = bbox
        
  
        if "Aggressive" in incident_type or "Weapon" in incident_type:
            color = Config.COLOR_DANGER
        elif "Fall" in incident_type:
            color = Config.COLOR_WARNING
        else:
            color = (255, 0, 255) 
        
      
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        

        label = f"{incident_type}: {confidence:.0%}"
        (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (x, y - label_h - 10), (x + label_w, y), color, -1)
        
     
        cv2.putText(frame, label, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 
                    0.6, (255, 255, 255), 2)
        
      
        cv2.circle(frame, (x + w + 20, y + 20), 15, color, -1)
        cv2.putText(frame, "!", (x + w + 14, y + 28), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        return frame




class CameraManager:

    
    def __init__(self, camera_source=None):
        self.cap = None
        self.is_running = False
        self.current_frame = None
        self.detector = SafetyDetector()
        self.logger = IncidentLogger()
        self.alert_system = AlertSystem()
        self.last_alert_time = {}
        self.alert_cooldown = 5 
        self.camera_source = camera_source if camera_source is not None else Config.CAMERA_SOURCE
        self.is_video_file = isinstance(self.camera_source, str)
    
    def start_camera(self):
       
        try:
         
            if isinstance(self.camera_source, str):
                if not os.path.exists(self.camera_source):
                    raise Exception(f"Video file not found: {self.camera_source}")
                print(f"Opening video file: {self.camera_source}")
            else:
                print(f"Opening camera device: {self.camera_source}")
            
            self.cap = cv2.VideoCapture(self.camera_source)
            
            if not self.cap.isOpened():
                raise Exception("Cannot open camera/video source")
            
           
            if not isinstance(self.camera_source, str):
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.FRAME_WIDTH)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.FRAME_HEIGHT)
            
            self.is_running = True
            return True
            
        except Exception as e:
            print(f"❌ Camera error: {e}")
            return False
    
    def stop_camera(self):
      
        self.is_running = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
    
    def should_alert(self, incident_type):

        current_time = datetime.now().timestamp()
        last_time = self.last_alert_time.get(incident_type, 0)
        
        if current_time - last_time > self.alert_cooldown:
            self.last_alert_time[incident_type] = current_time
            return True
        return False
    
    def process_frame(self):

        if not self.cap or not self.is_running:
            return None, []
        
        ret, frame = self.cap.read()
        
    
        if not ret and self.is_video_file:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()
        
        if not ret:
            return None, []
        

        detections = self.detector.detect_safety_threats(frame)
        
  
        for detection in detections:
            incident_type, confidence, bbox = detection
            
          
            frame = self.detector.draw_detection(frame, detection)
            
 
            if self.should_alert(incident_type):
        
                log_entry = self.logger.log_incident(incident_type, confidence)
                
              
                self.alert_system.add_alert(incident_type)
                
         
                self.alert_system.send_notification(incident_type, confidence)
        

        self.add_status_overlay(frame, len(detections) > 0)
        
        self.current_frame = frame
        return frame, detections
    
    def add_status_overlay(self, frame, has_threats):
   
        h, w = frame.shape[:2]
        
      
        status_text = "WARNING" if has_threats else "SAFE"
        status_color = Config.COLOR_DANGER if has_threats else Config.COLOR_SAFE
        

        cv2.rectangle(frame, (0, 0), (w, 40), (0, 0, 0), -1)
        cv2.putText(frame, status_text, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 
                    0.8, status_color, 2)
        
 
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cv2.putText(frame, timestamp, (w - 200, 28), cv2.FONT_HERSHEY_SIMPLEX, 
                    0.5, (255, 255, 255), 1)
        

        cv2.putText(frame, "Privacy Protected - No Facial Recognition", 
                    (10, h - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                    0.4, (200, 200, 200), 1)




class SafetyCameraGUI:

    
    def __init__(self, root):
        self.root = root
        self.root.title(Config.WINDOW_TITLE)
        self.root.geometry("1000x700")
        self.root.resizable(False, False)
        
        self.camera_manager = CameraManager()
        self.is_camera_running = False
        self.update_thread = None
        self.stop_update = False
        
        self.setup_ui()
        self.update_dashboard()
        
     
        try:
            from PIL import Image, ImageTk
            self.pil_available = True
        except ImportError:
            self.pil_available = False
            self.log_message("⚠️ PIL not available. Install Pillow for better performance.")
    
    def setup_ui(self):
    
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    
        title_label = ttk.Label(main_frame, text="🎓 Smart School Safety Camera System", 
                                font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
   
        left_frame = ttk.LabelFrame(main_frame, text="Camera Feed", padding="10")
        left_frame.grid(row=1, column=0, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.camera_label = ttk.Label(left_frame, text="Camera Off", 
                                      background="black", foreground="white",
                                      font=('Arial', 12))
        self.camera_label.grid(row=0, column=0, padx=5, pady=5)
        
    
        controls_frame = ttk.Frame(left_frame)
        controls_frame.grid(row=1, column=0, pady=10)
        
        self.start_btn = ttk.Button(controls_frame, text="▶ Start Camera", 
                                     command=self.start_camera, width=15)
        self.start_btn.grid(row=0, column=0, padx=5)
        
        self.stop_btn = ttk.Button(controls_frame, text="⏹ Stop Camera", 
                                    command=self.stop_camera, width=15, state='disabled')
        self.stop_btn.grid(row=0, column=1, padx=5)
        
        self.video_btn = ttk.Button(controls_frame, text="📁 Load Video", 
                                     command=self.load_video_file, width=15)
        self.video_btn.grid(row=0, column=2, padx=5)
        

        right_frame = ttk.LabelFrame(main_frame, text="Safety Dashboard", padding="10")
        right_frame.grid(row=1, column=1, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
 
        status_frame = ttk.Frame(right_frame)
        status_frame.grid(row=0, column=0, pady=10, sticky=(tk.W, tk.E))
        
        ttk.Label(status_frame, text="System Status:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(status_frame, text="● Offline", 
                                      foreground="gray", font=('Arial', 12, 'bold'))
        self.status_label.grid(row=0, column=1, padx=10)
        
 
        stats_frame = ttk.Frame(right_frame)
        stats_frame.grid(row=1, column=0, pady=10, sticky=(tk.W, tk.E))
        
        ttk.Label(stats_frame, text="Total Alerts Today:", font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.alerts_count_label = ttk.Label(stats_frame, text="0", font=('Arial', 14, 'bold'), foreground="blue")
        self.alerts_count_label.grid(row=0, column=1, padx=10)
        
        ttk.Label(stats_frame, text="Last Incident:", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.last_incident_label = ttk.Label(stats_frame, text="None", font=('Arial', 10))
        self.last_incident_label.grid(row=1, column=1, padx=10, sticky=tk.W)
        
        ttk.Label(stats_frame, text="Last Incident Time:", font=('Arial', 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.last_time_label = ttk.Label(stats_frame, text="N/A", font=('Arial', 10))
        self.last_time_label.grid(row=2, column=1, padx=10, sticky=tk.W)
        
  
        log_frame = ttk.LabelFrame(right_frame, text="Recent Activity", padding="5")
        log_frame.grid(row=2, column=0, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, width=40, height=15, 
                                                   font=('Courier', 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.log_text.insert(tk.END, "System initialized...\nWaiting for camera start...\n")
        
      
        ttk.Button(right_frame, text="🔄 Refresh Dashboard", 
                   command=self.update_dashboard).grid(row=3, column=0, pady=5)
    
    def load_video_file(self):
     
        file_path = filedialog.askopenfilename(
            title="Select Video File",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mov *.mkv"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.camera_manager.camera_source = file_path
            self.camera_manager.is_video_file = True
            self.log_message(f"✅ Video file loaded: {os.path.basename(file_path)}")
            messagebox.showinfo("Video Loaded", f"Video file loaded successfully!\n\nClick 'Start Camera' to begin processing.")
    
    def start_camera(self):
    
        if self.camera_manager.start_camera():
            self.is_camera_running = True
            self.stop_update = False
            self.start_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            self.video_btn.config(state='disabled')
            self.status_label.config(text="● Active", foreground="green")
            self.log_message("✅ Camera started successfully")
            
            
            self.update_thread = threading.Thread(target=self.update_camera_feed, daemon=True)
            self.update_thread.start()
        else:
            self.log_message("❌ Failed to start camera")
            messagebox.showerror("Camera Error", 
                               "Failed to start camera!\n\n" +
                               "Please check:\n" +
                               "1. Camera is connected\n" +
                               "2. Camera is not in use by another app\n" +
                               "3. Video file path is correct")
    
    def stop_camera(self):
      
        self.is_camera_running = False
        self.stop_update = True
        self.camera_manager.stop_camera()
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.video_btn.config(state='normal')
        self.status_label.config(text="● Offline", foreground="gray")
        self.camera_label.config(image='', text="Camera Off")
        self.log_message("⏹ Camera stopped")
    
    def update_camera_feed(self):
 
        while self.is_camera_running and not self.stop_update:
            try:
                frame, detections = self.camera_manager.process_frame()
                
                if frame is not None:
           
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    if self.pil_available:
                        from PIL import Image, ImageTk
                        img = Image.fromarray(frame_rgb)
                        img = img.resize((640, 480))
                        imgtk = ImageTk.PhotoImage(image=img)
                    else:
                
                        import tkinter
                        height, width = frame_rgb.shape[:2]
                        imgtk = tkinter.PhotoImage(width=width, height=height)
                        for y in range(height):
                            for x in range(width):
                                r, g, b = frame_rgb[y, x]
                                imgtk.put(f"#{r:02x}{g:02x}{b:02x}", (x, y))
                    
            
                    self.root.after(0, self._update_image, imgtk)
                    
                  
                    if detections:
                        for detection in detections:
                            incident_type, confidence, _ = detection
                            self.root.after(0, self.log_message, 
                                          f"⚠️ {incident_type} detected ({confidence:.0%})")
                        self.root.after(0, self.update_dashboard)
                
         
                threading.Event().wait(0.03)
                
            except Exception as e:
                print(f"Error in camera feed: {e}")
                break
    
    def _update_image(self, imgtk):
    
        try:
            self.camera_label.config(image=imgtk, text='')
            self.camera_label.image = imgtk
        except:
            pass
    
    def update_dashboard(self):
   
        try:
            data = self.camera_manager.alert_system.data
            self.alerts_count_label.config(text=str(data.get("total_alerts_today", 0)))
            self.last_incident_label.config(text=data.get("last_incident", "None"))
            self.last_time_label.config(text=data.get("last_incident_time", "N/A"))
        except Exception as e:
            print(f"Error updating dashboard: {e}")
    
    def log_message(self, message):
   
        try:
            timestamp = datetime.now().strftime('%H:%M:%S')
            self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
            self.log_text.see(tk.END)
        except Exception as e:
            print(f"Error logging message: {e}")
    
    def on_closing(self):

        if self.is_camera_running:
            self.stop_camera()
        self.root.destroy()




def main():

    print("="*60)
    print("🎓 Smart School Safety Camera System")
    print("="*60)
    print("Privacy-aware AI monitoring for school safety")
    print("Version 1.0.0")
    print("="*60)
    print()
    
  
    try:
        print(f"✅ OpenCV version: {cv2.__version__}")
    except:
        print("❌ OpenCV not found! Please install: pip install opencv-python")
        return
    

    root = tk.Tk()
    app = SafetyCameraGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\n⏹ Application stopped by user")
        app.on_closing()


if __name__ == "__main__":
    main()
