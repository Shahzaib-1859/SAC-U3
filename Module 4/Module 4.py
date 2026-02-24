"""
OOP PRINCIPLES:

Abstraction: Classes hide complex implementation details behind simple interfaces.
MonitorRecord is an abstract base class that defines the common structure shared by
all monitoring records — patient_name, timestamp, and get_summary() — without being
instantiated directly. Subclasses expose a clean interface without revealing internal logic.

Encapsulation: Data and behaviour are bundled within each class. PatientMonitor keeps
all patient vitals, thresholds, and sensor state together.

Alert keeps all event data together.
MonitorRecord bundles the shared fields and enforces a consistent interface.

Generalisation: MonitorRecord is a generalised template (base class) capturing the
attributes and behaviour common to every type of monitoring record. 

Alert andPatientMonitor specialise this template by adding their own specific fields and
overriding get_summary() with relevant details.

Inheritance: Alert and PatientMonitor both inherit from MonitorRecord.

They reuse __init__ (patient_name, timestamp) and the timestamp formatting helper
from the parent class without rewriting them. 

Each subclass only defines the fields and behaviour unique to it, and overrides get_summary() to return a type-specific
description. 

MonitorApp implicitly inherits from Python's base object class.

PROGRAMMING APPROACH:

OOP is used because:

- Each monitoring record is naturally modelled as an object with its own data and behaviour.

- Inheritance removes duplication: patient_name and timestamp are written once in
  MonitorRecord and reused by both Alert and PatientMonitor.

- Persistent state (patients, alerts, GUI widgets) requires shared access across methods.

- Encapsulation keeps GUI logic and data management organised within one class.

DATA TYPES:

Strings: Store patient names, alert types, notes, status labels, and formatted timestamps
(human-readable and compatible with Treeview display).

Integers: Store heart rate and SpO₂ values, safety thresholds, and random simulation values.

Boolean: sensor_active tracks whether a SpO₂ sensor is connected or disconnected.

Datetime: Enables reliable timestamp generation, sorting by time, and consistent formatting.

DATA STRUCTURES:

Lists: Three lists (patients, alerts, resolved_alerts) provide dynamic sizing,
easy iteration for table display, and simple index-based removal for resolving alerts.
Each list stores a distinct type of MonitorRecord subclass object.
"""

import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import random
import datetime


# BASE CLASS — MonitorRecord
# Generalisation : Defines the common template shared by ALL monitoring records.
# Abstraction : Exposes patient_name, timestamp, and get_summary() interface
#                  without revealing internal structure to the rest of the program.
# Encapsulation : Bundles the two fields common to every record type together.

class MonitorRecord:
    """
    Generalised base class representing any record produced by the monitoring system.

    Generalisation : Captures the attributes and behaviour shared by ALL record types
                     (patient_name and timestamp). Subclasses specialise this template
                     by adding their own fields and overriding get_summary().
    Abstraction    : Hides internal field storage; callers use .patient_name,
                     .formatted_time(), and .get_summary() without knowing internals.
    Encapsulation  : Bundles patient_name and timestamp together as one unit.
    """

    def __init__(self, patient_name):
        """
        Constructor stores the two fields common to every monitoring record.
        Inherited by Alert and PatientMonitor — written once, reused twice.
        Timestamp auto-generated at creation time for accurate record-keeping.
        """
        self.patient_name = patient_name
        self.timestamp = datetime.datetime.now()

    def formatted_time(self):
        """
        Returns the timestamp as an HH:MM:SS string for Treeview display.
        Defined once in base class; inherited by both subclasses without modification.
        """
        return self.timestamp.strftime("%H:%M:%S")

    def get_summary(self):
        """
        Returns a human-readable summary string for this record.
        Overridden by each subclass to return type-specific details.
        Base implementation provides a generic fallback.
        """
        return f"Record for {self.patient_name} at {self.formatted_time()}"


# SUBCLASS 1 — Alert
# Inheritance: inherits __init__ (patient_name, timestamp), formatted_time()
#              and get_summary() from MonitorRecord.
# Adds alert_type and notes; overrides get_summary().

