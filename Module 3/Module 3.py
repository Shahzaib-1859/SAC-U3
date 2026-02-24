"""
OOP PRINCIPLES:

Abstraction:

    AlertRecord is an abstract base class that defines the general structure of any alert
    record — name, alert_type, date, notes, and to_tuple() — without being used directly.

    Subclasses provide the concrete implementations. CardiacAlertApp abstracts all file
    loading, validation, sorting, and display logic behind simple button presses; users
    interact with the GUI without knowing any of the internal implementation details.

Encapsulation:

    All alert data and behaviour are bundled inside their respective classes.

    AlertRecord and its subclasses keep their four fields (name, alert_type, date, notes)
    together with the methods that act on them (to_tuple, __str__).

    CardiacAlertApp bundles self.records, all GUI widgets, and every data-handling method
    (load, search, filter, sort, group) inside one cohesive unit, preventing external
    code from directly manipulating the records list or widgets.

Generalisation:

    AlertRecord is a generalised template (base class) that captures the common attributes
    and behaviour shared by every type of alert.

    The three subclasses (LowSpO2Alert, HighHeartRateAlert, IrregularRhythmAlert) each specialise this
    template by overriding get_priority() with their own priority value.

    CardiacAlertApp.update_table() is also a generalised method — it works with any list
    of AlertRecord objects regardless of their specific subtype.

Inheritance:

    LowSpO2Alert, HighHeartRateAlert, and IrregularRhythmAlert all inherit from
    AlertRecord. 
    
    They reuse the __init__, __str__, and to_tuple() methods defined in the
    parent class without needing to rewrite them, and each overrides only get_priority()
    to return their specific priority level.
     
       CardiacAlertApp implicitly inherits from
    Python's base object class.

PROGRAMMING APPROACH:

OOP is used because:

- Each alert in the data file is naturally modelled as an object (AlertRecord subclass)
  with its own data and behaviour, rather than a loose dictionary.

- Inheritance removes code duplication: __init__, __str__, and to_tuple() are written
  once in AlertRecord and reused by all three subclasses.

- The program maintains persistent state (self.records, GUI widgets, filter settings)
  that multiple methods need shared access to.
  
- Encapsulation keeps all GUI logic and data management organised within one class.

DATA TYPES:

Strings: Store all alert information (names, dates, notes, alert types) as text for
display and file storage. All AlertRecord attributes are strings.

Integers: Used for priority values returned by get_priority() and stored in
ALERT_PRIORITY, enabling numeric comparison during sorting.

Booleans: Used for checkbox state (group_by_alert_var) to toggle grouping mode.

DATA STRUCTURES:

Lists: self.records is a list of AlertRecord subclass objects. Lists provide dynamic
sizing, easy iteration for table display, and built-in sorting.

Dictionary (ALERT_PRIORITY): Maps alert type strings to priority integers for O(1)
lookup during validation. Lower numbers = higher priority (1 = most critical).

StringVars / BooleanVar: Tkinter variables linked to GUI widgets for two-way data
binding between display and underlying values.

DATA SOURCE:

Text file (.txt): Comma-separated values. Manual line-by-line parsing chosen over the
csv module to demonstrate string manipulation and validation logic. Each valid parsed
line creates an instance of the appropriate AlertRecord subclass.

VALIDATION TECHNIQUES:

Existence check - Patient name must not be empty or whitespace-only.
Type check - Alert type must exactly match a key in ALERT_PRIORITY.
Format check - Date validated with datetime.strptime() for DD-MM-YY compliance.
Structure check - Each line must contain exactly 4 comma-separated columns.
Header detection-Lines starting with "patient_name" or "name" are automatically skipped.

Rejected records are logged with line numbers and specific error reasons.

SEARCHING AND SORTING ALGORITHMS:

Search : Linear search (list comprehension) with case-insensitive partial  matching on AlertRecord.name. O(n) - acceptable for small datasets.
Filter : List comprehension on AlertRecord.alert_type for exact match.
Sort Priority : list.sort() keyed on AlertRecord.get_priority() - lower integer first.
Sort Name A-Z : list.sort() keyed on AlertRecord.name.lower() ascending.
Sort Name Z-A : list.sort() keyed on AlertRecord.name.lower() reverse=True.
Group by Type : sorted() on AlertRecord.alert_type for alphabetical visual grouping.

"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime


# Alert priority lookup - used for validation and sorting
# Lower integer = higher clinical priority

ALERT_PRIORITY = {
    "High Heart Rate":  1,
    "Low SpO2":         2,
    "Irregular Rhythm": 3,
}


def valid_date(date_str):
    """
    Validates date string against DD-MM-YY format using datetime.strptime().
    Returns True if valid, False otherwise.
    """
    try:
        datetime.strptime(date_str, "%d-%m-%y")
        return True
    except ValueError:
        return False

# BASE CLASS  -  AlertRecord
# Generalisation : Defines the common template for every type of alert record.
# Abstraction    : Callers use .name, .alert_type etc. and to_tuple() without
#                  knowing the internal structure.
# Encapsulation  : Bundles four fields and their methods together as one unit.
class AlertRecord:
    """
    Generalised base class representing a single cardiac alert record.

    Generalisation : Captures attributes and behaviour shared by ALL alert types.
                     Subclasses specialise this template for each specific alert.
    Abstraction    : Exposes a clean interface (attributes + to_tuple) and hides
                     internal field storage from the rest of the program.
    Encapsulation  : Bundles name, alert_type, date, notes and their methods
                     together as one cohesive unit.
    """

    def __init__(self, name, alert_type, date, notes):
        """
        Constructor stores the four fields common to every alert record.
        Inherited by all subclasses - written once, reused three times.
        """
        self.name       = name
        self.alert_type = alert_type
        self.date       = date
        self.notes      = notes

    def get_priority(self):
        """
        Returns the clinical priority integer for this alert type.
        Overridden by each subclass to return its specific priority value.
        Base implementation falls back to ALERT_PRIORITY lookup.
        """
        return ALERT_PRIORITY.get(self.alert_type, 99)

    def to_tuple(self):
        """
        Returns the record's four fields as a tuple for Treeview insertion.
        Generalised - works for every subclass without modification.
        """
        return (self.name, self.alert_type, self.date, self.notes)

    def __str__(self):
        """
        Returns a human-readable string representation of the alert.
        Inherited by all subclasses for consistent debugging output.
        """
        return f"{self.name} | {self.alert_type} | {self.date} | {self.notes}"


# SUBCLASS 1  -  LowSpO2Alert
# Inheritance: inherits __init__, to_tuple, __str__ from AlertRecord.
#              Overrides get_priority() with its own priority value.

class LowSpO2Alert(AlertRecord):
    """
    Specialised alert for low blood oxygen (SpO2) readings.

    Inheritance: Inherits all attributes and methods from AlertRecord.
                 Only get_priority() is overridden - all other behaviour
                 is reused directly from the parent class.
    """

    def get_priority(self):
        """
        Returns priority 2 - Low SpO2 is the second most critical alert type.
        Overrides AlertRecord.get_priority().
        """
        return 2


# SUBCLASS 2  -  HighHeartRateAlert
# Inheritance: inherits __init__, to_tuple, __str__ from AlertRecord.
#              Overrides get_priority() with its own priority value.

class HighHeartRateAlert(AlertRecord):
    """
    Specialised alert for elevated heart rate readings.

    Inheritance: Inherits all attributes and methods from AlertRecord.
                 Only get_priority() is overridden - all other behaviour
                 is reused directly from the parent class.
    """

    def get_priority(self):
        """
        Returns priority 1 - High Heart Rate is the most critical alert type.
        Overrides AlertRecord.get_priority().
        """
        return 1


# SUBCLASS 3  -  IrregularRhythmAlert
# Inheritance: inherits __init__, to_tuple, __str__ from AlertRecord.
#              Overrides get_priority() with its own priority value.

class IrregularRhythmAlert(AlertRecord):
    """
    Specialised alert for detected cardiac arrhythmia.

    Inheritance: Inherits all attributes and methods from AlertRecord.
                 Only get_priority() is overridden - all other behaviour
                 is reused directly from the parent class.
    """

    def get_priority(self):
        """
        Returns priority 3 - Irregular Rhythm is the lowest priority alert type.
        Overrides AlertRecord.get_priority().
        """
        return 3


# Factory function - maps alert_type string to the correct subclass

ALERT_CLASS_MAP = {
    "Low SpO2":         LowSpO2Alert,
    "High Heart Rate":  HighHeartRateAlert,
    "Irregular Rhythm": IrregularRhythmAlert,
}


def create_alert(name, alert_type, date, notes):
    """
    Instantiates and returns the correct AlertRecord subclass based on alert_type.
    Returns None if alert_type is not recognised.
    """
    cls = ALERT_CLASS_MAP.get(alert_type)
    if cls:
        return cls(name, alert_type, date, notes)
    return None


# MAIN APPLICATION CLASS  -  CardiacAlertApp
# Encapsulation : Bundles self.records (list of AlertRecord objects), all GUI
#                 widgets, and every data-handling method within one class.
# Abstraction   : Hides file parsing, validation, sorting logic behind buttons.

class CardiacAlertApp:
    """
    Main application class managing the Cardiac Alert Log GUI and all operations.

    Encapsulation : All alert records, GUI widgets, and methods bundled together.
    Abstraction   : Complex file parsing and validation hidden behind simple buttons.
    """

    def __init__(self, root):
        """
        Constructor initialises GUI layout, styling, and an empty records list.
        self.records stores AlertRecord subclass objects - not raw dictionaries.
        """
        self.root = root
        self.root.title("Module 3: Cardiac Alert Log Manager")
        self.root.geometry("1100x650")
        self.root.configure(bg="#f0f4f7")

        # List of AlertRecord subclass objects - populated by load_alerts()
        self.records = []

        # Configure ttk styling
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame",            background="#f0f4f7")
        style.configure("TLabelframe",       background="#f0f4f7")
        style.configure("TLabelframe.Label", font=("Helvetica", 10, "bold"))
        style.configure("TLabel",            background="#f0f4f7")

        # Two-panel layout
        self.left_panel  = ttk.Frame(root)
        self.left_panel.pack(side=tk.LEFT,  fill=tk.Y,    padx=20, pady=20)
        self.right_panel = ttk.Frame(root)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Input section
        input_group = ttk.LabelFrame(self.left_panel, text=" Patient Details ")
        input_group.pack(fill=tk.X, pady=(0, 20))

        self.patient_name_var = tk.StringVar()
        self.alert_type_var   = tk.StringVar()
        self.date_var         = tk.StringVar()
        self.notes_var        = tk.StringVar()

        ttk.Label(input_group, text="Patient Name:").grid(
            row=0, column=0, padx=10, pady=8, sticky="w")
        ttk.Entry(input_group, textvariable=self.patient_name_var, width=30).grid(
            row=0, column=1, padx=10, pady=8)

        ttk.Label(input_group, text="Alert Type:").grid(
            row=1, column=0, padx=10, pady=8, sticky="w")
        self.alert_dropdown = ttk.Combobox(
            input_group, textvariable=self.alert_type_var, state="readonly", width=27)
        self.alert_dropdown["values"] = list(ALERT_PRIORITY.keys())
        self.alert_dropdown.grid(row=1, column=1, padx=10, pady=8)
        self.alert_dropdown.set("High Heart Rate")

        ttk.Label(input_group, text="Date (DD-MM-YY):").grid(
            row=2, column=0, padx=10, pady=8, sticky="w")
        ttk.Entry(input_group, textvariable=self.date_var, width=30).grid(
            row=2, column=1, padx=10, pady=8)

        ttk.Label(input_group, text="Notes:").grid(
            row=3, column=0, padx=10, pady=8, sticky="w")
        ttk.Entry(input_group, textvariable=self.notes_var, width=30).grid(
            row=3, column=1, padx=10, pady=8)

        # Button panel
        button_group = ttk.LabelFrame(self.left_panel, text=" Control Panel ")
        button_group.pack(fill=tk.X)

        tk.Button(button_group, text="Load Data File", command=self.load_alerts,
                  bg="#2980b9", fg="white", relief="flat").grid(
                  row=0, column=0, padx=5, pady=5, sticky="ew")
        tk.Button(button_group, text="Search Name", command=self.search_records,
                  bg="#2980b9", fg="white", relief="flat").grid(
                  row=0, column=1, padx=5, pady=5, sticky="ew")

        tk.Button(button_group, text="Filter by Alert", command=self.filter_by_alert,
                  bg="#8e44ad", fg="white", relief="flat").grid(
                  row=1, column=0, padx=5, pady=5, sticky="ew")
        tk.Button(button_group, text="Reset Table", command=self.reset_filter,
                  bg="#95a5a6", fg="white", relief="flat").grid(
                  row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(button_group, text="Sorting Options:",
                  font=("Helvetica", 9, "bold")).grid(
                  row=3, column=0, columnspan=2, pady=(10, 0))

        tk.Button(button_group, text="Sort by Critical Priority",
                  command=self.sort_by_priority,
                  bg="#e74c3c", fg="white", relief="flat").grid(
                  row=4, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

        tk.Button(button_group, text="Sort Name A \u2192 Z",
                  command=self.sort_name_az,
                  bg="#27ae60", fg="white", relief="flat").grid(
                  row=5, column=0, padx=5, pady=5, sticky="ew")
        tk.Button(button_group, text="Sort Name Z \u2192 A",
                  command=self.sort_name_za,
                  bg="#1e8449", fg="white", relief="flat").grid(
                  row=5, column=1, padx=5, pady=5, sticky="ew")

        self.group_by_alert_var = tk.BooleanVar()
        tk.Checkbutton(button_group, text="Group alerts by Alert Type",
                       variable=self.group_by_alert_var,
                       command=self.apply_grouping,
                       bg="#f0f4f7").grid(
                       row=6, column=0, columnspan=2, pady=10, sticky="w")

        # Table
        table_group = ttk.LabelFrame(self.right_panel, text=" Cardiac Alert Records ")
        table_group.pack(fill=tk.BOTH, expand=True)

        columns = ("name", "alert_type", "date", "notes")
        self.tree = ttk.Treeview(table_group, columns=columns, show="headings")
        self.tree.tag_configure("oddrow",  background="#ffffff")
        self.tree.tag_configure("evenrow", background="#f2f7fb")

        for col in columns:
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=150, anchor=tk.W)

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def load_alerts(self):
        """
        Opens Alerts.txt, validates each line, and instantiates the correct
        AlertRecord subclass for every valid record using create_alert().
        Rejected records are logged with line numbers and error reasons.
        """
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if not path:
            return

        self.records.clear()
        rejected     = []
        loaded_count = 0

        try:
            with open(path, "r") as file:
                for line_no, line in enumerate(file, start=1):
                    clean = line.strip()

                    if not clean:
                        continue
                    if clean.lower().startswith("patient_name") or \
                       clean.lower().startswith("name"):
                        continue

                    parts = clean.split(",")

                    # Structure check
                    if len(parts) != 4:
                        rejected.append(
                            f"Line {line_no}: Format error (expected 4 columns)")
                        continue

                    name, alert_type, date, notes = [p.strip() for p in parts]

                    # Existence check
                    if not name:
                        rejected.append(
                            f"Line {line_no}: REJECTED - Missing Patient Name")
                        continue

                    # Type check
                    if alert_type not in ALERT_PRIORITY:
                        rejected.append(
                            f"Line {line_no}: REJECTED - Invalid Alert Type "
                            f"('{alert_type}'). Must be one of: "
                            f"{', '.join(ALERT_PRIORITY.keys())}")
                        continue

                    # Format check
                    if not valid_date(date):
                        rejected.append(
                            f"Line {line_no}: REJECTED - Invalid Date ('{date}')")
                        continue

                    # Instantiate the correct AlertRecord subclass via factory
                    record = create_alert(name, alert_type, date, notes)
                    self.records.append(record)
                    loaded_count += 1

            self.update_table(self.records)

            if rejected:
                messagebox.showwarning(
                    "Data Validation Report",
                    f"Loaded {loaded_count} valid records.\n\n"
                    "Errors:\n" + "\n".join(rejected))
            else:
                messagebox.showinfo(
                    "Success", f"All {loaded_count} records loaded successfully.")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to process file: {e}")

    def update_table(self, data):
        """
        Clears and rebuilds the Treeview from a list of AlertRecord objects.
        Calls record.to_tuple() - generalised method inherited from AlertRecord.
        Works for all three subclasses without modification (generalisation).
        """
        self.tree.delete(*self.tree.get_children())
        for i, record in enumerate(data):
            tag = "evenrow" if i % 2 == 0 else "oddrow"
            # to_tuple() is inherited from AlertRecord - works for all subclasses
            self.tree.insert("", tk.END, values=record.to_tuple(), tags=(tag,))

    def search_records(self):
        """
        Linear search on AlertRecord.name using case-insensitive partial match.
        O(n) - acceptable for small medical datasets.
        """
        query    = self.patient_name_var.get().strip().lower()
        filtered = [r for r in self.records if query in r.name.lower()]
        self.update_table(filtered)

    def filter_by_alert(self):
        """Filters AlertRecord objects by exact AlertRecord.alert_type match."""
        selected = self.alert_dropdown.get()
        filtered = [r for r in self.records if r.alert_type == selected]
        self.update_table(filtered)

    def reset_filter(self):
        """Resets the table to show all records in their current order."""
        self.group_by_alert_var.set(False)
        self.update_table(self.records)

    def sort_by_priority(self):
        """
        Sorts AlertRecord objects using the overridden get_priority() method.
        Each subclass returns its own priority integer - lower = displayed first.
        Calls get_priority() polymorphically across LowSpO2Alert,
        HighHeartRateAlert, and IrregularRhythmAlert objects.
        """
        self.records.sort(key=lambda r: r.get_priority())
        self.update_table(self.records)

    def sort_name_az(self):
        """Sorts AlertRecord objects A to Z by AlertRecord.name (case-insensitive)."""
        self.records.sort(key=lambda r: r.name.lower())
        self.update_table(self.records)

    def sort_name_za(self):
        """Sorts AlertRecord objects Z to A by AlertRecord.name (case-insensitive)."""
        self.records.sort(key=lambda r: r.name.lower(), reverse=True)
        self.update_table(self.records)

    def apply_grouping(self):
        """
        Toggles grouped display. Groups by AlertRecord.alert_type alphabetically.
        """
        if self.group_by_alert_var.get():
            grouped = sorted(self.records, key=lambda r: r.alert_type)
            self.update_table(grouped)
        else:
            self.update_table(self.records)


if __name__ == "__main__":
    """
    Entry point - root is a tk.Tk() instance, app is a CardiacAlertApp instance.
    """
    root = tk.Tk()
    app  = CardiacAlertApp(root)
    root.mainloop()