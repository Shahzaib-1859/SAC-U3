"""
OOP PRINCIPLES:

Abstraction: The Spo2App class abstracts GUI complexity and data management behind simple methods.
Users interact with buttons and fields without knowing internal implementation details.

Encapsulation: All patient records, GUI widgets, and methods are bundled within the Spo2App class.
Data (self.records, self.entries) and behavior (add_record, export_csv) stay together as a cohesive unit.

Generalisation: Validation functions are generalized templates that work with any input matching
their criteria. The class structure could be extended for other medical monitoring systems.

Inheritance: Implicitly inherits from Python's base object class. Tkinter widgets inherit from
their respective base classes (tk.Tk, ttk.Treeview, etc.).

PROGRAMMING APPROACH:

OOP is used here because:

• The program maintains persistent state (records list, GUI widgets, selected row).
• Multiple methods need shared access to the same data structures.
• Encapsulation keeps GUI logic and data management organized within one class.

DATA TYPES:

Strings: Store all patient information (names, dates, times) since data is text-based for display
and file export. SpO₂ values stored as strings until validation confirms they're numeric.

Integers: Used internally for indexing (selected_index tracks which row is selected).

Dictionaries: Each patient record is a dictionary with keys matching CSV column headers. This
structure directly maps to CSV DictReader/DictWriter, simplifying file operations.

DATA STRUCTURES:

Lists: self.records is a list of dictionaries. Lists provide dynamic sizing, easy iteration for
table display, and simple indexing for updates/deletes. Order preservation maintains chronological
data entry.

Dictionary of widgets: self.entries stores Entry widgets with descriptive keys, enabling dynamic
access during validation without repeating widget references.

DATA SOURCES:

CSV files: Chosen for patient data import/export because CSV is simple, portable, human-readable,
and directly compatible with the dictionary structure. DictReader/DictWriter handle parsing.

XML files: Demonstrates hierarchical data storage alternative. ElementTree builds nested structure
matching the specification (<patients><patient><spo2>).

VALIDATION TECHNIQUES:

The program implements comprehensive validation using separate functions for reusability:

Existence check: All fields checked for content before processing.
Type check: SpO₂ must be numeric and an integer.
Range check: SpO₂ must be [80,100) (medical range for monitoring).
Format check: Regex patterns validate date (DD-MM-YY or DD/MM/YY) and time (HH:MM).
Custom validation: Names must have two capitalized words (isalpha, isupper, islower checks).

"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
import xml.etree.ElementTree as ET
import re


# Validation functions are separated for reusability and clarity

def valid_name(name):

    """
    Validates patient name format: two capitalized words (e.g., John Adam).
    String manipulation checks for alphabetic characters and proper capitalization.

    """    
    parts = name.strip().split()
    return (
        len(parts) >= 2 and
        all(p.isalpha() and p[0].isupper() and p[1:].islower() for p in parts)
    )

def valid_spo2(value):

    """
    Validates SpO₂ percentage: numeric and between 80-99.
    Medical range chosen because values below 80 are critical and 100 is rarely achieved.

    """
    return value.isdigit() and 80 <= int(value) < 100

def valid_date(date):

    """
    Validates date format: DD-MM-YY or DD/MM/YY.
    Regex provides flexible format checking. Both separators accepted for usability.

    """
    return bool(re.fullmatch(r"\d{2}[-/]\d{2}[-/]\d{2}", date))

def valid_time(time):

    """
    Validates time format: HH:MM.
    24-hour format stored as string since no time calculations are performed.

    """
    return bool(re.fullmatch(r"\d{2}:\d{2}", time))


class Spo2App:
    
    """
    Main application class managing GUI and data operations.
    
    Encapsulation: Bundles GUI widgets, patient records, and all methods within single class.
    Abstraction: Hides implementation complexity behind user-friendly interface.
    """
    
    def __init__(self, root):
        """
        Constructor initializes GUI layout and data structures.
        Creates empty records list and None selected_index for tracking state.
        """
        self.root = root
        self.root.title("Blood Oxygen (SpO₂) Monitoring System")
        self.root.geometry("1100x650")
        self.root.configure(bg="#f0f4f7")

        # List of dictionaries stores all patient records
        # Structure chosen to match CSV format and enable easy iteration
        self.records = []

        # Tracks which table row is selected for update/delete operations
        # None indicates no selection, integer stores list index
        self.selected_index = None

        # Configure ttk styling for professional appearance
        style = ttk.Style()
        style.configure("TLabelframe", background="#f0f4f7")
        style.configure(
            "TLabelframe.Label",
            background="#f0f4f7",
            font=("Arial", 10, "bold"),
            foreground="#2c3e50"
        )
        style.configure("TLabel", background="#f0f4f7", font=("Arial", 9))

        # Instruction panel provides user guidance (non-functional requirement)
        instruction_frame = ttk.LabelFrame(root, text=" Quick Guide & Instructions ")
        instruction_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=10)

        guide_text = (
            "• Manual Input: Fill patient details on the left and click 'Add Record'.\n"
            "• Formatting: Use DD-MM-YY or DD/MM/YY for dates. Names must be capitalized.\n"
            "• Manage Data: Select a row in the table to update or delete it.\n"
            "• Files: Use 'Load CSV' to import data or export using CSV/XML."
        )
        ttk.Label(
            instruction_frame,
            text=guide_text,
            justify=tk.LEFT,
            foreground="#5d6d7e"
        ).pack(padx=10, pady=5)

        # Main container organizes layout into input and display sections
        main_container = tk.Frame(root, bg="#f0f4f7")
        main_container.pack(fill=tk.BOTH, expand=True)

        # Left panel for data entry
        input_frame = ttk.LabelFrame(main_container, text=" Patient SpO₂ Details ")
        input_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=20, pady=10)

        # Right panel for table display
        table_frame = ttk.LabelFrame(main_container, text=" SpO₂ Records ")
        table_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Create input fields with descriptive labels
        # Dictionary structure enables dynamic access during validation
        labels = [
            "Patient Name (e.g. John Adam)",
            "SpO₂ (%)",
            "Date (DD-MM-YY)",
            "Time (HH:MM)"
        ]
        self.entries = {}

        for i, label in enumerate(labels):
            ttk.Label(input_frame, text=label)\
                .grid(row=i, column=0, sticky="w", padx=10, pady=8)

            entry = ttk.Entry(input_frame, width=30)
            entry.grid(row=i, column=1, padx=10, pady=8)
            self.entries[label] = entry

        # Color-coded buttons improve usability and reduce errors
        # Green for add (positive action), blue for update, red for delete
        tk.Button(input_frame, text="Add Record", command=self.add_record,
                  bg="#27ae60", fg="white", width=15, relief="flat")\
            .grid(row=5, column=0, pady=10)

        tk.Button(input_frame, text="Update Record", command=self.update_record,
                  bg="#2980b9", fg="white", width=15, relief="flat")\
            .grid(row=5, column=1, pady=10)

        tk.Button(input_frame, text="Delete Record", command=self.delete_record,
                  bg="#e74c3c", fg="white", width=15, relief="flat")\
            .grid(row=6, column=0, pady=5)

        tk.Button(input_frame, text="Clear Fields", command=self.clear_fields,
                  bg="#95a5a6", fg="white", width=15, relief="flat")\
            .grid(row=6, column=1, pady=5)

        tk.Button(input_frame, text="Load CSV", command=self.load_csv,
                  bg="#f39c12", fg="white", width=15, relief="flat")\
            .grid(row=7, column=0, pady=10)

        tk.Button(input_frame, text="Export CSV", command=self.export_csv,
                  bg="#f39c12", fg="white", width=15, relief="flat")\
            .grid(row=7, column=1, pady=10)

        tk.Button(input_frame, text="Export XML", command=self.export_xml,
                  bg="#8e44ad", fg="white", width=15, relief="flat")\
            .grid(row=8, column=0, pady=5)

        tk.Button(input_frame, text="Exit", command=root.quit,
                  bg="#2c3e50", fg="white", width=15, relief="flat")\
            .grid(row=8, column=1, pady=5)

        # Treeview widget displays data in tabular format with sortable columns
        columns = ("patient_name", "spo2", "date", "time")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, anchor=tk.CENTER, width=150)

        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Bind selection event to load data back into input fields
        self.tree.bind("<<TreeviewSelect>>", self.load_selected_record)

        # Status bar provides continuous feedback without interrupting workflow
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Enter data or load a file to begin.")

        status_bar = tk.Label(
            root,
            textvariable=self.status_var,
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg="#d5dbdb"
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def update_status(self, message):
        """Updates status bar message to provide user feedback."""
        self.status_var.set(message)

    def clear_fields(self):
        """Clears all input fields and resets selection state."""
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.selected_index = None
        self.update_status("Fields cleared.")

    def load_selected_record(self, event):
        """
        Loads selected table row data back into input fields for editing.
        Event-driven callback triggered by Treeview selection.
        """
        selected = self.tree.selection()
        if not selected:
            return

        # Extract index from hidden text column
        self.selected_index = int(self.tree.item(selected[0], "text"))
        values = self.tree.item(selected[0], "values")
        keys = list(self.entries.keys())

        # Populate input fields with selected record data
        for i, value in enumerate(values):
            self.entries[keys[i]].delete(0, tk.END)
            self.entries[keys[i]].insert(0, value)

        self.update_status("Record selected for editing.")

    def get_validated_record(self):
        """
        Collects input from all fields and validates before returning.
        Returns dictionary if valid, None if any validation fails.
        Validation order: name, SpO₂, date, time.
        """
        name = self.entries["Patient Name (e.g. John Adam)"].get().strip()
        spo2 = self.entries["SpO₂ (%)"].get().strip()
        date = self.entries["Date (DD-MM-YY)"].get().strip()
        time = self.entries["Time (HH:MM)"].get().strip()

        # Sequential validation with immediate error feedback
        if not valid_name(name):
            messagebox.showerror("Invalid Name", "Name must be capitalised and contain two words.")
            return None
        if not valid_spo2(spo2):
            messagebox.showerror("Invalid SpO₂", "Value must be between 80 and 100.")
            return None
        if not valid_date(date):
            messagebox.showerror("Invalid Date", "Use DD-MM-YY or DD/MM/YY.")
            return None
        if not valid_time(time):
            messagebox.showerror("Invalid Time", "Use HH:MM format.")
            return None

        # Return validated data as dictionary matching CSV structure
        return {
            "patient_name": name,
            "spo2": spo2,
            "date": date,
            "time": time
        }

    def add_record(self):
        """
        Validates input and appends new record to list.
        Updates table display and clears fields for next entry.
        """
        record = self.get_validated_record()
        if not record:
            return
        self.records.append(record)
        self.refresh_table()
        self.clear_fields()
        self.update_status("Record added successfully.")

    def update_record(self):
        """
        Validates input and replaces existing record at selected index.
        Requires row selection before update can proceed.
        """
        if self.selected_index is None:
            messagebox.showwarning("Notice", "Select a record first.")
            return
        record = self.get_validated_record()
        if not record:
            return
        self.records[self.selected_index] = record
        self.refresh_table()
        self.clear_fields()
        self.update_status("Record updated.")

    def delete_record(self):
        """
        Removes record at selected index after user confirmation.
        Confirmation dialog prevents accidental deletions.
        """
        if self.selected_index is None:
            messagebox.showwarning("Notice", "Select a record first.")
            return
        if messagebox.askyesno("Confirm", "Delete this record?"):
            del self.records[self.selected_index]
            self.refresh_table()
            self.clear_fields()
            self.update_status("Record deleted.")

    def load_csv(self):
        """
        Imports patient records from CSV file using DictReader.
        CSV structure must match expected columns: patient_name, spo2, date, time.
        File dialog provides user-friendly file selection.
        """
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not path:
            return
        try:
            with open(path, newline="") as file:
                reader = csv.DictReader(file)
                # Convert generator to list for storage
                self.records = list(reader)
                self.refresh_table()
            self.update_status("CSV file loaded successfully.")
        except Exception:
            messagebox.showerror("Error", "Failed to load CSV file.")

    def export_csv(self):
        """
        Exports all records to CSV file using DictWriter.
        Checks for existing file and requests overwrite confirmation.
        Column headers written automatically from dictionary keys.
        """
        if not self.records:
            messagebox.showwarning("Notice", "No data to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv")
        if not path:
            return
        if os.path.exists(path) and not messagebox.askyesno("Confirm", "Overwrite file?"):
            return

        with open(path, "w", newline="") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=["patient_name", "spo2", "date", "time"]
            )
            writer.writeheader()
            writer.writerows(self.records)

        messagebox.showinfo("Success", "CSV exported successfully.")

    def export_xml(self):
        """
        Exports records to XML format with hierarchical structure.
        ElementTree builds nested <patients><patient><spo2> structure.
        Demonstrates alternative to flat CSV format.
        """
        if not self.records:
            messagebox.showwarning("Notice", "No data to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xml")
        if not path:
            return
        if os.path.exists(path) and not messagebox.askyesno("Confirm", "Overwrite file?"):
            return

        # Build XML tree structure
        root_el = ET.Element("patients")

        for r in self.records:
            # Create patient element with name attribute
            patient = ET.SubElement(root_el, "patient", name=r["patient_name"])
            # Add child elements for each data field
            ET.SubElement(patient, "spo2").text = r["spo2"]
            ET.SubElement(patient, "date").text = r["date"]
            ET.SubElement(patient, "time").text = r["time"]

        # Format with indentation for readability
        ET.indent(root_el, space="  ", level=0)
        ET.ElementTree(root_el).write(path, encoding="utf-8", xml_declaration=True)

        messagebox.showinfo("Success", "XML exported successfully.")

    def refresh_table(self):
        """
        Clears and rebuilds table display from current records list.
        Ensures display always matches data model state.
        """
        self.tree.delete(*self.tree.get_children())
        for i, record in enumerate(self.records):
            # Store index in hidden text column for selection tracking
            self.tree.insert(
                "",
                tk.END,
                text=i,
                values=(
                    record["patient_name"],
                    record["spo2"],
                    record["date"],
                    record["time"]
                )
            )


if __name__ == "__main__":
    """
    Entry point launches GUI when script runs directly.
    """
    root = tk.Tk()
    app = Spo2App(root)
    root.mainloop()