class Alert(MonitorRecord):
    """
    Represents a single monitoring alert event.

    Inheritance    : Inherits patient_name, timestamp, and formatted_time() from
                     MonitorRecord. Only get_summary() is overridden; all other
                     shared behaviour is reused directly from the parent.
    Abstraction    : Simplifies alert management — callers use get_summary() without
                     knowing how the description is built.
    Encapsulation  : Bundles alert_type and notes with the inherited patient/timestamp
                     fields as one cohesive unit.
    """

    def __init__(self, alert_type, patient_name, notes=""):
        """
        Calls super().__init__() to set patient_name and timestamp via MonitorRecord.
        Only alert_type and notes are unique to Alert — no duplication of shared fields.
        """
        # Inheritance: delegate shared field initialisation to parent constructor
        super().__init__(patient_name)
        self.alert_type = alert_type
        self.notes = notes

    def get_summary(self):
        """
        Returns an alert-specific summary string.
        Overrides MonitorRecord.get_summary() with relevant alert details.
        """
        return f"{self.alert_type} alert for {self.patient_name}: {self.notes}"


# SUBCLASS 2 — PatientMonitor
# Inheritance: inherits __init__ (patient_name, timestamp), formatted_time()
#              and get_summary() from MonitorRecord.
#              Adds vitals, thresholds, sensor state; overrides get_summary().

class PatientMonitor(MonitorRecord):
    """
    Represents all monitoring data for a single patient.

    Inheritance    : Inherits patient_name, timestamp, and formatted_time() from
                     MonitorRecord. Only get_summary() is overridden; shared fields
                     are not re-declared.
    Abstraction    : Unifies all patient monitoring aspects into one coherent object.
    Encapsulation  : Bundles vitals, safety thresholds, sensor state, and status
                     together with the inherited patient/timestamp fields.
    Generalisation : Works as a reusable template for any patient with customisable
                     thresholds — not hardcoded to specific values.

    Data types: Strings (name/status), Integers (vitals/thresholds), Boolean (sensor).
    """

    def __init__(self, name, max_hr, min_spo2):
        """
        Calls super().__init__() to set patient_name and timestamp via MonitorRecord.
        Adds vitals and threshold fields unique to PatientMonitor.
        Defaults (HR=70, SpO₂=98, Normal status) prevent false alarms before first reading.
        """
        # Inheritance: delegate shared field initialisation to parent constructor
        super().__init__(name)
        self.name = name          # Alias for patient_name for readability in display code
        self.max_hr = max_hr
        self.min_spo2 = min_spo2
        self.current_hr = 70
        self.current_spo2 = 98
        self.status = "Normal"
        self.sensor_active = True
        self.last_updated = self.formatted_time()  # Reuse inherited method

    def get_summary(self):
        """
        Returns a patient-specific summary string showing current vitals and status.
        Overrides MonitorRecord.get_summary() with relevant patient monitor details.
        """
        return f"{self.name} — HR: {self.current_hr} bpm | SpO₂: {self.current_spo2}% | {self.status}"


# MAIN APPLICATION CLASS — MonitorApp
# Encapsulation: Bundles patients, alerts, resolved_alerts lists and all GUI
#                widgets and methods within one class.
# Abstraction  : Hides file parsing, simulation, and sorting logic behind buttons.

