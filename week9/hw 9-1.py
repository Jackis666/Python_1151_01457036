import tkinter as tk
from tkinter import messagebox


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("待辦事項管理")
        self.root.geometry("360x420")

        # 輸入區
        tk.Label(root, text="請輸入待辦事項：").pack(anchor="w", padx=15, pady=(15, 3))
        self.entry = tk.Entry(root)
        self.entry.pack(fill="x", padx=15)
        self.entry.bind("<Return>", lambda event: self.add_item())
        self.entry.focus()

        # 清單區（含垂直與水平捲軸）
        frame = tk.Frame(root)
        frame.pack(fill="both", expand=True, padx=15, pady=8)

        self.listbox = tk.Listbox(frame, selectmode=tk.SINGLE)
        v_scroll = tk.Scrollbar(frame, orient="vertical", command=self.listbox.yview)
        h_scroll = tk.Scrollbar(frame, orient="horizontal", command=self.listbox.xview)
        self.listbox.config(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.listbox.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        # 按鈕區
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="新增", width=8, command=self.add_item).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="刪除選取", width=8, command=self.delete_item).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="全部清除", width=8, command=self.clear_all).grid(row=0, column=2, padx=5)

        # 事項總數
        self.count_label = tk.Label(root, text="事項總數：0")
        self.count_label.pack(anchor="w", padx=15, pady=(5, 15))

    def update_count(self):
        self.count_label.config(text=f"事項總數：{self.listbox.size()}")

    def add_item(self):
        text = self.entry.get().strip()
        if not text:
            messagebox.showwarning("提示", "不可新增空白事項，請輸入內容！")
            return
        self.listbox.insert(tk.END, text)
        self.entry.delete(0, tk.END)
        self.update_count()

    def delete_item(self):
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "請先選取要刪除的項目！")
            return
        self.listbox.delete(selection[0])
        self.update_count()

    def clear_all(self):
        if self.listbox.size() == 0:
            messagebox.showinfo("提示", "目前沒有任何待辦事項。")
            return
        if messagebox.askyesno("確認", "確定要清空所有待辦事項嗎？"):
            self.listbox.delete(0, tk.END)
            self.update_count()


if __name__ == "__main__":
    root = tk.Tk()
    TodoApp(root)
    root.mainloop()