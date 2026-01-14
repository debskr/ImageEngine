import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk
import io
import threading
import requests
import os
from datetime import datetime
from urllib.parse import quote
import random
import webbrowser

# --- Configuration ---
CONFIG_FILE = "config.txt"

print("--- Script Starting ---")

class ImageGeneratorApp:
    def __init__(self, root_window):
        self.root = root_window
        self.root.title("ImageEngine") # Renamed Title
        self.root.geometry("1080x650") # Slightly increased height for API controls

        # --- Style (Dark Theme) ---
        self.style = ttk.Style()
        try:
            available_themes = self.style.theme_names()
            if 'clam' in available_themes:
                self.style.theme_use('clam')
        except tk.TclError:
            pass

        # --- Colors ---
        BG_COLOR = "#2E2E2E"       
        FG_COLOR = "#EAEAEA"       
        SELECT_BG = "#4A4A4A"      
        SELECT_FG = "#FFFFFF"      
        BORDER_COLOR = "#3C3C3C"   
        ACCENT_COLOR = "#007ACC"   
        BUTTON_FG = "#FFFFFF"
        
        self.root.configure(bg=BG_COLOR)

        # --- Styles ---
        self.style.configure('.', background=BG_COLOR, foreground=FG_COLOR, fieldbackground=SELECT_BG,
                             selectbackground=SELECT_BG, selectforeground=SELECT_FG, borderwidth=1, relief=tk.FLAT)
        self.style.map('.', background=[('active', SELECT_BG), ('disabled', BORDER_COLOR)],
                       foreground=[('disabled', BORDER_COLOR)])
        self.style.configure("TFrame", background=BG_COLOR)
        self.style.configure("TLabel", background=BG_COLOR, foreground=FG_COLOR, font=('Calibri', 10))
        self.style.configure("TButton", background=ACCENT_COLOR, foreground=BUTTON_FG, font=('Helvetica', 10), borderwidth=0)
        self.style.map("TButton", background=[('active', '#005f9e')], foreground=[('disabled', BORDER_COLOR)])
        self.style.configure("Accent.TButton", font=('Helvetica', 10, 'bold'), background="#005f9e", foreground=BUTTON_FG)
        self.style.map("Accent.TButton", background=[('active', ACCENT_COLOR)])
        self.style.configure("TCombobox", fieldbackground=SELECT_BG, background=SELECT_BG, foreground=FG_COLOR,
                             arrowcolor=FG_COLOR, bordercolor=BORDER_COLOR, lightcolor=BG_COLOR, darkcolor=BG_COLOR)
        self.style.map('TCombobox', fieldbackground=[('readonly', SELECT_BG)], selectbackground=[('readonly', SELECT_BG)],
                       selectforeground=[('readonly', SELECT_FG)])
        self.style.configure("TLabelframe", background=BG_COLOR, bordercolor=BORDER_COLOR, relief=tk.GROOVE)
        self.style.configure("TLabelframe.Label", background=BG_COLOR, foreground=ACCENT_COLOR, font=('Helvetica', 11, 'bold'))

        self.pil_image = None 

        # --- Layout ---
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(expand=True, fill=tk.BOTH)
        main_frame.columnconfigure(0, weight=1) 
        main_frame.columnconfigure(1, weight=1) 
        main_frame.rowconfigure(1, weight=1) 

        # --- Controls ---
        controls_frame = ttk.LabelFrame(main_frame, text="Controls", padding="10")
        controls_frame.grid(row=0, column=0, rowspan=2, padx=(0, 10), pady=5, sticky="nsew")
        controls_frame.columnconfigure(0, weight=1)

        # --- API Key Section ---
        api_frame = ttk.Frame(controls_frame)
        api_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        api_frame.columnconfigure(1, weight=1)

        ttk.Label(api_frame, text="API Key:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        
        self.api_key_var = tk.StringVar()
        self.api_entry = ttk.Entry(api_frame, textvariable=self.api_key_var, show="*")
        self.api_entry.grid(row=0, column=1, sticky="ew", padx=(0, 5))
        
        self.info_button = ttk.Button(api_frame, text="Get API Key", command=self.open_api_url, width=12)
        self.info_button.grid(row=0, column=2, sticky="e")
        
        # Load existin API key
        self.load_api_key()

        # 1. Model
        ttk.Label(controls_frame, text="Select Model:").grid(row=1, column=0, sticky="w", pady=(0,5))
        self.model_var = tk.StringVar(value="zimage")
        models = ["zimage", "flux", "turbo"] 
        self.model_combo = ttk.Combobox(controls_frame, textvariable=self.model_var, values=models, state="readonly", width=38)
        self.model_combo.grid(row=2, column=0, sticky="ew", pady=5)

        # 2. Prompt
        ttk.Label(controls_frame, text="Enter your prompt:").grid(row=3, column=0, sticky="w", pady=(10,5))
        self.prompt_text = scrolledtext.ScrolledText(
            controls_frame, wrap=tk.WORD, height=8, width=40, font=('Calibri', 12),
            background=SELECT_BG, foreground=FG_COLOR, insertbackground=FG_COLOR
        )
        self.prompt_text.grid(row=4, column=0, sticky="ew", pady=5)
        self.prompt_text.focus() 

        # 3. Aspect Ratio
        ttk.Label(controls_frame, text="Select Aspect Ratio:").grid(row=5, column=0, sticky="w", pady=(10,5))
        self.aspect_ratio_var = tk.StringVar(value="1:1 (Square)")
        aspect_ratios = ["1:1 (Square)", "16:9 (Landscape)", "4:3 (Landscape)", "9:16 (Portrait)"]
        self.aspect_ratio_combo = ttk.Combobox(controls_frame, textvariable=self.aspect_ratio_var, values=aspect_ratios, state="readonly", width=38)
        self.aspect_ratio_combo.grid(row=6, column=0, sticky="ew", pady=5)
        
        # Buttons
        self.generate_button = ttk.Button(controls_frame, text="Generate Image", command=self.start_generation_thread, style="Accent.TButton")
        self.generate_button.grid(row=8, column=0, sticky="ew", pady=(20,10), ipady=5)

        self.status_label = ttk.Label(controls_frame, text="Ready.", relief=tk.SUNKEN, anchor=tk.W, padding=5)
        self.status_label.grid(row=9, column=0, sticky="sew", pady=(10,0), ipady=3)

        # --- Display ---
        image_display_frame = ttk.LabelFrame(main_frame, text="Generated Image", padding="10")
        image_display_frame.grid(row=0, column=1, rowspan=2, padx=5, pady=5, sticky="nsew")
        image_display_frame.rowconfigure(0, weight=1)
        image_display_frame.columnconfigure(0, weight=1)

        self.image_label = ttk.Label(image_display_frame, anchor=tk.CENTER)
        self.image_label.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        self.save_button = ttk.Button(image_display_frame, text="Save Image Manually", command=self.manual_save_image, state=tk.DISABLED)
        self.save_button.grid(row=1, column=0, sticky="ew", pady=(10,0), ipady=3)
        
        self.status_label.config(text="Ready. Enter Prompt.")

    def _get_dimensions_from_aspect_ratio(self, aspect_ratio_str):
        base_dim = 1024 
        ratio_map = {
            "1:1 (Square)": (base_dim, base_dim),
            "16:9 (Landscape)": (base_dim, int(base_dim * 9 / 16)),
            "4:3 (Landscape)": (base_dim, int(base_dim * 3 / 4)),
            "9:16 (Portrait)": (int(base_dim * 9 / 16), base_dim)
        }
        return ratio_map.get(aspect_ratio_str, (base_dim, base_dim))

    def open_api_url(self):
        webbrowser.open("https://enter.pollinations.ai/")

    def load_api_key(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    key = f.read().strip()
                    self.api_key_var.set(key)
            except Exception as e:
                print(f"Error loading API key: {e}")

    def save_api_key(self):
        key = self.api_key_var.get().strip()
        if key:
            try:
                with open(CONFIG_FILE, "w") as f:
                    f.write(key)
            except Exception as e:
                print(f"Error saving API key: {e}")

    def start_generation_thread(self):
        prompt = self.prompt_text.get("1.0", tk.END).strip()
        selected_model = self.model_var.get()
        api_key = self.api_key_var.get().strip()

        if not prompt:
            messagebox.showwarning("Input Error", "Please enter a prompt.")
            return
        
        if not api_key:
            messagebox.showwarning("API Key Error", "Please enter your Pollinations API Key.")
            return
        
        # Save API key on successful start attempt
        self.save_api_key()

        aspect_ratio_str = self.aspect_ratio_var.get()
        width, height = self._get_dimensions_from_aspect_ratio(aspect_ratio_str)

        self.generate_button.config(state=tk.DISABLED)
        self.save_button.config(state=tk.DISABLED)
        self.status_label.config(text=f"Generating with {selected_model}...")
        self.image_label.config(image='') 

        thread = threading.Thread(target=self.generate_image, args=(prompt, width, height, selected_model, api_key))
        thread.start()

    def generate_image(self, prompt, width, height, model_name, api_key):
        try:
            self.status_label.config(text=f"Sending request to gen.pollinations.ai...")
            print(f"Generating: '{prompt}' ({width}x{height}) Model: {model_name}")

            base_url = "https://gen.pollinations.ai/image/"
            encoded_prompt = quote(prompt)
            
            params = {
                "model": model_name,
                "width": width,
                "height": height,
                "seed": random.randint(0, 1000000),
                "enhance": "false",
                "negative_prompt": "worst quality, blurry",
                "private": "false",
                "nologo": "false",
                "nofeed": "false",
                "safe": "false"
            }
            
            param_str = "&".join([f"{k}={v}" for k, v in params.items()])
            url = f"{base_url}{encoded_prompt}?{param_str}"
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "Pollinations-Python-Client/3.0" 
            }

            print(f"Requesting URL: {url}")
            
            http_response = requests.get(url, headers=headers, timeout=60) 
            http_response.raise_for_status() 
            
            image_bytes = http_response.content
            print("Image data received.")

            if image_bytes:
                self.pil_image = Image.open(io.BytesIO(image_bytes))
                self.auto_save_image(model_name) 

                # Resize for display
                max_w = self.image_label.winfo_width() - 20
                max_h = self.image_label.winfo_height() - 20
                if max_w < 50 or max_h < 50: max_w, max_h = 400, 400

                img_disp = self.pil_image.copy()
                img_disp.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
                
                tk_image = ImageTk.PhotoImage(img_disp)
                self.image_label.config(image=tk_image)
                self.image_label.image = tk_image
                
                self.status_label.config(text="Image generated and auto-saved!")
                self.save_button.config(state=tk.NORMAL)
            else:
                self.status_label.config(text="Failed to obtain image bytes.")

        except Exception as e:
            error_text = f"Error: {e}"
            print(f"{error_text}")
            self.status_label.config(text="Generation Failed.")
            messagebox.showerror("Error", str(e))
        finally:
            if hasattr(self, 'generate_button'): self.generate_button.config(state=tk.NORMAL)

    def auto_save_image(self, model_name):
        if not self.pil_image: return
        outputs_dir = "Outputs"
        if not os.path.exists(outputs_dir): os.makedirs(outputs_dir)
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"{model_name}_{timestamp}.png"
        filepath = os.path.join(outputs_dir, filename)
        try:
            self.pil_image.save(filepath, "PNG")
            print(f"Auto-saved to {filepath}")
        except Exception as e:
            print(f"Auto-save failed: {e}")

    def manual_save_image(self):
        if self.pil_image:
            f = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("All", "*.*")])
            if f: self.pil_image.save(f)

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageGeneratorApp(root)
    root.protocol("WM_DELETE_WINDOW", root.destroy)
    root.mainloop()
