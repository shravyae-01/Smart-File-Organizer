
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
from datetime import datetime

CATEGORIES = {
    "Images": [".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Archives": [".zip", ".rar", ".7z", ".tar"],
    "Code": [".py", ".html", ".css", ".js", ".java", ".cpp", ".c"],
    "Applications": [".exe", ".msi"],
}

folder_path = ""
file_records = []
undo_records = []

def get_category(filename):
    extension = os.path.splitext(filename)[1].lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"

def choose_folder():
    global folder_path
    selected = filedialog.askdirectory()
    if selected:
        folder_path = selected
        folder_label.config(text=selected)
        scan_folder()

def scan_folder():
    global file_records
    if not folder_path:
        messagebox.showwarning("Select Folder", "Please select a folder first.")
        return

    file_records = []
    for filename in os.listdir(folder_path):
        full_path = os.path.join(folder_path, filename)
        if os.path.isfile(full_path):
            category = get_category(filename)
            size = os.path.getsize(full_path) / 1024
            file_records.append((filename, category, size))

    update_table()
    update_summary()
    status_label.config(text=f"Scan complete: {len(file_records)} files found")

def update_table():
    for item in table.get_children():
        table.delete(item)

    for filename, category, size in file_records:
        table.insert("", "end", values=(filename, category, f"{size:.2f} KB"))

def update_summary():
    counts = {}
    for _, category, _ in file_records:
        counts[category] = counts.get(category, 0) + 1

    summary_text.set(
        "   |   ".join(f"{name}: {counts.get(name, 0)}" for name in CATEGORIES)
        + f"   |   Others: {counts.get('Others', 0)}"
    )

def unique_destination(destination):
    if not os.path.exists(destination):
        return destination

    base, ext = os.path.splitext(destination)
    number = 1
    while os.path.exists(f"{base}_{number}{ext}"):
        number += 1
    return f"{base}_{number}{ext}"

def organize_files():
    global undo_records

    if not folder_path:
        messagebox.showwarning("Select Folder", "Choose a folder first.")
        return

    if not file_records:
        scan_folder()
        if not file_records:
            return

    if not messagebox.askyesno(
        "Confirm Organization",
        "Organize the scanned files into category folders?"
    ):
        return

    undo_records = []
    moved = 0

    for filename, category, _ in file_records:
        source = os.path.join(folder_path, filename)
        if not os.path.isfile(source):
            continue

        target_folder = os.path.join(folder_path, category)
        os.makedirs(target_folder, exist_ok=True)

        destination = unique_destination(os.path.join(target_folder, filename))

        try:
            shutil.move(source, destination)
            undo_records.append((destination, source))
            moved += 1
        except OSError as error:
            messagebox.showerror("File Error", f"Could not move {filename}:\n{error}")

    scan_folder()
    status_label.config(text=f"Successfully organized {moved} files.")
    messagebox.showinfo("Success", f"{moved} files organized successfully!")

def undo_organization():
    global undo_records

    if not undo_records:
        messagebox.showinfo("Undo", "No recent organization to undo.")
        return

    restored = 0
    for current_path, original_path in reversed(undo_records):
        if os.path.exists(current_path):
            try:
                os.makedirs(os.path.dirname(original_path), exist_ok=True)
                destination = unique_destination(original_path)
                shutil.move(current_path, destination)
                restored += 1
            except OSError:
                pass

    undo_records = []
    scan_folder()
    status_label.config(text=f"Undo completed: {restored} files restored.")
    messagebox.showinfo("Undo Complete", f"{restored} files restored.")

def export_report():
    if not folder_path:
        messagebox.showwarning("Select Folder", "Choose a folder first.")
        return

    report_path = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt")],
        initialfile="File_Organizer_Report.txt"
    )

    if not report_path:
        return

    lines = [
        "SMART FILE ORGANIZER REPORT",
        "=" * 40,
        f"Folder: {folder_path}",
        f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
        ""
    ]

    counts = {}
    total_size = 0

    for root_dir, _, files in os.walk(folder_path):
        for filename in files:
            if root_dir == folder_path:
                category = get_category(filename)
                size = os.path.getsize(os.path.join(root_dir, filename))
                counts[category] = counts.get(category, 0) + 1
                total_size += size

    for category in list(CATEGORIES) + ["Others"]:
        lines.append(f"{category}: {counts.get(category, 0)} files")

    lines.extend([
        "",
        f"Total files in main folder: {sum(counts.values())}",
        f"Total size: {total_size / 1024:.2f} KB"
    ])

    with open(report_path, "w", encoding="utf-8") as report:
        report.write("\n".join(lines))

    messagebox.showinfo("Report Saved", f"Report saved at:\n{report_path}")

# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("Smart File Organizer | Pro Edition")
root.geometry("1050x700")
root.minsize(850, 600)
root.configure(bg="#F3F5FB")

style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background="white",
    foreground="#27324A",
    rowheight=32,
    fieldbackground="white",
    font=("Segoe UI", 10)
)
style.configure(
    "Treeview.Heading",
    background="#273C75",
    foreground="white",
    font=("Segoe UI", 10, "bold")
)
style.map("Treeview", background=[("selected", "#DCE6FF")])

header = tk.Frame(root, bg="#273C75", height=105)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="SMART FILE ORGANIZER",
    font=("Segoe UI", 23, "bold"),
    bg="#273C75",
    fg="white"
).pack(pady=(18, 3))

tk.Label(
    header,
    text="Organize your digital workspace intelligently",
    font=("Segoe UI", 10),
    bg="#273C75",
    fg="#DCE6FF"
).pack()

main = tk.Frame(root, bg="#F3F5FB", padx=25, pady=18)
main.pack(fill="both", expand=True)

tk.Label(
    main,
    text="SELECT YOUR FOLDER",
    font=("Segoe UI", 11, "bold"),
    bg="#F3F5FB",
    fg="#273C75"
).pack(anchor="w")

folder_frame = tk.Frame(main, bg="#F3F5FB")
folder_frame.pack(fill="x", pady=8)

tk.Button(
    folder_frame,
    text="📁  Choose Folder",
    command=choose_folder,
    bg="#4361EE",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    relief="flat",
    padx=15,
    pady=9,
    cursor="hand2"
).pack(side="left")

folder_label = tk.Label(
    folder_frame,
    text="No folder selected",
    bg="#F3F5FB",
    fg="#68738A",
    font=("Segoe UI", 9),
    wraplength=650,
    justify="left"
)
folder_label.pack(side="left", padx=12)

tk.Label(
    main,
    text="CATEGORY SUMMARY",
    font=("Segoe UI", 11, "bold"),
    bg="#F3F5FB",
    fg="#273C75"
).pack(anchor="w", pady=(12, 5))

summary_text = tk.StringVar(value="Scan a folder to view file statistics.")
tk.Label(
    main,
    textvariable=summary_text,
    bg="white",
    fg="#273C75",
    font=("Segoe UI", 9, "bold"),
    padx=12,
    pady=14,
    wraplength=950,
    justify="left"
).pack(fill="x")

tk.Label(
    main,
    text="FILE PREVIEW",
    font=("Segoe UI", 11, "bold"),
    bg="#F3F5FB",
    fg="#273C75"
).pack(anchor="w", pady=(15, 7))

table_frame = tk.Frame(main, bg="white")
table_frame.pack(fill="both", expand=True)

columns = ("filename", "category", "size")
table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)

table.heading("filename", text="FILE NAME")
table.heading("category", text="CATEGORY")
table.heading("size", text="SIZE")

table.column("filename", width=500)
table.column("category", width=200)
table.column("size", width=150)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=table.yview
)
table.configure(yscrollcommand=scrollbar.set)

table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

button_frame = tk.Frame(main, bg="#F3F5FB")
button_frame.pack(fill="x", pady=15)

def make_button(label, command, color):
    return tk.Button(
        button_frame,
        text=label,
        command=command,
        bg=color,
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        padx=13,
        pady=10,
        cursor="hand2"
    )

make_button("🔍 Scan Files", scan_folder, "#4361EE").pack(side="left", padx=4)
make_button("⚡ Organize Files", organize_files, "#16A085").pack(side="left", padx=4)
make_button("↩ Undo", undo_organization, "#E67E22").pack(side="left", padx=4)
make_button("📄 Export Report", export_report, "#7B2CBF").pack(side="left", padx=4)

status_label = tk.Label(
    main,
    text="Ready | Select a folder to get started",
    bg="#F3F5FB",
    fg="#68738A",
    font=("Segoe UI", 9)
)
status_label.pack(anchor="w")

root.mainloop()
