import tkinter as tk


root = tk.Tk()
root.geometry('300x220')
selection = tk.StringVar()
radiogroup = tk.Frame(root)
r = tk.Radiobutton(radiogroup, text='1', value = '1', variable=selection)
# r.pack(fill='x', padx=5, pady=5)
r2 = tk.Radiobutton(radiogroup, text='2', value = '2', variable=selection)
# r2.pack(fill='x', padx=5, pady=5)
print(radiogroup.winfo_children())
selection.set(2)
# r.grid(row=0,column=0)
# r2.grid(row=0,column=1)
radiogroup.grid(row=0,column=0)
root.mainloop()