class MonitorApp:
    """
    Main application class coordinating GUI and monitoring logic.

    Abstraction    : Hides GUI complexity and data management behind a simple interface.
    Encapsulation  : GUI construction, data storage, and business logic are all
                     contained within this single class.

    Data structures:
    - self.patients        : list of PatientMonitor objects (MonitorRecord subclass)
    - self.alerts          : list of Alert objects (MonitorRecord subclass)
    - self.resolved_alerts : list of resolved Alert objects moved from self.alerts

    GUI: Tkinter chosen for no external dependencies and platform-native styling.
    """

    def __init__(self, root):
        """
        Initialises application with window setup and three empty lists.
        All three lists store MonitorRecord subclass objects.
        """
        self.root = root
        self.root.title("Heart and SpO₂ Monitoring System")
        self.root.geometry("1100x800")
        self.root.configure(bg="#f0f2f5")

        # Three lists for distinct record types — all store MonitorRecord subclass objects
        self.patients = []           # List of PatientMonitor objects
        self.alerts = []             # List of active Alert objects
        self.resolved_alerts = []    # List of resolved Alert objects

        self.setup_styles()
        self.build_gui()

    def setup_styles(self):
        """Configure ttk styling with clean theme and custom Treeview appearance."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="white", fieldbackground="white", rowheight=30)
        style.map("Treeview", background=[('selected', '#3498db')])

    def build_gui(self):
        """
        Constructs main interface with header and three-tab layout (Heart, SpO₂, Alerts).
        """
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill="x")

        tk.Label(
            header_frame,
            text="Automated Heart and SpO₂ Monitoring System",
            font=("Arial", 22, "bold"),
            fg="white",
            bg="#2c3e50"
        ).pack(side="left", pady=20, padx=20)

        tk.Button(
            header_frame,
            text="❓ Help",
            command=self.show_help,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15
        ).pack(side="right", padx=20, pady=20)

        self.tabs = ttk.Notebook(self.root)
        self.hr_tab = tk.Frame(self.tabs, bg="#ecf0f1")
        self.spo2_tab = tk.Frame(self.tabs, bg="#ecf0f1")
        self.alert_tab = tk.Frame(self.tabs, bg="#fdf2f2")

        self.tabs.add(self.hr_tab, text=" Heart Monitor ")
        self.tabs.add(self.spo2_tab, text=" SpO₂ Monitor ")
        self.tabs.add(self.alert_tab, text=" Alert History ")

        self.tabs.pack(expand=True, fill="both", padx=10, pady=10)

        self.build_hr_tab()
        self.build_spo2_tab()
        self.build_alert_tab()

    def show_help(self):
        """Display user instructions in a modal dialog."""
        help_text = (
            "How to use the Monitoring System:\n\n"
            "1. HEART MONITOR TAB:\n"
            "   • Click 'Add Patient' to enter a name and set safety limits.\n"
            "   • Click 'Start Simulation' to generate random vitals and check for alerts.\n\n"
            "2. SpO₂ MONITOR TAB:\n"
            "   • View oxygen levels for all patients.\n"
            "   • Select a patient in the table and click 'Toggle Sensor' to simulate sensor disconnection.\n\n"
            "3. ALERT HISTORY TAB:\n"
            "   • View all Active Alerts triggered by high Heart Rate or low SpO₂.\n"
            "   • Use the filters at the top to search for specific patients or alert types.\n"
            "   • Select an active alert and click 'Mark as Resolved' to move it to history.\n\n"
            "Note: Alerts are color-coded in RED in the monitoring tables for quick identification."
        )
        messagebox.showinfo("User Instructions", help_text)

    def build_hr_tab(self):
        """
        Constructs heart rate monitoring tab with controls and data table.
        Treeview displays patient vitals; 'alert' tag applies red row highlighting.
        """
        top_frame = tk.LabelFrame(
            self.hr_tab,
            text=" Controls ",
            bg="#ecf0f1",
            font=("Arial", 10, "bold")
        )
        top_frame.pack(fill="x", padx=20, pady=15)

        tk.Button(
            top_frame,
            text="✨ Add Patient",
            command=self.add_patient_stepped,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            width=15
        ).pack(side="left", padx=20, pady=10)

        tk.Button(
            top_frame,
            text="▶ Start Simulation",
            command=self.run_simulation,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            width=15
        ).pack(side="left", padx=20, pady=10)

        self.hr_tree = ttk.Treeview(
            self.hr_tab,
            columns=("Name", "HR", "Max HR", "Status", "Updated"),
            show="headings"
        )

        for col in ("Name", "HR", "Max HR", "Status", "Updated"):
            self.hr_tree.heading(col, text=col)
            self.hr_tree.column(col, anchor="center")

        self.hr_tree.tag_configure('alert', background="#ffcccc")
        self.hr_tree.pack(fill="both", expand=True, padx=20, pady=10)

    def build_spo2_tab(self):
        """
        Constructs SpO₂ monitoring tab. Structure mirrors HR tab for consistency.
        """
        top_frame = tk.LabelFrame(
            self.spo2_tab,
            text=" Sensor Management ",
            bg="#ecf0f1",
            font=("Arial", 10, "bold")
        )
        top_frame.pack(fill="x", padx=20, pady=15)

        tk.Button(
            top_frame,
            text="⚙ Toggle Sensor",
            command=self.toggle_sensor,
            bg="#9b59b6",
            fg="white",
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=20, pady=10)

        self.spo2_tree = ttk.Treeview(
            self.spo2_tab,
            columns=("Name", "SpO2", "Sensor", "Status", "Updated"),
            show="headings"
        )

        for col in ("Name", "SpO2", "Sensor", "Status", "Updated"):
            self.spo2_tree.heading(col, text=col)
            self.spo2_tree.column(col, anchor="center")

        self.spo2_tree.tag_configure('alert', background="#ffcccc")
        self.spo2_tree.pack(fill="both", expand=True, padx=20, pady=10)

    def build_alert_tab(self):
        """
        Constructs alert management tab with filters and dual tables (active/resolved).
        """
        filter_frame = tk.LabelFrame(
            self.alert_tab,
            text=" Search & Filter ",
            bg="#fdf2f2",
            font=("Arial", 10, "bold")
        )
        filter_frame.pack(fill="x", padx=20, pady=15)

        tk.Label(filter_frame, text="Patient:", bg="#fdf2f2").grid(row=0, column=0, padx=5)
        self.patient_filter_combo = ttk.Combobox(filter_frame, values=["All"], state="readonly", width=15)
        self.patient_filter_combo.set("All")
        self.patient_filter_combo.grid(row=0, column=1)

        tk.Label(filter_frame, text="Alert Type:", bg="#fdf2f2").grid(row=0, column=2)
        self.type_filter_combo = ttk.Combobox(filter_frame, values=["All", "Low SpO₂", "High HR"], state="readonly", width=12)
        self.type_filter_combo.set("All")
        self.type_filter_combo.grid(row=0, column=3)

        tk.Label(filter_frame, text="Sort By:", bg="#fdf2f2").grid(row=0, column=4)
        self.time_filter_combo = ttk.Combobox(filter_frame, values=["Latest First", "Earliest First"], state="readonly", width=15)
        self.time_filter_combo.set("Latest First")
        self.time_filter_combo.grid(row=0, column=5)

        tk.Button(filter_frame, text="Apply Filter", command=self.update_alerts_view, bg="#e74c3c", fg="white").grid(row=0, column=6, padx=20)

        tk.Label(self.alert_tab, text="⚠️ ACTIVE ALERTS", fg="#c0392b", bg="#fdf2f2", font=("Arial", 12, "bold")).pack()

        self.alert_tree = ttk.Treeview(self.alert_tab, columns=("Time", "Patient", "Type", "Notes"), show='headings')
        for col in ("Time", "Patient", "Type", "Notes"):
            self.alert_tree.heading(col, text=col)
        self.alert_tree.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Button(self.alert_tab, text="✓ Mark Selected Alert as Resolved", command=self.resolve_alert, bg="#2c3e50", fg="white", font=("Arial", 10, "bold")).pack(pady=10)

        tk.Label(self.alert_tab, text="Resolved History", fg="#7f8c8d", bg="#fdf2f2", font=("Arial", 10, "italic")).pack()

        self.resolved_tree = ttk.Treeview(self.alert_tab, columns=("Time", "Patient", "Type", "Notes"), show='headings')
        for col in ("Time", "Patient", "Type", "Notes"):
            self.resolved_tree.heading(col, text=col)
        self.resolved_tree.pack(fill="both", expand=True, padx=20, pady=10)

    def update_patient_dropdown(self):
        """
        Refreshes patient filter dropdown with current patient roster.
        Iterates over PatientMonitor objects (MonitorRecord subclass) to extract names.
        """
        names = ["All"] + [p.name for p in self.patients]
        self.patient_filter_combo['values'] = names

    def add_patient_stepped(self):
        """
        Multi-step patient registration with validation (name, max HR 120-200, min SpO₂ 80-99).
        Creates a PatientMonitor object (MonitorRecord subclass) and adds it to self.patients.

        Name validation: existence check (not empty) and type check (letters and spaces only).
        HR validation: range check (120-200 bpm).
        SpO₂ validation: range check (80-99%).
        All inputs use while loops to re-prompt on invalid input rather than closing the dialog.
        """
        # Existence check + type check: name must not be empty and contain only letters/spaces
        while True:
            name = simpledialog.askstring("Name", "Enter patient's name:")
            if name is None:
                # User pressed Cancel — exit registration entirely
                return
            if name.strip() and name.replace(" ", "").isalpha():
                name = name.strip()
                break
            messagebox.showerror("Invalid", "Name must contain only letters and spaces. Please try again.")

        # Range check: max safe heart rate must be between 120 and 200 bpm
        hr = 0
        while not (120 <= hr <= 200):
            hr = simpledialog.askinteger("Max HR", "Enter max safe HR (120 - 200):")
            if hr is None: return
            if not (120 <= hr <= 200):
                messagebox.showerror("Error", f"{hr} is out of range.")

        # Range check: minimum safe SpO₂ must be between 80 and 99%
        spo2 = 0
        while not (80 <= spo2 < 100):
            spo2 = simpledialog.askinteger("Min SpO₂", "Enter min safe SpO₂ (80 - 99):")
            if spo2 is None: return
            if not (80 <= spo2 < 100):
                messagebox.showerror("Error", f"{spo2}% is out of range.")

        # Instantiate PatientMonitor (MonitorRecord subclass) and add to patients list
        new_patient = PatientMonitor(name, hr, spo2)
        self.patients.append(new_patient)
        self.update_patient_dropdown()
        self.refresh_views()

        # get_summary() called polymorphically on PatientMonitor (MonitorRecord subclass).
        # Returns a patient-specific vitals summary — confirms registered details to the user.
        # Demonstrates get_summary() in active use: same method call, subclass-specific output.
        messagebox.showinfo("Patient Registered", f"Patient successfully added:\n\n{new_patient.get_summary()}")

    def run_simulation(self):
        """
        Generates random vitals (HR 60-210, SpO₂ 75-100) for each PatientMonitor object,
        checks thresholds, and creates Alert objects (MonitorRecord subclass) when breached.
        Updates patient status and refreshes all display tables.
        """
        if not self.patients:
            messagebox.showwarning("Warning", "Add a patient first!")
            return

        for p in self.patients:
            p.current_hr = random.randint(60, 210)
            p.last_updated = datetime.datetime.now().strftime("%H:%M:%S")
            p.status = "Normal"

            if p.sensor_active:
                p.current_spo2 = random.randint(75, 100)
                if p.current_spo2 < p.min_spo2:
                    p.status = "Low O₂ Alert"
                    # Instantiate Alert (MonitorRecord subclass) and append to alerts list
                    self.alerts.append(Alert("Low SpO₂", p.name, f"Oxygen at {p.current_spo2}%"))
            else:
                p.current_spo2 = "OFF"

            if p.current_hr > p.max_hr:
                p.status = "High HR Alert" if p.status == "Normal" else "Critical Alert"
                # Instantiate Alert (MonitorRecord subclass) and append to alerts list
                self.alerts.append(Alert("High HR", p.name, f"HR = {p.current_hr} BPM"))

        self.refresh_views()

    def toggle_sensor(self):
        """
        Toggles sensor_active boolean for the selected PatientMonitor object.
        Inverts the boolean — True becomes False (sensor off) and vice versa.
        """
        selected = self.spo2_tree.selection()
        if not selected:
            messagebox.showinfo("Info", "Select a patient first.")
            return

        patient_name = self.spo2_tree.item(selected[0])['values'][0]

        for p in self.patients:
            if p.name == patient_name:
                p.sensor_active = not p.sensor_active

        self.refresh_views()

    def refresh_views(self):
        """
        Clears and rebuilds all three Treeview tables from current data.
        Uses inherited formatted_time() and patient_name from MonitorRecord subclass objects.
        Applies 'alert' tag for red row highlighting when status contains 'Alert'.
        """
        # Rebuild Heart Rate table from PatientMonitor objects
        self.hr_tree.delete(*self.hr_tree.get_children())
        for p in self.patients:
            tag = 'alert' if "Alert" in p.status else ''
            self.hr_tree.insert(
                "", "end",
                values=(p.name, p.current_hr, p.max_hr, p.status, p.last_updated),
                tags=(tag,)
            )

        # Rebuild SpO₂ table from PatientMonitor objects
        self.spo2_tree.delete(*self.spo2_tree.get_children())
        for p in self.patients:
            tag = 'alert' if "Alert" in p.status else ''
            sensor = "ON" if p.sensor_active else "OFF"
            display_spo2 = f"{p.current_spo2}%" if p.current_spo2 != "OFF" else "OFF"
            self.spo2_tree.insert(
                "", "end",
                values=(p.name, display_spo2, sensor, p.status, p.last_updated),
                tags=(tag,)
            )

        self.update_alerts_view()

    def update_alerts_view(self):
        """
        Applies patient/type filters and timestamp sort to Alert objects (MonitorRecord subclass),
        then populates both active and resolved alert Treeview tables.
        Uses inherited formatted_time() method on each Alert for consistent display.
        """
        self.alert_tree.delete(*self.alert_tree.get_children())

        name_filter = self.patient_filter_combo.get()
        type_search = self.type_filter_combo.get()
        time_sort = self.time_filter_combo.get()

        # Filter Alert objects using inherited patient_name and Alert-specific alert_type
        filtered = [
            a for a in self.alerts
            if (name_filter == "All" or a.patient_name == name_filter)
            and (type_search == "All" or a.alert_type == type_search)
        ]

        # Sort by inherited timestamp attribute — lower = earlier, reverse = latest first
        filtered.sort(key=lambda x: x.timestamp, reverse=(time_sort == "Latest First"))

        for a in filtered:
            # formatted_time() inherited from MonitorRecord — used here on Alert objects
            self.alert_tree.insert("", "end", values=(a.formatted_time(), a.patient_name, a.alert_type, a.notes))

        # Rebuild resolved alerts table
        self.resolved_tree.delete(*self.resolved_tree.get_children())
        for a in self.resolved_alerts:
            self.resolved_tree.insert("", "end", values=(a.formatted_time(), a.patient_name, a.alert_type, a.notes))

    def resolve_alert(self):
        """
        Moves selected Alert object from self.alerts to self.resolved_alerts.
        Matches by formatted_time() (inherited from MonitorRecord) and patient_name.
        Calls get_summary() on the resolved Alert (MonitorRecord subclass) to confirm
        which alert was closed — same method call as add_patient_stepped, different
        subclass, different output (polymorphism in action).
        """
        selected = self.alert_tree.selection()
        if selected:
            row_data = self.alert_tree.item(selected[0])["values"]
            for i, a in enumerate(self.alerts):
                # Use inherited formatted_time() and patient_name for matching
                if a.formatted_time() == row_data[0] and a.patient_name == row_data[1]:
                    resolved = self.alerts.pop(i)
                    self.resolved_alerts.append(resolved)

                    # get_summary() called polymorphically on Alert (MonitorRecord subclass).
                    # Returns an alert-specific description — confirms to the user exactly
                    # which alert was resolved. Same method name as PatientMonitor.get_summary()
                    # but returns alert-type details, demonstrating polymorphism.
                    messagebox.showinfo("Alert Resolved", f"The following alert has been resolved:\n\n{resolved.get_summary()}")
                    break
            self.update_alerts_view()


if __name__ == "__main__":
    """
    Entry point — instantiates tk.Tk() root window and MonitorApp, then starts event loop.
    """
    root = tk.Tk()
    app = MonitorApp(root)
    root.mainloop()