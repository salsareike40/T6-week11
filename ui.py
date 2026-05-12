import tkinter as tk
from tkinter import ttk, messagebox
import threading
import requests
from requests.exceptions import (
    Timeout,
    ConnectionError
)

from api_service import *


class PostManagerUI:

    def __init__(self, root):

        self.root = root
        self.root.title("Post Manager")
        self.root.geometry("1100x600")
        self.root.configure(bg="#f4f6f9")

        self.selected_post_id = None
        self.local_comments = {}

        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure(
            "Treeview",
            background="white",
            foreground="black",
            rowheight=35,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )

        self.style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#e9ecef",
            foreground="black"
        )

        self.style.map(
            "Treeview",
            background=[("selected", "#cfe2ff")]
        )

        self.create_widgets()
        self.load_posts()

    def create_widgets(self):

        header = tk.Frame(
            self.root,
            bg="white",
            height=70
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="📄 Post Manager",
            font=("Segoe UI", 20, "bold"),
            bg="white",
            fg="#0d6efd"
        ).pack(side="left", padx=20, pady=15)

        button_frame = tk.Frame(
            self.root,
            bg="#f4f6f9"
        )
        button_frame.pack(fill="x", padx=20, pady=10)

        self.create_button(
            button_frame,
            "🔄 Refresh",
            "#0d6efd",
            self.load_posts
        ).pack(side="left", padx=5)

        self.create_button(
            button_frame,
            "➕ Tambah",
            "#198754",
            self.open_add_window
        ).pack(side="left", padx=5)


        self.btn_edit = self.create_button(
            button_frame,
            "✏️ Edit",
            "#ffc107",
            self.edit_post
        )
        self.btn_edit.pack(side="left", padx=5)
        self.btn_edit.config(state="disabled")

        self.btn_delete = self.create_button(
            button_frame,
            "🗑 Hapus",
            "#dc3545",
            self.delete_post
        )
        self.btn_delete.pack(side="left", padx=5)
        self.btn_delete.config(state="disabled")

        main_frame = tk.PanedWindow(
            self.root,
            orient=tk.HORIZONTAL,
            sashrelief="raised",
            bg="#f4f6f9"
        )

        main_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        left_frame = tk.Frame(
            main_frame,
            bg="white",
            bd=1,
            relief="solid"
        )
        main_frame.add(left_frame, minsize=500)

        tk.Label(
            left_frame,
            text="Daftar Posts",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#0d6efd"
        ).pack(anchor="w", padx=15, pady=15)

        columns = ("ID", "Title", "Author", "Status")

        self.tree = ttk.Treeview(
            left_frame,
            columns=columns,
            show="headings"
        )

        self.tree.heading("ID", text="ID")
        self.tree.heading("Title", text="Title")
        self.tree.heading("Author", text="Author")
        self.tree.heading("Status", text="Status")

        self.tree.column("ID", width=60)
        self.tree.column("Title", width=350)
        self.tree.column("Author", width=180)
        self.tree.column("Status", width=120)

        self.tree.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.tree.bind("<<TreeviewSelect>>", self.select_post)


        right_container = tk.Frame(
            main_frame,
            bg="#f4f6f9"
        )

        main_frame.add(right_container, minsize=350)

        canvas = tk.Canvas(
            right_container,
            bg="white",
            width=420,
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            right_container,
            orient="vertical",
            command=canvas.yview
        )

        right_frame = tk.Frame(
            canvas,
            bg="white"
        )

        right_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window(
            (0, 0),
            window=right_frame,
            anchor="nw"
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )
        canvas.bind(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(
                int(-1 * (e.delta / 120)),
                "units"
            )
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 5)
        )

        scrollbar.pack(side="right", fill="y")

        tk.Label(
            right_frame,
            text="Detail Post",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#0d6efd"
        ).pack(anchor="w", padx=20, pady=15)

        self.create_label(right_frame, "Title")
        self.entry_title = self.create_entry(right_frame)

        self.create_label(right_frame, "Author")
        self.entry_author = self.create_entry(right_frame)

        self.create_label(right_frame, "Slug")
        self.entry_slug = self.create_entry(right_frame)

        self.create_label(right_frame, "Status")

        self.status_var = tk.StringVar()

        self.combo_status = ttk.Combobox(
            right_frame,
            textvariable=self.status_var,
            values=["published", "draft"],
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.combo_status.pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        self.create_label(right_frame, "Body")

        self.text_body = tk.Text(
            right_frame,
            height=8,
            font=("Segoe UI", 10),
            bd=1,
            relief="solid"
        )
        self.text_body.pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )


        

        self.create_label(right_frame, "Comments")

        self.text_comments = tk.Text(
            right_frame,
            height=25,
            font=("Segoe UI", 10),
            bd=1,
            relief="solid"
        )
        self.text_comments.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )
        tk.Label(
            right_frame,
            text="",
            bg="white"
        ).pack(pady=50)

        self.entry_title.config(state="readonly")
        self.entry_author.config(state="readonly")
        self.entry_slug.config(state="readonly")

        self.combo_status.config(state="disabled")

        self.text_body.config(state="disabled")

        self.text_comments.config(state="disabled")
        self.status_label = tk.Label(
            self.root,
            text="Ready",
            anchor="w",
            bg="white",
            fg="green",
            font=("Segoe UI", 10)
        )
        self.status_label.pack(fill="x")

    def create_button(self, parent, text, color, command):

        return tk.Button(
            parent,
            text=text,
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            bd=0,
            padx=15,
            pady=10,
            cursor="hand2",
            command=command
        )

    def create_label(self, parent, text):

        tk.Label(
            parent,
            text=text,
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(10, 5))

    def create_entry(self, parent):

        entry = tk.Entry(
            parent,
            font=("Segoe UI", 10),
            bd=1,
            relief="solid"
        )

        entry.pack(
            fill="x",
            padx=20,
            pady=(0, 10),
            ipady=6
        )

        return entry
    
    def clear_form(self):

        self.selected_post_id = None
        

        self.entry_title.config(state="normal")
        self.entry_author.config(state="normal")
        self.entry_slug.config(state="normal")

        self.combo_status.config(state="readonly")

        self.text_body.config(state="normal")

        self.text_comments.config(state="normal")

        self.entry_title.delete(0, tk.END)

        self.entry_author.delete(0, tk.END)

        self.entry_slug.delete(0, tk.END)

        self.text_body.delete("1.0", tk.END)

        self.text_comments.delete("1.0", tk.END)

        self.status_var.set("")

        self.entry_title.config(state="readonly")
        self.entry_author.config(state="readonly")
        self.entry_slug.config(state="readonly")

        self.combo_status.config(state="disabled")

        self.text_body.config(state="disabled")

        self.text_comments.config(state="disabled")


    def open_add_window(self):

        add_window = tk.Toplevel(self.root)

        add_window.title("Tambah Post")

        add_window.geometry("450x500")

        add_window.configure(bg="white")

        canvas = tk.Canvas(
            add_window,
            bg="white",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            add_window,
            orient="vertical",
            command=canvas.yview
        )

        form_frame = tk.Frame(
            canvas,
            bg="white"
        )

        form_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window(
            (0, 0),
            window=form_frame,
            anchor="nw"
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        canvas.bind(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(
                int(-1 * (e.delta / 120)),
                "units"
            )
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        tk.Label(
            form_frame,
            text="Tambah Post Baru",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#0d6efd"
        ).pack(pady=20)


        tk.Label(
            form_frame,
            text="Title",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20)

        entry_title = tk.Entry(
            form_frame,
            font=("Segoe UI", 10)
        )

        entry_title.pack(
            fill="x",
            padx=20,
            pady=(5, 10),
            ipady=5
        )


        tk.Label(
            form_frame,
            text="Author",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20)

        entry_author = tk.Entry(
            form_frame,
            font=("Segoe UI", 10)
        )

        entry_author.pack(
            fill="x",
            padx=20,
            pady=(5, 10),
            ipady=5
        )


        tk.Label(
            form_frame,
            text="Slug",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20)

        entry_slug = tk.Entry(
            form_frame,
            font=("Segoe UI", 10)
        )

        entry_slug.pack(
            fill="x",
            padx=20,
            pady=(5, 10),
            ipady=5
        )


        tk.Label(
            form_frame,
            text="Status",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20)

        status_var = tk.StringVar()

        combo_status = ttk.Combobox(
            form_frame,
            textvariable=status_var,
            values=["published", "draft"],
            state="readonly"
        )

        combo_status.pack(
            fill="x",
            padx=20,
            pady=(5, 10)
        )


        tk.Label(
            form_frame,
            text="Body",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20)

        text_body = tk.Text(
            form_frame,
            height=6,
            font=("Segoe UI", 10)
        )

        text_body.pack(
            fill="both",
            padx=20,
            pady=(5, 20)
        )


        tk.Label(
            form_frame,
            text="Comments",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20)

        text_comments = tk.Text(
            form_frame,
            height=4,
            font=("Segoe UI", 10)
        )

        text_comments.pack(
            fill="both",
            padx=20,
            pady=(5, 20)
        )


        def submit_post():
            comments_input = text_comments.get(
                "1.0",
                tk.END
            ).strip()

            data = {
                "title": entry_title.get(),
                "body": text_body.get("1.0", tk.END).strip(),
                "author": entry_author.get(),
                "slug": entry_slug.get(),
                "status": status_var.get(),
            }

            if (
                not data["title"] or
                not data["body"] or
                not data["author"] or
                not data["slug"] or
                not data["status"]
            ):

                messagebox.showwarning(
                    "Peringatan",
                    "Semua field wajib diisi"
                )
                return

            def task():

                try:

                    self.set_loading(
                        "Menambahkan post..."
                    )

                    response = add_post(data)

                    if response.status_code == 422:

                        messagebox.showerror(
                            "Error",
                            "Slug sudah digunakan"
                        )
                        return

                    response.raise_for_status()

                    result = response.json()
                    result["data"]["comments"] = [
                        {"body": comments_input}
                    ]

                    post_id = result["data"]["id"]
                    self.local_comments[post_id] = comments_input

                    messagebox.showinfo(
                        "Sukses",
                        f"Post berhasil ditambahkan\n\nID Post: {post_id}"
                    )

                    add_window.destroy()

                    self.load_posts()

                    self.set_loading(
                        "Post berhasil ditambahkan"
                    )

                except Timeout:

                    messagebox.showerror(
                        "Timeout",
                        "Request timeout. Server terlalu lama merespon."
                    )

                except ConnectionError:

                    messagebox.showerror(
                        "Connection Error",
                        "Tidak dapat terhubung ke server."
                    )

                except Exception as e:

                    messagebox.showerror(
                        "Error",
                        str(e)
                    )

                    self.set_loading("Error")

            self.run_thread(task)

        tk.Button(
            form_frame,
            text="💾 Simpan Post",
            bg="#20c997",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            bd=0,
            padx=15,
            pady=10,
            cursor="hand2",
            command=submit_post
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )


    def run_thread(self, target):

        thread = threading.Thread(target=target)
        thread.daemon = True
        thread.start()


    def set_loading(self, text):

        self.status_label.config(text=text)

    def select_post(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        item = self.tree.item(selected[0])

        self.selected_post_id = item["values"][0]

        self.btn_edit.config(state="normal")

        self.btn_delete.config(state="normal")

        self.load_detail(self.selected_post_id)


    def load_detail(self, post_id):

        def task():

            try:

                self.entry_title.config(state="normal")
                self.entry_author.config(state="normal")
                self.entry_slug.config(state="normal")

                self.combo_status.config(state="readonly")

                self.text_body.config(state="normal")

                self.text_comments.config(state="normal")

                data = get_post_detail(post_id)["data"]

                self.entry_title.delete(0, tk.END)
                self.entry_title.insert(0, data["title"])

                self.entry_author.delete(0, tk.END)
                self.entry_author.insert(0, data["author"])

                self.entry_slug.delete(0, tk.END)
                self.entry_slug.insert(0, data["slug"])

                self.status_var.set(data["status"])

                self.text_body.delete("1.0", tk.END)
                self.text_body.insert(tk.END, data["body"])

                self.text_comments.delete("1.0", tk.END)

                comments = data.get("comments", [])

                local_comment = self.local_comments.get(post_id)

                if local_comment:

                    comments.append({
                        "body": local_comment
                    })

                if comments:

                    for comment in comments:

                        isi = (
                            comment.get("content")
                            or comment.get("body")
                            or str(comment)
                        )

                        self.text_comments.insert(
                            tk.END,
                            f"• {isi}\n\n"
                        )

                else:

                    self.text_comments.insert(
                        tk.END,
                        "Tidak ada komentar"
                    )

                self.entry_title.config(state="readonly")
                self.entry_author.config(state="readonly")
                self.entry_slug.config(state="readonly")

                self.combo_status.config(state="disabled")

                self.text_body.config(state="disabled")

                self.text_comments.config(state="disabled")

            except Timeout:

                messagebox.showerror(
                    "Timeout",
                    "Request timeout. Server terlalu lama merespon."
                )

            except ConnectionError:

                messagebox.showerror(
                    "Connection Error",
                    "Tidak dapat terhubung ke server."
                )

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    str(e)
                )

        self.run_thread(task)

    def load_posts(self):

        def task():

            self.set_loading("Loading posts...")

            try:

                data = get_posts()

                self.tree.delete(*self.tree.get_children())

                for post in data["data"]:

                    self.tree.insert(
                        "",
                        "end",
                        values=(
                            post["id"],
                            post["title"],
                            post["author"],
                            post["status"]
                        )
                    )

                self.set_loading("Posts loaded")

            except Timeout:

                messagebox.showerror(
                    "Timeout",
                    "Request timeout. Server terlalu lama merespon."
                )

            except ConnectionError:

                messagebox.showerror(
                    "Connection Error",
                    "Tidak dapat terhubung ke server."
                )

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    str(e)
                )

                self.set_loading("Error")

        self.run_thread(task)

    def get_form_data(self):

        return {
            "title": self.entry_title.get(),
            "body": self.text_body.get("1.0", tk.END).strip(),
            "author": self.entry_author.get(),
            "slug": self.entry_slug.get(),
            "status": self.status_var.get()
        }


    def edit_post(self):

        if not self.selected_post_id:
            return

        if self.entry_title.cget("state") == "readonly":

            self.entry_title.config(state="normal")
            self.entry_author.config(state="normal")
            self.entry_slug.config(state="normal")

            self.combo_status.config(state="readonly")

            self.text_body.config(state="normal")

            messagebox.showinfo(
                "Edit Mode",
                "Sekarang kamu bisa mengedit data.\nKlik tombol Edit lagi untuk menyimpan."
            )

            return

        def task():

            try:

                response = update_post(
                    self.selected_post_id,
                    self.get_form_data()
                )

                if response.status_code == 422:

                    messagebox.showerror(
                        "Error",
                        "Slug sudah digunakan"
                    )

                    return

                response.raise_for_status()

                messagebox.showinfo(
                    "Sukses",
                    "Post berhasil diupdate"
                )

                self.entry_title.config(state="readonly")
                self.entry_author.config(state="readonly")
                self.entry_slug.config(state="readonly")

                self.combo_status.config(state="disabled")

                self.text_body.config(state="disabled")

                self.load_posts()

            except Timeout:

                messagebox.showerror(
                    "Timeout",
                    "Request timeout. Server terlalu lama merespon."
                )

            except ConnectionError:

                messagebox.showerror(
                    "Connection Error",
                    "Tidak dapat terhubung ke server."
                )

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    str(e)
                )

        self.run_thread(task)


    def delete_post(self):

        if not self.selected_post_id:
            return

        confirm = messagebox.askyesno(
            "Konfirmasi",
            "Yakin hapus post?"
        )

        if not confirm:
            return

        def task():

            try:

                response = delete_post(
                    self.selected_post_id
                )

                response.raise_for_status()

                messagebox.showinfo(
                    "Sukses",
                    "Post berhasil dihapus"
                )

                self.load_posts()

            except Timeout:

                messagebox.showerror(
                    "Timeout",
                    "Request timeout. Server terlalu lama merespon."
                )

            except ConnectionError:

                messagebox.showerror(
                    "Connection Error",
                    "Tidak dapat terhubung ke server."
                )

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    str(e)
                )

        self.run_thread(task)