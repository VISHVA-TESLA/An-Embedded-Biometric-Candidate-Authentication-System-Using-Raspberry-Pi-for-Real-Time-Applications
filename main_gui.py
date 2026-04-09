import customtkinter as ctk
from tkinter import messagebox
from authenticate import authenticate_candidate
from link_booklet import link_booklet
from enter_marks import export_results
from datetime import date
import threading

SUBJECT_NAME = 'Data Structures'
SUBJECT_CODE = 'CS301'
EXAM_DATE = str(date.today())

# Set global modern aesthetics
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class BiometricApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title('Biometric Exam System')
        self.geometry('850x550')
        self.resizable(False, False)

        self.verified_candidate = None
        self.is_scanning = False

        self._build_ui()

    def _build_ui(self):
        # Configure layout grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Main Container Frame
        self.main_frame = ctk.CTkFrame(self, corner_radius=20, fg_color="transparent")
        self.main_frame.grid(row=0, column=0, padx=40, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)

        # Stunning Header Title
        self.header_label = ctk.CTkLabel(
            self.main_frame,
            text='Biometric Verification Node',
            font=ctk.CTkFont(family="Inter", size=32, weight="bold")
        )
        self.header_label.grid(row=0, column=0, pady=(10, 5))

        # Vibrant Status Label
        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text='Ready. Place finger to begin.',
            text_color="#00d4ff",
            font=ctk.CTkFont(family="Inter", size=16)
        )
        self.status_label.grid(row=1, column=0, pady=(0, 20))

        # Modern Info Panel with depth
        self.info_frame = ctk.CTkFrame(self.main_frame, corner_radius=15)
        self.info_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        
        self.info_frame.grid_columnconfigure(0, weight=1)
        self.info_frame.grid_columnconfigure(1, weight=1)

        self.name_var = ctk.StringVar(value='Name: ---')
        self.reg_var = ctk.StringVar(value='Reg No: ---')
        self.sub_var = ctk.StringVar(value=f'Subject: {SUBJECT_NAME} ({SUBJECT_CODE})')
        self.date_var = ctk.StringVar(value=f'Date: {EXAM_DATE}')

        # Left Column Details
        ctk.CTkLabel(self.info_frame, textvariable=self.name_var, font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, sticky="w", padx=30, pady=(20, 10))
        ctk.CTkLabel(self.info_frame, textvariable=self.reg_var, font=ctk.CTkFont(size=14)).grid(row=1, column=0, sticky="w", padx=30, pady=(0, 20))

        # Right Column Details
        ctk.CTkLabel(self.info_frame, textvariable=self.sub_var, font=ctk.CTkFont(size=15)).grid(row=0, column=1, sticky="e", padx=30, pady=(20, 10))
        ctk.CTkLabel(self.info_frame, textvariable=self.date_var, font=ctk.CTkFont(size=15)).grid(row=1, column=1, sticky="e", padx=30, pady=(0, 20))

        # Polished Actions Panel
        self.action_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.action_frame.grid(row=3, column=0, pady=30, sticky="ew")
        self.action_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Large Interactive Scanning Button
        self.scan_btn = ctk.CTkButton(
            self.action_frame,
            text='Scan Fingerprint',
            font=ctk.CTkFont(size=15, weight="bold"),
            height=50,
            corner_radius=10,
            command=self.do_authenticate
        )
        self.scan_btn.grid(row=0, column=0, padx=15)

        # Styled Entry Input
        self.barcode_entry = ctk.CTkEntry(
            self.action_frame,
            placeholder_text='Scan booklet barcode',
            font=ctk.CTkFont(size=14),
            height=50,
            width=230,
            corner_radius=10,
            border_width=2
        )
        self.barcode_entry.grid(row=0, column=1, padx=15)

        # Distinct Action Button
        self.link_btn = ctk.CTkButton(
            self.action_frame,
            text='Link Booklet',
            font=ctk.CTkFont(size=15, weight="bold"),
            height=50,
            corner_radius=10,
            fg_color="#533483",
            hover_color="#3e2661",
            command=self.do_link
        )
        self.link_btn.grid(row=0, column=2, padx=15)

        # Footer Actions
        self.export_btn = ctk.CTkButton(
            self.main_frame,
            text='Export Assessment Results',
            font=ctk.CTkFont(size=14, weight="bold"),
            height=45,
            corner_radius=8,
            fg_color="#e94560",
            hover_color="#b63449",
            command=self.do_export
        )
        self.export_btn.grid(row=4, column=0, pady=(20, 0))

    def _set_status(self, msg, color='#00d4ff'):
        self.status_label.configure(text=msg, text_color=color)
        self.update()

    def do_authenticate(self):
        if self.is_scanning:
            return

        self.is_scanning = True
        self.scan_btn.configure(state='disabled')
        self._set_status('Scanning fingerprint... Hold steady.', '#f1c40f')

        threading.Thread(target=self._auth_thread, daemon=True).start()

    def _auth_thread(self):
        result, error = authenticate_candidate()
        self.after(0, self._handle_auth_result, result, error)

    def _handle_auth_result(self, result, error):
        self.is_scanning = False
        self.scan_btn.configure(state='normal')

        if result:
            self.verified_candidate = result
            self.name_var.set(f"Name: {result['name']}")
            self.reg_var.set(f"Reg No: {result['reg_no']}")

            self._set_status('Verified ✔ Ready to link booklet', '#2ecc71')
            self.barcode_entry.focus_set()
        else:
            self.verified_candidate = None
            self._set_status(f'Failed • {error}', '#e74c3c')

    def do_link(self):
        if not self.verified_candidate:
            messagebox.showerror('Error', 'Scan fingerprint first.')
            return

        barcode = self.barcode_entry.get().strip()
        if not barcode:
            messagebox.showerror('Error', 'Barcode missing.')
            return

        ok, msg = link_booklet(
            self.verified_candidate['reg_no'],
            barcode,
            SUBJECT_NAME,
            SUBJECT_CODE,
            EXAM_DATE
        )

        if ok:
            self._set_status(msg, '#2ecc71')
            self.verified_candidate = None
            self.name_var.set('Name: ---')
            self.reg_var.set('Reg No: ---')
            self.barcode_entry.delete(0, ctk.END)
        else:
            messagebox.showerror('Link Error', msg)

    def do_export(self):
        export_results()
        messagebox.showinfo('Export', 'Results exported successfully to CSV.')

if __name__ == '__main__':
    app = BiometricApp()
    app.mainloop()
