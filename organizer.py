import os
import shutil
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from colorama import init

# Initialize colorama
init(autoreset=True)
LOG_FILE = "move_log.txt"

# -------------------------------
# File organization logic
# -------------------------------
def organize_files(folder_path, include_subfolders, progress_bar, log_box, organize_button):
    file_types = {
        "Documents": [".pdf", ".docx", ".txt", ".xlsx", ".pptx"],
        "Images": [".jpg", ".jpeg", ".png", ".gif"],
        "Videos": [".mp4", ".mkv", ".mov"],
        "Audio": [".mp3", ".wav"],
        "Code": [".py", ".html", ".css", ".js"],
        "Archives": [".zip", ".rar", ".7z"],
    }

    summary = {}
    organize_button.config(state=tk.DISABLED)
    log_box.delete(1.0, tk.END)
    log_box.insert(tk.END, "🟢 Starting file organization...\n")

    # Gather files
    all_files = []
    if include_subfolders:
        for root, _, files in os.walk(folder_path):
            for file in files:
                all_files.append(os.path.join(root, file))
    else:
        all_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path)
                     if os.path.isfile(os.path.join(folder_path, f))]

    total_files = len(all_files)
    if total_files == 0:
        messagebox.showinfo("Info", "No files found to organize.")
        organize_button.config(state=tk.NORMAL)
        return

    progress_bar["maximum"] = total_files
    moved_count = 0

    with open(LOG_FILE, "a", encoding="utf-8") as log:
        log.write(f"\n--- New Session ({folder_path}) ---\n")

        for i, file_path in enumerate(all_files, start=1):
            file = os.path.basename(file_path)
            folder = os.path.dirname(file_path)

            _, ext = os.path.splitext(file)
            ext = ext.lower()
            moved = False

            if os.path.basename(folder) in file_types.keys() or os.path.basename(folder) == "Others":
                continue

            for category, extensions in file_types.items():
                if ext in extensions:
                    category_folder = os.path.join(folder_path, category)
                    os.makedirs(category_folder, exist_ok=True)
                    dest_path = os.path.join(category_folder, file)
                    shutil.move(file_path, dest_path)
                    summary[category] = summary.get(category, 0) + 1
                    log.write(f"{dest_path} <- {file_path}\n")
                    log_box.insert(tk.END, f"📂 Moved: {file} → {category}\n")
                    moved = True
                    break

            if not moved:
                others_folder = os.path.join(folder_path, "Others")
                os.makedirs(others_folder, exist_ok=True)
                dest_path = os.path.join(others_folder, file)
                shutil.move(file_path, dest_path)
                summary["Others"] = summary.get("Others", 0) + 1
                log.write(f"{dest_path} <- {file_path}\n")
                log_box.insert(tk.END, f"📦 Moved: {file} → Others\n")

            moved_count += 1
            progress_bar["value"] = moved_count
            progress_bar.update()
            log_box.see(tk.END)

    # Reset progress bar and finalize
    progress_bar["value"] = 0
    message = "\n".join([f"{cat}: {count} file(s)" for cat, count in summary.items()])
    log_box.insert(tk.END, "\n✅ Organization complete!\n")
    log_box.insert(tk.END, f"\n📊 Summary:\n{message}")
    messagebox.showinfo("✅ Done", f"Organization complete!\n\n{message}")
    organize_button.config(state=tk.NORMAL)


# -------------------------------
# Undo Logic
# -------------------------------
def undo_last_organization(log_box):
    if not os.path.exists(LOG_FILE):
        messagebox.showerror("Error", "❌ No log file found. Nothing to undo.")
        return

    log_box.insert(tk.END, "\n⏪ Undoing last session...\n")

    with open(LOG_FILE, "r", encoding="utf-8") as log:
        lines = log.readlines()

    last_session_index = None
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].startswith("--- New Session"):
            last_session_index = i
            break

    if last_session_index is None:
        messagebox.showerror("Error", "❌ No previous session found.")
        return

    moves = lines[last_session_index + 1:]
    if not moves:
        messagebox.showwarning("Warning", "⚠️ No moves recorded for the last session.")
        return

    for line in reversed(moves):
        if " <- " not in line:
            continue
        dest, original = line.strip().split(" <- ")
        if os.path.exists(dest):
            try:
                os.makedirs(os.path.dirname(original), exist_ok=True)
                shutil.move(dest, original)
                log_box.insert(tk.END, f"✅ Restored: {os.path.basename(dest)}\n")
            except Exception as e:
                log_box.insert(tk.END, f"❌ Failed to restore {dest}: {e}\n")

    with open(LOG_FILE, "w", encoding="utf-8") as log:
        log.writelines(lines[:last_session_index])

    log_box.insert(tk.END, "\n✅ Undo complete!\n")
    messagebox.showinfo("Undo Complete", "All files have been restored.")


# -------------------------------
# GUI Setup
# -------------------------------
root = tk.Tk()
root.title("📁 Horacius File Organizer")
root.geometry("950x520")
root.resizable(False, False)

