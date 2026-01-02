import tkinter as tk
from tkinter import filedialog
from tkinter.scrolledtext import ScrolledText
from validate_brackets import validate_brackets


BACKGROUND_COLOR = "#282b29"
TEXT_COLOR = "#7f8085"
INSERT_BACKGROUND = "#0EA800"
INSERT_WIDTH = 2



class TextEditorGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Test Editor") # título de la ventana

        self.filename = None
        self.verify_brackets = tk.IntVar()

        # barra de menu
        self.menubar = tk.Menu(self.root)

        # opción de file en la barra de menu
        self.file_menu = tk.Menu(self.menubar, tearoff = 0)
        self.menubar.add_cascade(label ='File', menu = self.file_menu)
        self.file_menu.add_command(label ='New File', command = self._create_new_file)
        self.file_menu.add_command(label ='Open...', command = self._open_file)
        self.file_menu.add_command(label ='Save', command = self._save_file)
        self.file_menu.add_separator()
        self.file_menu.add_command(label ='Exit', command = self.root.destroy)

        # opción edit en la barra de menu
        self.edit_menu = tk.Menu(self.menubar, tearoff = 0)
        self.menubar.add_cascade(label ='Edit', menu = self.edit_menu)
        self.edit_menu.add_command(label ='Cut', command = lambda: self.text.event_generate("<<Cut>>"))
        self.edit_menu.add_command(label ='Copy', command = lambda: self.text.event_generate("<<Copy>>"))
        self.edit_menu.add_command(label ='Paste', command = lambda: self.text.event_generate("<<Paste>>"))
        self.edit_menu.add_command(label ='Select All', command = self.select_all)
        self.edit_menu.add_separator()
        self.edit_menu.add_command(label ='Find...', command = self._find_menu)
        self.edit_menu.add_separator()
        self.edit_menu.add_checkbutton(label = 'Check brackets', 
                                       variable = self.verify_brackets, 
                                       onvalue = 1, 
                                       offvalue = 0, 
                                       command=self._verify_brackets)

        # opción help en la barra de menu
        self.help_menu = tk.Menu(self.menubar, tearoff = 0)
        self.menubar.add_cascade(label ='Help', menu = self.help_menu)
        self.help_menu.add_command(label ='Demo', command = None)
        self.help_menu.add_separator()
        self.help_menu.add_command(label ='About Test Editor', command = None)

        # mostrar el menu
        self.root.config(menu = self.menubar)

        # cuadro de texto
        self.text = ScrolledText(self.root, 
                                 font=("", 15), 
                                 background= BACKGROUND_COLOR, 
                                 fg=TEXT_COLOR, 
                                 insertbackground=INSERT_BACKGROUND, 
                                 insertwidth=INSERT_WIDTH, 
                                 undo=1)
        self.text.pack(expand=True, fill="both")
        # para obtener la atención apenas arranca la aplicación
        self.text.focus_set()
        

        self.text.tag_config("syntax error", 
                             foreground="white",
                             background="red",
                             underline=True)
        
        self.text.tag_config("found", 
                             foreground="white", 
                             background="#0EA800", 
                             underline=True)

        self.root.after(0, self._verify_brackets)
        
        # menu de find
        self.find_frame = tk.Frame(self.root)
        self.find_entry = tk.Entry(self.find_frame)
        self.find_button = tk.Button(self.find_frame, text="Find")
        self.spacer = tk.Label(self.find_frame)
        self.find_exit = tk.Button(self.find_frame, text="☓")
        
        # shortcuts
        self.root.bind("<Control-s>", self.on_ctrl_s)
        self.root.bind("<Control-S>", self.on_ctrl_s)

        self.root.bind("<Control-a>", self.on_ctrl_a)
        self.root.bind("<Control-A>", self.on_ctrl_a)

        self.root.bind("<Control-f>", self.on_ctrl_f)
        self.root.bind("<Control-F>", self.on_ctrl_f)

        self.showing_find_menu = False

        self.root.mainloop()


    def select_all(self):
        self.text.tag_add("sel", "1.0", "end")
        return "break"

    def on_ctrl_s(self, event : tk.Event):
        self._save_file()

    def on_ctrl_a(self, event : tk.Event):
        self.select_all()

    def on_ctrl_f(self, event : tk.Event):
        self._find_menu()

    def on_return_find(self, event : tk.Event): 
        self._find()

    def on_escape_find(self, event : tk.Event): 
        self._hide_find_menu()


    def _save_file(self):
        if self.filename: 
            file_content = self.text.get("1.0", "end-1c")
            with open(self.filename, "w") as f: 
                f.write(file_content)
        else: 
            self._create_new_file()
    
    def _insert_prev_content(self):
        self.text.delete("1.0", "end")
        with open(self.filename, "r") as f:
            prev_content = f.read()
        self.text.insert("1.0", prev_content)
        self.text.edit_reset() # limpiar el historial para no borrar lo que se acaba de insertar
        # para mostrar el final del archivo.
        self.text.see("end")
        self.text.focus_set()

    def _verify_brackets(self):
        """
        Checks if the brackets and comments/strings are correct.
        
        :param self: 
        """
        if self.verify_brackets.get() == 0: 
            self.text.tag_remove("syntax error", "1.0", "end")
        else: 
            content = self.text.get("1.0", "end-1c")
            idx, res, _ = validate_brackets(content)
            if not res: 
                # pintar el caracter en la posición idx de color rojo
                start = f"1.0 + {idx} chars"
                end = f"1.0 + {idx + 1} chars"
                self.text.tag_add("syntax error", start, end)
            else: 
                self.text.tag_remove("syntax error", "1.0", "end")
            self.root.after(500, self._verify_brackets)
    
    def _find_menu(self):
        """
        Docstring for _find
        
        :param self: Description
        """
        if self.showing_find_menu: 
            self.find_entry.focus_set()
        else: 
            self.find_frame.pack(side="bottom", fill="x", padx=10)
            self.find_entry.pack(side="left")
            self.find_button.pack(side="left")
            self.spacer.pack(side="left", expand=True, fill="x")
            self.find_exit.pack(side="left")

            self.find_button.config(command=self._find)

            self.find_entry.bind("<Return>", self.on_return_find)
            self.find_frame.bind_all("<Escape>", self.on_escape_find)

            self.find_exit.config(command=self._hide_find_menu)
            
            self.showing_find_menu = True
            self.find_entry.focus_set()

    def _find(self): 
        self.text.tag_remove('found', '1.0', "end")
        s = self.find_entry.get() 
        if s:
            idx = '1.0'
            while 1:
                idx = self.text.search(s, idx, nocase=1, 
                                stopindex="end") 
                if not idx: break
                lastidx = '%s+%dc' % (idx, len(s)) 
                self.text.tag_add('found', idx, lastidx) 
                idx = lastidx
        if self.showing_find_menu: 
            self.root.after(500, self._find)
        else:
            self.text.tag_remove('found', '1.0', "end")
        
    def _hide_find_menu(self): 
        self.find_frame.pack_forget()
        self.showing_find_menu = False
    
    def _open_file(self):
        self.filename = filedialog.askopenfilename(
            initialdir = "/",
            title = "Select a File",
            filetypes = (("Text files", "*.txt*"), ("all files", "*.*")))
        if self.filename: 
            self._insert_prev_content()

    def _create_new_file(self):
        self.filename = filedialog.asksaveasfilename(
            initialdir="/",
            title="Guardar archivo como",
            defaultextension=".txt",
            filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
        )
        if self.filename:
            self._save_file()
            self.root.title(f"Test Editor - {self.filename}")



if __name__ == "__main__":
    TextEditorGUI()