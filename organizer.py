# LIBRARIES 

import os #Create folders and manage file paths
import json #Store document metadata
import shutil #Copy and delete files
from datetime import date #Get today's date
import tkinter as tk #GUI library
from tkinter import messagebox, filedialog #Dialog boxes
from PIL import Image, ImageTk #Display images inside the GUI

#BACKEND 

os.makedirs("storage", exist_ok=True) #Ensure storage directory exists

def load_data():
    if not os.path.exists("documents.json"):
        with open("documents.json", "w") as f:
            json.dump({}, f)
        return {}
    with open("documents.json", "r") as f:
        return json.load(f)
def save_data(data):
    with open("documents.json", "w") as f:
        json.dump(data, f, indent=4)


def register_document_backend(doc_id, name, content):
    docs = load_data()

    if doc_id in docs:
        return False, "Document ID already exists"

    folder = os.path.join("storage", doc_id)
    os.makedirs(folder, exist_ok=True)

    file_path = os.path.join(folder, "data.txt")
    with open(file_path, "w") as f:
        f.write(content)

    docs[doc_id] = {
        "name": name,
        "file_path": file_path,
        "type": "text",
        "date": str(date.today())
    }

    save_data(docs)
    return True, "Document registered successfully"

def upload_image_backend(doc_id, name, image_path):
    docs = load_data()

    if doc_id in docs:
        return False, "Document ID already exists"

    folder = os.path.join("storage", doc_id)
    os.makedirs(folder, exist_ok=True)

    image_name = os.path.basename(image_path)
    dest_path = os.path.join(folder, image_name)
    shutil.copy(image_path, dest_path)

    docs[doc_id] = {
        "name": name,
        "file_path": dest_path,
        "type": "image",
        "date": str(date.today())
    }

    save_data(docs)
    return True, "Image uploaded successfully"

def view_document_backend(doc_id):
    docs = load_data()

    if doc_id not in docs:
        return False, "Document not found", None, None

    doc = docs[doc_id]
    return True, doc["type"], doc["name"], doc["file_path"]

def delete_document_backend(doc_id):
    docs = load_data()

    if doc_id not in docs:
        return False, "Document not found"

    folder = os.path.dirname(docs[doc_id]["file_path"])
    shutil.rmtree(folder)
    del docs[doc_id]
    save_data(docs)

    return True, "Document deleted successfully"

# GUI FUNCTIONS 

def register_document_gui():
    doc_id = entry_id.get().strip()
    name = entry_name.get().strip()
    content = text_data.get("1.0", tk.END).strip()

    if not doc_id or not name or not content:
        messagebox.showerror("Error", "All fields are required")
        return

    success, msg = register_document_backend(doc_id, name, content)
    messagebox.showinfo("Result", msg)
    clear_fields()

def upload_image_gui():
    doc_id = entry_id.get().strip()
    name = entry_name.get().strip()

    if not doc_id or not name:
        messagebox.showerror("Error", "Enter Document ID and Name")
        return

    image_path = filedialog.askopenfilename(
        filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
    )

    if not image_path:
        return

    success, msg = upload_image_backend(doc_id, name, image_path)
    messagebox.showinfo("Result", msg)
    clear_fields()

def view_document_gui():
    doc_id = entry_id.get().strip()

    success, doc_type, name, path = view_document_backend(doc_id)

    if not success:
        messagebox.showerror("Error", doc_type)
        return

    entry_name.delete(0, tk.END)
    entry_name.insert(0, name)

    if doc_type == "text":
        with open(path, "r") as f:
            content = f.read()
        text_data.delete("1.0", tk.END)
        text_data.insert(tk.END, content)
    else:
        show_image_window(path, name)

def delete_document_gui():
    doc_id = entry_id.get().strip()

    if not doc_id:
        return

    if not messagebox.askyesno("Confirm", "Delete this document?"):
        return

    success, msg = delete_document_backend(doc_id)
    messagebox.showinfo("Result", msg)
    clear_fields()

def clear_fields():
    entry_id.delete(0, tk.END)
    entry_name.delete(0, tk.END)
    text_data.delete("1.0", tk.END)

def show_image_window(path, title):
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry("500x400")

    img = Image.open(path)
    img.thumbnail((480, 360))
    photo = ImageTk.PhotoImage(img)

    lbl = tk.Label(win, image=photo)
    lbl.image = photo
    lbl.pack(pady=10)

# GUI SETUP 

root = tk.Tk()
root.title("Document Organizer")
root.geometry("600x500")
root.resizable(False, False)

# Background Image
bg = Image.open(r"C:\Users\74569\Downloads\generated-image.png").resize((600, 500))
bg_photo = ImageTk.PhotoImage(bg)
tk.Label(root, image=bg_photo).place(x=0, y=0, relwidth=1, relheight=1)

# Card
card = tk.Frame(root, bg="white", padx=15, pady=15)
card.place(relx=0.5, rely=0.5, anchor="center")

tk.Label(card, text="Document ID", bg="white").grid(row=0, column=0, sticky="w")
entry_id = tk.Entry(card, width=35)
entry_id.grid(row=1, column=0, pady=5)

tk.Label(card, text="Document Name", bg="white").grid(row=2, column=0, sticky="w")
entry_name = tk.Entry(card, width=35)
entry_name.grid(row=3, column=0, pady=5)

tk.Label(card, text="Document Data", bg="white").grid(row=4, column=0, sticky="w")
text_data = tk.Text(card, width=40, height=6)
text_data.grid(row=5, column=0, pady=5)

tk.Button(card, text="Register Text Document", width=30, bg="sky blue",command=register_document_gui).grid(row=6, column=0, pady=3)
tk.Button(card, text="Upload Image", width=30,bg="red", command=upload_image_gui).grid(row=7, column=0, pady=3)
tk.Button(card, text="View Document", width=30, command=view_document_gui).grid(row=8, column=0, pady=3)
tk.Button(card, text="Delete Document", width=30,bg="#90EE90", command=delete_document_gui).grid(row=9, column=0, pady=3)
tk.Button(card, text="Exit", width=30,bg="#797BE4", command=root.quit).grid(row=10, column=0, pady=5)

root.mainloop()
