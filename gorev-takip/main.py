import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QPushButton, QLabel,
    QVBoxLayout, QWidget, QLineEdit, QMessageBox,
    QDateEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QAbstractItemView, QDialog, QHBoxLayout
)
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QColor
import sqlite3
import datetime

# ---------------------------------------------------------------------------
# Fonksiyon: Veritabanı Oluşturma
# ---------------------------------------------------------------------------
def create_database():
    conn = sqlite3.connect("tasks.db")
    cursor = conn.cursor()
    # Kullanıcı tablosu
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT
        )
        """
    )
    # Görev tablosu
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT,
            status TEXT,
            username TEXT,
            due_date TEXT,
            priority INTEGER,
            created_at TEXT,
            FOREIGN KEY(username) REFERENCES users(username)
        )
        """
    )
    conn.commit()
    conn.close()

# ---------------------------------------------------------------------------
# Giriş/Kayıt Penceresi
# ---------------------------------------------------------------------------
class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Görev Takip - Giriş")
        self.setGeometry(100, 100, 300, 200)
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Kullanıcı Adı:"))
        self.username_input = QLineEdit()
        layout.addWidget(self.username_input)
        layout.addWidget(QLabel("Şifre:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)
        login_btn = QPushButton("Giriş / Kayıt Ol")
        login_btn.clicked.connect(self.authenticate_user)
        layout.addWidget(login_btn)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def authenticate_user(self):
        user = self.username_input.text().strip()
        pwd = self.password_input.text().strip()
        if not user or not pwd:
            QMessageBox.warning(self, "Uyarı", "Kullanıcı adı ve şifre gerekli!")
            return
        conn = sqlite3.connect("tasks.db")
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE username=?", (user,))
        res = cur.fetchone()
        if res:
            if res[0] == pwd:
                self.open_main(user)
            else:
                QMessageBox.warning(self, "Hata", "Şifre yanlış!")
        else:
            cur.execute("INSERT INTO users (username,password) VALUES (?,?)", (user, pwd))
            conn.commit()
            self.open_main(user)
        conn.close()

    def open_main(self, user):
        self.main = MainWindow(user)
        self.main.show()
        self.close()

# ---------------------------------------------------------------------------
# Ana Pencere: Görev Listesi
# ---------------------------------------------------------------------------
class MainWindow(QMainWindow):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.setWindowTitle(f"Görev Takip - {username}")
        self.setGeometry(100, 100, 600, 450)
        layout = QVBoxLayout()
        layout.addWidget(QLabel(f"{username} için Görevler:"))
        # Tablo
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Görev","Durum","Öncelik","Tarih"])
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.cellDoubleClicked.connect(self.open_edit)
        layout.addWidget(self.table)
        # Butonlar
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(QPushButton("Görev Ekle", clicked=self.open_add))
        btn_layout.addWidget(QPushButton("Tamamlanan Görevler", clicked=self.open_completed))
        btn_layout.addWidget(QPushButton("Ayarlar", clicked=self.open_settings))
        layout.addLayout(btn_layout)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        self.load_tasks()

    def load_tasks(self):
        self.table.setRowCount(0)
        conn = sqlite3.connect("tasks.db")
        cur = conn.cursor()
        cur.execute(
            "SELECT id,task,status,priority,due_date FROM tasks "
            "WHERE username=? AND status!='Tamamlandı' "
            "ORDER BY due_date,priority", (self.username,)
        )
        for i,row in enumerate(cur.fetchall()):
            tid, task, status, prio, due = row
            self.table.insertRow(i)
            itm = QTableWidgetItem(task)
            itm.setData(Qt.UserRole, tid)
            self.table.setItem(i,0,itm)
            self.table.setItem(i,1,QTableWidgetItem(status))
            prio_item = QTableWidgetItem(str(prio))
            if prio==1: prio_item.setForeground(QColor('red'))
            elif prio==2: prio_item.setForeground(QColor('orange'))
            else: prio_item.setForeground(QColor('green'))
            self.table.setItem(i,2,prio_item)
            self.table.setItem(i,3,QTableWidgetItem(due))
        conn.close()

    def open_add(self):
        self.add_win = AddTaskWindow(self)
        self.add_win.show()

    def open_edit(self, row, col):
        item = self.table.item(row,0)
        task_id = item.data(Qt.UserRole)
        self.edit_win = EditTaskWindow(self, task_id)
        self.edit_win.show()

    def open_completed(self):
        self.comp_win = CompletedTasksWindow(self.username)
        self.comp_win.show()

    def open_settings(self):
        self.sett_win = SettingsWindow(self)
        self.sett_win.show()

# ---------------------------------------------------------------------------
# Yeni Görev Ekleme
# ---------------------------------------------------------------------------
class AddTaskWindow(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.main = parent
        self.setWindowTitle("Yeni Görev Ekle")
        self.setGeometry(150,150,300,250)
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Görev:"))
        self.task_in = QLineEdit()
        layout.addWidget(self.task_in)
        layout.addWidget(QLabel("Son Tarih:"))
        self.date_in = QDateEdit(QDate.currentDate())
        self.date_in.setCalendarPopup(True)
        layout.addWidget(self.date_in)
        layout.addWidget(QLabel("Öncelik:"))
        self.prio_in = QComboBox()
        self.prio_in.addItems(["1 (Yüksek)","2 (Orta)","3 (Düşük)"])
        layout.addWidget(self.prio_in)
        save_btn = QPushButton("Kaydet")
        save_btn.clicked.connect(self.save)
        layout.addWidget(save_btn)
        self.setLayout(layout)

    def save(self):
        t = self.task_in.text().strip()
        d = self.date_in.date().toString("yyyy-MM-dd")
        p = self.prio_in.currentIndex() + 1
        if not t:
            QMessageBox.warning(self,"Uyarı","Görev boş olamaz")
            return
        conn=sqlite3.connect("tasks.db")
        cur=conn.cursor()
        cur.execute(
            "INSERT INTO tasks(task,status,username,due_date,priority,created_at) VALUES(?,?,?,?,?,?)",
            (t,'Beklemede',self.main.username,d,p,datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit();conn.close()
        self.main.load_tasks();self.close()

# ---------------------------------------------------------------------------
# Görev Düzenleme
# ---------------------------------------------------------------------------
class EditTaskWindow(QDialog):
    def __init__(self, parent, task_id):
        super().__init__(parent)
        self.main = parent
        self.task_id = task_id
        self.setWindowTitle("Görev Düzenle")
        self.setGeometry(160,160,300,260)
        layout = QVBoxLayout()
        conn=sqlite3.connect("tasks.db")
        cur=conn.cursor()
        cur.execute("SELECT task,due_date,priority,status FROM tasks WHERE id=?",(task_id,))
        task, due, prio, stat = cur.fetchone()
        conn.close()
        layout.addWidget(QLabel("Görev:"))
        self.task_e = QLineEdit(task)
        layout.addWidget(self.task_e)
        layout.addWidget(QLabel("Tarih:"))
        self.date_e = QDateEdit(QDate.fromString(due,"yyyy-MM-dd"))
        self.date_e.setCalendarPopup(True)
        layout.addWidget(self.date_e)
        layout.addWidget(QLabel("Öncelik:"))
        self.prio_e = QComboBox()
        self.prio_e.addItems(["1 (Yüksek)","2 (Orta)","3 (Düşük)"])
        self.prio_e.setCurrentIndex(prio-1)
        layout.addWidget(self.prio_e)
        layout.addWidget(QLabel("Durum:"))
        self.stat_e = QComboBox()
        self.stat_e.addItems(["Beklemede","Devam Ediyor","Tamamlandı"])
        self.stat_e.setCurrentText(stat)
        layout.addWidget(self.stat_e)
        save_btn = QPushButton("Kaydet")
        save_btn.clicked.connect(self.save)
        layout.addWidget(save_btn)
        self.setLayout(layout)

    def save(self):
        nt = self.task_e.text().strip()
        d = self.date_e.date().toString("yyyy-MM-dd")
        p = self.prio_e.currentIndex() + 1
        s = self.stat_e.currentText()
        conn=sqlite3.connect("tasks.db")
        cur=conn.cursor()
        cur.execute(
            "UPDATE tasks SET task=?,due_date=?,priority=?,status=? WHERE id=?",
            (nt,d,p,s,self.task_id)
        )
        conn.commit();conn.close()
        self.main.load_tasks();self.close()

# ---------------------------------------------------------------------------
# Tamamlanan Görevler
# ---------------------------------------------------------------------------
class CompletedTasksWindow(QMainWindow):
    def __init__(self, username):
        super().__init__();self.user=username
        self.setWindowTitle("Tamamlanan Görevler")
        self.setGeometry(170,170,500,350)
        layout=QVBoxLayout()
        self.tab=QTableWidget();self.tab.setColumnCount(4)
        self.tab.setHorizontalHeaderLabels(["Görev","Durum","Öncelik","Tarih"])
        self.tab.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tab.setAlternatingRowColors(True)
        layout.addWidget(self.tab)
        # Sil butonu
        del_btn=QPushButton("Tamamlanan Görevleri Sil")
        del_btn.clicked.connect(self.delete_all)
        layout.addWidget(del_btn)
        cont=QWidget();cont.setLayout(layout)
        self.setCentralWidget(cont)
        self.load()

    def load(self):
        self.tab.setRowCount(0)
        conn=sqlite3.connect("tasks.db")
        cur=conn.cursor()
        cur.execute(
            "SELECT task,status,priority,due_date FROM tasks WHERE username=? AND status='Tamamlandı'",
            (self.user,)
        )
        for i,row in enumerate(cur.fetchall()):
            self.tab.insertRow(i)
            for j,val in enumerate(row):
                itm=QTableWidgetItem(str(val))
                if j==2:
                    col=int(val)
                    if col==1: itm.setForeground(QColor('red'))
                    elif col==2: itm.setForeground(QColor('orange'))
                    else: itm.setForeground(QColor('green'))
                self.tab.setItem(i,j,itm)
        conn.close()

    def delete_all(self):
        confirm = QMessageBox.question(self, "Silme Onayı", "Tüm tamamlanan görevleri silmek istediğine emin misin?", QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            conn=sqlite3.connect("tasks.db")
            cur=conn.cursor()
            cur.execute("DELETE FROM tasks WHERE username=? AND status='Tamamlandı'", (self.user,))
            conn.commit();conn.close()
            self.load()

# ---------------------------------------------------------------------------
# Ayarlar Penceresi
# ---------------------------------------------------------------------------
class SettingsWindow(QMainWindow):
    def __init__(self, main_win):
        super().__init__();self.main=main_win
        self.setWindowTitle("Ayarlar")
        self.setGeometry(180,180,300,200)
        layout=QVBoxLayout()
        btn=QPushButton("Kullanıcı Değiştir")
        btn.clicked.connect(self.change)
        layout.addWidget(btn)
        w=QWidget();w.setLayout(layout)
        self.setCentralWidget(w)
    def change(self):
        self.main.close()
        self.login=LoginWindow()
        self.login.show()
        self.close()

# ---------------------------------------------------------------------------
# Uygulama Başlat
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    create_database()
    app=QApplication(sys.argv)
    win=LoginWindow()
    win.show()
    sys.exit(app.exec_())