# Colors
light_mode = {
    "bg": "#e8f5e9",
    "fg": "#2e2e2e",
    "accent": "#4CAF50",
    "accent_hover": "#45a049",
    "log_bg": "white"
}
dark_mode = {
    "bg": "#1e1e1e",
    "fg": "#e0e0e0",
    "accent": "#81c784",
    "accent_hover": "#66bb6a",
    "log_bg": "#2c2c2c"
}
theme = light_mode.copy()
root.configure(bg=theme["bg"])

# Style setup
style = ttk.Style()
style.theme_use("clam")
style.configure("green.Horizontal.TProgressbar", troughcolor="#d7e7d8", background=theme["accent"], thickness=15)

# Layout frames
main_frame = ttk.Frame(root, padding=15)
main_frame.pack(fill="both", expand=True)

left_frame = ttk.Frame(main_frame)
left_frame.pack(side="left", fill="y", padx=10)

right_frame = ttk.Frame(main_frame)
right_frame.pack(side="right", fill="both", expand=True)

# Folder Entry
folder_entry = ttk.Entry(left_frame, width=45)
folder_entry.grid(row=0, column=0, columnspan=4, pady=5)

# Row with Buttons + Checkbox
include_subfolders_var = tk.BooleanVar()

def on_enter(e): e.widget.config(bg=theme["accent_hover"])
def on_leave(e): e.widget.config(bg=theme["accent"])

def browse_folder():
    path = filedialog.askdirectory()
    if path:
        folder_entry.delete(0, tk.END)
        folder_entry.insert(0, path)

def confirm_and_organize():
    folder = folder_entry.get().strip()
    if not folder:
        messagebox.showwarning("Warning", "Please select a folder first.")
        return
    if messagebox.askyesno("Confirmation", f"Are you sure you want to organize files in:\n\n{folder}?"):
        threading.Thread(
            target=organize_files,
            args=(folder, include_subfolders_var.get(), progress_bar, log_box, organize_button),
            daemon=True).start()

# Buttons
browse_button = tk.Button(left_frame, text="📂", width=4, bg=theme["accent"], fg="white",
                          font=("Segoe UI", 11, "bold"), relief="flat", command=browse_folder)
browse_button.grid(row=1, column=0, padx=5, pady=5)

organize_button = tk.Button(left_frame, text="✅", width=4, bg=theme["accent"], fg="white",
                            font=("Segoe UI", 11, "bold"), relief="flat", command=confirm_and_organize)
organize_button.grid(row=1, column=1, padx=5)

undo_button = tk.Button(left_frame, text="⏪", width=4, bg="#388e3c", fg="white",
                        font=("Segoe UI", 11, "bold"), relief="flat",
                        command=lambda: threading.Thread(target=undo_last_organization, args=(log_box,), daemon=True).start())
undo_button.grid(row=1, column=2, padx=5)

check = tk.Checkbutton(left_frame, text="Include subfolders", variable=include_subfolders_var,
                       bg=theme["bg"], fg=theme["fg"], activebackground=theme["bg"])
check.grid(row=1, column=3, padx=10)

# Progress bar
progress_bar = ttk.Progressbar(left_frame, orient="horizontal", length=350, mode="determinate",
                               style="green.Horizontal.TProgressbar")
progress_bar.grid(row=2, column=0, columnspan=4, pady=15)

# Log area
top_log_frame = ttk.Frame(right_frame)
top_log_frame.pack(fill="x", padx=5, pady=(0, 3))

ttk.Label(top_log_frame, text="📜 Operation Log", font=("Segoe UI", 11, "bold"), foreground=theme["fg"]).pack(side="left")

def clear_logs():
    log_box.delete(1.0, tk.END)

tk.Button(top_log_frame, text="🧹 Clear Logs", bg=theme["accent"], fg="white",
          font=("Segoe UI", 9, "bold"), relief="flat", command=clear_logs).pack(side="right")

# Log box
log_box = tk.Text(right_frame, height=23, width=65, wrap="word", relief="solid", borderwidth=1,
                  bg=theme["log_bg"], fg=theme["fg"], font=("Consolas", 9))
log_box.pack(fill="both", expand=True, padx=5, pady=5)

# Dark mode toggle
def toggle_theme():
    global theme
    theme = dark_mode if theme == light_mode else light_mode
    root.configure(bg=theme["bg"])
    log_box.configure(bg=theme["log_bg"], fg=theme["fg"])
    check.configure(bg=theme["bg"], fg=theme["fg"])
    style.configure("green.Horizontal.TProgressbar", background=theme["accent"])
    dark_button.config(bg=theme["accent"], fg="white")

dark_button = tk.Button(left_frame, text="🌙", width=4, bg=theme["accent"], fg="white",
                        font=("Segoe UI", 11, "bold"), relief="flat", command=toggle_theme)
dark_button.grid(row=3, column=0, pady=5)

root.mainloop()
