import socket,threading
import customtkinter as ctk
from PIL import Image
import os, sys
class MainWindow(ctk.CTk):


    def __init__(self):
        

        super().__init__()          # ініціалізовуємо базовий клас (CTk)
        self.geometry('400x300')    # задаємо розмір вікна
        self.title("LogiTalk")

        #//Server//

        self.client_socket = None
        self.connected = False
        self.username = None


        # налаштуємо сітку, щоб інтерфейс адаптувався при зміні розмуру вікна
        self.grid_rowconfigure(0, weight=1)     # Рядок 0 (область чату) - розтягується по висоті
        self.grid_rowconfigure(1, weight=0)     # Рядок 1 (область вводу) - фіксована висота
        self.grid_columnconfigure(2, weight=1)  # Колонка 2 (чат) - розтягується по ширині
        self.grid_columnconfigure(3, weight=0)  # Колонка 3 (кнопка "надіслати") - не розтягується

        # Кнопка для відкриття\закриття бічного меню
        self.btn = ctk.CTkButton(
            self,
            text="<",
            width=30,
            height=30,
            corner_radius=5,
            command= self.toggle_to_menu
        )
        self.btn.grid(row=0, column=0, sticky='nw')     # розміщуємо у верхньому лівому куті

        # Бічне меню (фрейм), яке буде ховатися\показуватися
        self.frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        # Вміст меню:
        self.label = ctk.CTkLabel(self.frame, text="Your name")
        self.label.pack(pady = 30)

        self.entry = ctk.CTkEntry(self.frame, placeholder_text="Write name")
        self.entry.pack(padx=20, pady = 10, fill="x")

        

        name = self.entry.get()

        self.label_theme = ctk.CTkOptionMenu(
            self.frame,
            values=["Dark", "Light"],
            command=self.change_theme
        )

        # поля для вводу host_name і ip_adress серверу 
        self.host_entry = ctk.CTkEntry(self.frame, placeholder_text="Write host name")
        self.host_entry.pack(padx=20, pady = 10, fill="x")

        self.port_entry = ctk.CTkEntry(self.frame, placeholder_text="Write port ")
        self.port_entry.pack(padx=20, pady = 10, fill="x")
        
        self.label_theme.pack(side='bottom', fill='x', padx=20, pady=20)
        
        self.entry.bind('<Return>', lambda event: self.connect_to_server())
        self.port_entry.bind('<Return>', lambda event: self.connect_to_server())
        self.host_entry.bind('<Return>', lambda event: self.connect_to_server())
        # властивість яка підказуватиме чи відкрите зараз меню
        self.is_show_menu = False

        # основна область чату (текстова область для читання повідомлень)
        self.chat_text = ctk.CTkTextbox(self,state = 'disabled',)
        self.chat_text.grid(row = 0, column =2,sticky='nsew', pady = 15,padx =30 )


        # поле для введення повідомлення
        self.message_input = ctk.CTkEntry(self, placeholder_text='^Write a message^', height=35,)
        self.message_input.grid(row= 1, column= 2,sticky= 'ew', pady = 10,padx=10)
        
        def resource_path(relative_path):

            try:
                base_path = sys._MEIPASS
            except AttributeError:
                base_path = os.path.abspath(".")
            return os.path.join(base_path, relative_path)
        
        plane_img = resource_path('terminal.chat/plane.png')
        image = ctk.CTkImage(light_image=Image.open(plane_img), size=(30,30))

        # кнопка надсилання повідомлення
        self.send_message_but = ctk.CTkButton(self,
                                              height=30,
                                              width=5,text = '',
                                              image = image,
                                              command=self.send_message
)
        self.send_message_but.grid(row=1,column = 3,sticky = 'e',padx=5)


    # метод для перемиканя бічного меню
    def toggle_to_menu(self):
        if self.is_show_menu == True:
            # ховаємо меню
            self.frame.grid_remove()
            self.btn.configure(text= '>')
            self.is_show_menu = False
        else:
            self.frame.grid(row=0,column= 1, sticky = 'ns',rowspan = 2,ipadx = 10)
            self.btn.configure(text= '<')  
            self.is_show_menu = True
          
    def change_theme(self, values):
        if values == "Dark":
            ctk.set_appearance_mode("Dark")
        elif values == "Light":
            ctk.set_appearance_mode("Light")

    #Метод для підключення до сервера
    def connect_to_server(self):
        if self.connected == True:
            return
        
        self.username = self.entry.get().strip()
        if not self.username:
            self.add_message("Error, write name")
            return
        host = self.host_entry.get().strip()
        if not host:
            self.add_message('Write host name!')
            return
        
        port = self.port_entry.get().strip()        
        if not port:
            self.add_message('Write port !')
            return
        
        try:
            port = int(port)

        except:
            self.add_message("You wrote an incorrect port")
            return
        try:
            self.client_socket = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            self.client_socket.connect((host, port))
            self.client_socket.send(self.username.encode())
            self.connected = True
            self.add_message(f'Join as {self.username}')
            threading.Thread(target=self.resive_messages, daemon=True).start()




        except Exception as e:
            self.add_message(f'Error connecting')
            self.connected = False

    def add_message(self,msg):
        self.chat_text.configure(state = 'normal')
        self.chat_text.insert("end", msg + '\n')
        self.chat_text.see('end')
        self.chat_text.configure(state = 'disabled')


    def resive_messages(self):
        while self.connected:
            try:
                
                message = self.client_socket.recv(1024).decode()
                self.add_message(message)

            except:
                break
        self.connected = False
        self.add_message("Connecting ended")
        if self.client_socket:
            self.client_socket.close()

    def send_message(self):
        if not self.connected:
            self.connect_to_server()

        if not self.connected:
            return
        
        message = self.message_input.get().strip()
        if not message:
            return
        
        try:
            self.client_socket.send(message.encode())
            self.add_message(f'Ви: {message}')
            self.message_input.delete(0,'end')

        except:
            self.add_message('Sending error')
            self.connected= False
        
        
window = MainWindow()
window.mainloop()
