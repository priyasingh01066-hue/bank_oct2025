from tkinter import Tk,Label,Frame,Entry,Button,messagebox,Toplevel,simpledialog,filedialog #import filedialog
from tkinter.ttk import Combobox,Style,Treeview,Scrollbar #1.import style & treeview
import time
from PIL import Image,ImageTk  #pip install pillow library
import random
import generator #import generator module for captcha code
generator.generate_tables()#import function
import sqlite3
import mailing
from tkcalendar import Calendar
from datetime import date
import os,shutil,re #1. import os/shutil use in image updation#6.re module check validation

list_logos=[r"C:\Users\PC\Downloads\logo2.png",r"C:\Users\PC\Downloads\logo3.jpg",
            r"C:\Users\PC\Downloads\logo5.png",r"C:\Users\PC\Downloads\logo4.jpg"]

root=Tk() #window 
root.state("zoomed")
root.resizable(width=False,height=False)
root.configure(bg="skyblue")

def update_time(): #time date automation
    d_time=time.strftime("%A,%d-%b-%Y ⏰%r")
    lb_date.config(text=d_time) #date/time chnageable used config 
    root.after(1000,update_time)

def update_logo():
    logo=random.choice(list_logos)
    img=Image.open(logo).resize((300,150))
    img_pil=ImageTk.PhotoImage(img,master=root)
    lb1_logo.configure(image=img_pil)
    lb1_logo.image=img_pil
    root.after(1000,update_logo)
def fp_frame():
    def call_main_frame():
       frm.destroy() 
       main_frame()

    def reset():
        e_acn.delete(0,"end")#9.CLICK REset button
        e_acn.focus()
        e_email.delete(0,"end")
        e_aadhar.delete(0,"end")

    def send_otp(): #otp configure
            uacn=e_acn.get()
            uemail=e_email.get()
            uadhar=e_aadhar.get()

            if len(uacn)==0 or len(uemail)==0 or len(uadhar)==0:#4.if any fields blank show this message
                messagebox.showerror("Forgot Password","Empty fiels not be allow")
            
            if not re.fullmatch(r'[a-zA-Z0-9_.]+@[a-zA-Z0-9]+\.[a-zA-Z]+',uemail):#5.correct email format then hit database record
                messagebox.showerror("Email","Wrong email format")
                return
            if not re.fullmatch(r'\d{12}',uadhar):#6.correct adhar format then hit database record
                messagebox.showerror("Adhar","Wrong adhar format")
                return
            
            conobj=sqlite3.connect (database="bank.sqlite")
            curobj=conobj.cursor()
            query='select name,email,password from account where acno=? and email=? and adhar=?'
            curobj.execute(query,(uacn,uemail,uadhar))
            row=curobj.fetchone()
            if row==None:
                messagebox.showerror("Password recovery","Record not found")
                return
            else:
               otp=generator.generate_Otp()
               utext=f'''Dear {row[0]},
            Kindly share otp{otp} to recover password your account{uacn} in our bank.
            Thanks
            ABC bank,noida'''
               conobj.close()
            try:
                mailing.send_close_otp(row[1],"otp to close account",utext)
                messagebox.showinfo("Account","OTP has been sent to customer mail")
                
                attempt=1
                while attempt<=3:
                    uotp=simpledialog.askstring("OTP","Enter otp")
                    if str(otp)==uotp:
                        messagebox.showinfo("Password recovery",row[2])
                        break
                    else:
                        messagebox.showerror("password recovery","Invalid OTP")
                        attempt+=1
                        if attempt==4:
                            messagebox.showerror("password recovery","max attempts completed" )

            except:
                msg="Something went wrong kindly check internet connectivity or mail id"
                messagebox.showerror("Account",msg)
                
    frm=Frame(root,highlightbackground='black',highlightthickness=2)
    frm.configure(bg="#2CC247")
    frm.place(relx=0,rely=.23,relwidth=1,relheight=.70) 


    btn_back=Button(frm,text="  ◀️",bd=3,font=('arial',10)
                    ,command=call_main_frame)
    btn_back.place(relx=0,rely=0)
    
    lb2_name=Label(frm,text=" ACN    ",font=('arial',20,'bold'),bg="#DFED73")
    lb2_name.place(relx=.18,rely=.10) 
    
    e_acn=Entry(frm,font=('arial',20,'bold'),bd=3)
    e_acn.focus()
    e_acn.place(relx=.30,rely=.10)

    lb2_email=Label(frm,text=" Email ",font=('arial',20,'bold'),bg="#DFED73")
    lb2_email.place(relx=.18,rely=.20) 

    e_email=Entry(frm,font=('arial',20,'bold'),bd=3)
    e_email.place(relx=.30,rely=.20)

    lb2_aadhar=Label(frm,text="Aadhar",font=('arial',20,'bold'),bg="#DFED73")
    lb2_aadhar.place(relx=.18,rely=.30)

    e_aadhar=Entry(frm,font=('arial',20,'bold'),bd=3)
    e_aadhar.place(relx=.30,rely=.30)

    Lb2_Bu=Button(frm,text="Send Otp",bd=5,font=('arial',12,'bold'),bg="#C6D4EB",command=send_otp)
    Lb2_Bu.place(relx=.35,rely=.45)

    Lb2_Bu=Button(frm,text="Reset",bd=5,font=('arial',12,'bold'),bg="#C6D4EB",command=reset)
    Lb2_Bu.place(relx=.45,rely=.45)#8.reset button all field empty

def customer_frame(cust_tup):
    frm=Frame(root,highlightbackground='black',highlightthickness=2)
    frm.configure(bg="#40D95C")
    frm.place(relx=0,rely=.20,relwidth=1,relheight=.90) 

    def logout():
        frm.destroy()
        main_frame()
    def view():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#A9C8EF")
        ifrm.place(relx=.3,rely=.16,relwidth=.6,relheight=.6) 

        lb1_title=Label(ifrm,text='View Deatils screen',font=('arial',13,'bold'),bg='skyblue')
        lb1_title.pack()

        conobj=sqlite3.connect(database="bank.sqlite")
        curobj=conobj.cursor()
        query="select * from account where acno=?"
        curobj.execute(query,(cust_tup[0],))
        tup=curobj.fetchone()
        conobj.close()

        details=f'''{'Account no.':25}\n
{'Customer Name':25}\n
{'Customer Email':25}\n
{'Customer Mob':25}\n
{'Available Bal':25}\n
{'Customer Adr':25}\n
{'ACN Open Date':25}
'''
        lb1_details=Label(ifrm,text=details,font=('arial',13),bg="#A9C8EF")#show detail in c_f
        lb1_details.place(relx=.2,rely=.2)
        details_values=f'''{tup[0]:25}\n
{tup[1]:25}\n
{tup[5]:25}\n
{tup[6]:25}\n
{tup[7]:25}\n
{tup[8]:25}\n
{tup[10]:25}
'''
        lbl_details_values=Label(ifrm,text=details_values,
                        font=('arial',13),bg="#A9C8EF",justify='left')
        lbl_details_values.place(relx=.5,rely=.2)

    def Edit_Details():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#A9C8EF")
        ifrm.place(relx=.3,rely=.16,relwidth=.6,relheight=.6) 

        lb1_title=Label(ifrm,text='Edit Deatils screen',font=('arial',13,'bold'),bg='skyblue')
        lb1_title.pack()

        conobj=sqlite3.connect(database="bank.sqlite")#1.connect to database
        curobj=conobj.cursor()
        query="select * from account where acno=?"#2.select account no
        curobj.execute(query,(cust_tup[0],)) #3.fetch account no
        tup=curobj.fetchone()
        conobj.close()

        def edit_db(): #4.create function
            uname=e_name.get()#5.all value get that value show on wimdow
            uemail=e_mail.get()
            umob=e_mob.get()
            uadh=e_adh.get()
            uadhar=e_adr.get()
            upan=e_pan.get()
            upass=e_pass.get()
            
            conobj=sqlite3.connect(database="bank.sqlite")#6.connect to database
            curobj=conobj.cursor()
            query='''update account set name=?,password=?,adhar=?,mob=?,email=?,pan=?,adh=?
              where acno=?'''#7.update any values
            curobj.execute(query,(uname,upass,uadhar,umob,uemail,upan,uadh,cust_tup[0]))
            conobj.commit()
            conobj.close()
            messagebox.showinfo('Edit Details','Details updated successfully')

        lb1_name=Label(ifrm,text='Name',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_name.place(relx=.1,rely=.1)
        e_name=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_name.place(relx=.1,rely=.18)

        lb1_email=Label(ifrm,text='Email',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_email.place(relx=.1,rely=.3)
        e_mail=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_mail.place(relx=.1,rely=.38)

        lb1_adr=Label(ifrm,text='Adhar',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_adr.place(relx=.1,rely=.5)
        e_adr=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_adr.place(relx=.1,rely=.58)

        lb1_pass=Label(ifrm,text='Password',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_pass.place(relx=.1,rely=.7)
        e_pass=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_pass.place(relx=.1,rely=.78)

        lb1_mob=Label(ifrm,text='Mobile',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_mob.place(relx=.6,rely=.10)
        e_mob=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_mob.place(relx=.6,rely=.18)

        lb1_pan=Label(ifrm,text='Pan',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_pan.place(relx=.6,rely=.3)
        e_pan=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_pan.place(relx=.6,rely=.38)

        lb1_add=Label(ifrm,text='Address',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_add.place(relx=.6,rely=.5)
        e_adh=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_adh.place(relx=.6,rely=.58)

        e_name.insert(0,tup[1])#6.value all inserted
        e_mail.insert(0,tup[5])
        e_mob.insert(0,tup[6])
        e_adr.insert(0,tup[8])
        e_pan.insert(0,tup[4])
        e_adh.insert(0,tup[3])
        e_pass.insert(0,tup[2])

        Btn_up=Button(ifrm,text="UPDATE",bd=5,font=('arial',12,'bold'),
                      bg="#6984AE",command=edit_db)#button
        Btn_up.place(relx=.6,rely=.8)

        def reset():
            e_name.delete(0,"end")
            e_name.focus()
            e_mail.delete(0,"end")
            e_mob.delete(0,"end")
            e_adh.delete(0,"end")
            e_pass.delete(0,"end")
            e_pan.delete(0,"end")
            e_adr.delete(0,"end")
           
        Btn_reset=Button(ifrm,text="RESET",bd=5,font=('arial',12,'bold'),
                      bg="#6984AE",command=reset)
        Btn_reset.place(relx=.8,rely=.8)

    def Deposit():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#A9C8EF")
        ifrm.place(relx=.3,rely=.16,relwidth=.6,relheight=.6) 

        def deposit_db():#3.create deposit db
            uamt=float(e_amt.get())#4.changeable column always convert into float/int

            conobj=sqlite3.connect(database='bank.sqlite')#9.connect to database
            curobj=conobj.cursor()
            query='select bal from account where acno=?'
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()

            conobj=sqlite3.connect(database='bank.sqlite')#5.connect to database
            curobj=conobj.cursor()
            query1='update account set bal=bal+? where acno=?'#6.update query
            query2='insert into txn_history values(?,?,?,?,?,?)'#7.insert new value

            curobj.execute(query1,(uamt,cust_tup[0]))  #8.query execute
            curobj.execute(query2,(None,cust_tup[0],uamt,'CR.',
                                  ubal+uamt,time.strftime("%d-%m-%Y %r")))
            conobj.commit()
            conobj.close()
            messagebox.showinfo("Deposit",f'''Amount{uamt}deposited,updated bal:{ubal+uamt}
                                ''')

        lb1_title=Label(ifrm,text='Deposit screen',font=('arial',13,'bold'),bg='skyblue')
        lb1_title.pack()

        lb_acn=Label(ifrm,text='Account NO.',font=('arial',15),bg="#BCCDE9")
        lb_acn.place(relx=.2,rely=.2)
        e_amt=Entry(ifrm,font=('arial',15))
        e_amt.place(relx=.3,rely=.2)

        Btn_update=Button(ifrm,text="UPDATE",bd=5,font=('arial',10,'bold'),
                      bg="#6984AE",command=deposit_db)
        Btn_update.place(relx=.4,rely=.4)

    def Withdraw():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#A9C8EF")
        ifrm.place(relx=.3,rely=.16,relwidth=.6,relheight=.6) 

        lb1_title=Label(ifrm,text='Withdraw screen',font=('arial',13,'bold'),bg='skyblue')
        lb1_title.pack()

        def withdraw_db():#3.create deposit db
            uamt=float(e_amt.get())#4.changeable column always convert into float/int
            conobj=sqlite3.connect(database='bank.sqlite')#9.connect to database
            curobj=conobj.cursor()
            query='select bal from account where acno=?'
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()
            if ubal>=uamt:
                conobj=sqlite3.connect(database='bank.sqlite')#5.connect to database
                curobj=conobj.cursor()
                query1='update account set bal=bal-? where acno=?'#6.update query
                query2='insert into txn_history values(?,?,?,?,?,?)'#7.insert new value

                curobj.execute(query1,(uamt,cust_tup[0]))  #8.query execute
                curobj.execute(query2,(None,cust_tup[0],uamt,'DB.',
                                    ubal-uamt,time.strftime("%d-%m-%Y %r")))
                conobj.commit()
                conobj.close()
                messagebox.showinfo("Withdraw",f'''Amount{uamt}deposited,updated bal:{ubal-uamt}
                                    ''')

        lb_acn=Label(ifrm,text='Account NO.',font=('arial',15),bg="#BCCDE9")
        lb_acn.place(relx=.2,rely=.2)
        e_amt=Entry(ifrm,font=('arial',15))
        e_amt.place(relx=.3,rely=.2)

        Btn_withdraw=Button(ifrm,text="Withdraw",bd=5,font=('arial',10,'bold'),
                      bg="#6984AE",command=withdraw_db)
        Btn_withdraw.place(relx=.4,rely=.4)

    def Transfer():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#A9C8EF")
        ifrm.place(relx=.3,rely=.16,relwidth=.6,relheight=.6) 

        lb1_title=Label(ifrm,text='Trasnfer screen',font=('arial',13,'bold'),bg='skyblue')
        lb1_title.pack()

        def Transfer_db():
            to_acn=e_to.get() 
            uamt=float(e_amt.get())
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select * from account where acno=?'
            curobj.execute(query,(to_acn,))
            to_details=curobj.fetchone()
            conobj.close()
            if to_details==None:
                messagebox.showerror("transfer",f"To ACN doesn't exists:{to_acn}")
                return
            
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select bal from account where acno=?'
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()
            if ubal>=uamt:
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query1='update account set bal=bal-? where acno=?'
                query2='update account set bal=bal+? where acno=?'

                query3='insert into txn_history values(?,?,?,?,?,?)'
                query4='insert into txn_history values(?,?,?,?,?,?)'
                
                curobj.execute(query1,(uamt,cust_tup[0]))  
                curobj.execute(query2,(uamt,to_acn))    
                curobj.execute(query3,(None,cust_tup[0],uamt,'DB.',
                                    ubal-uamt,time.strftime("%d-%m-%Y %r")))
                curobj.execute(query4,(None,to_acn,uamt,'CR.',
                                    ubal+uamt,time.strftime("%d-%m-%Y %r")))
                conobj.commit()
                conobj.close()
                messagebox.showinfo("Transfer",f"Amount{uamt}Transfer,updated bal:{ubal-uamt}")
            else:
                messagebox.showerror("Transfer",f"Insufficient Balance:{ubal}")

        lb1_acn=Label(ifrm,text='To_ACN',font=('arial',15),bg="#BCCDE9")
        lb1_acn.place(relx=.2,rely=.2)
        e_to=Entry(ifrm,font=('arial',15))
        e_to.place(relx=.4,rely=.2)

        lb1_amt=Label(ifrm,text='Amount',font=('arial',15),bg="#BCCDE9")
        lb1_amt.place(relx=.2,rely=.3)
        e_amt=Entry(ifrm,font=('arial',15))
        e_amt.place(relx=.4,rely=.3)

        Btn_transfer=Button(ifrm,text="Transfer",bd=5,font=('arial',10,'bold'),
                      bg="#6984AE",command=Transfer_db)
        Btn_transfer.place(relx=.4,rely=.4)

    def History():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#A9C8EF")
        ifrm.place(relx=.3,rely=.16,relwidth=.6,relheight=.6) 

        lb1_title=Label(ifrm,text='History screen',font=('arial',13,'bold'),bg='skyblue')
        lb1_title.pack()

        conobj=sqlite3.connect(database='bank.sqlite')#connect to database
        curobj=conobj.cursor()
        query='select * from txn_history where acno=?'
        curobj.execute(query,(cust_tup[0],)) #fetch acno
        txn_data=curobj.fetchall()
        conobj.close()

        tv=Treeview(ifrm)#treeview show shot window
        tv.place(relx=.1,rely=.1,relheight=.8,relwidth=.8)

        style=Style()
        style.configure('Treeview Heading',font=('arial',12,'bold'),foreground='black')

        sb=Scrollbar(ifrm,orient='vertical',command=tv.yview)#scroll
        sb.place(relx=.9,rely=.1,relheight=.8)
        tv.configure(yscrollcommand=sb.set)

        tv['columns']=('txn_date','txn_amount','txn_type','updated_bal')#column name
        tv.column('txn_date',width=180,anchor='c')
        tv.column('txn_amount',width=150,anchor='c')
        tv.column('txn_type',width=150,anchor='c')
        tv.column('updated_bal',width=150,anchor='c')

        tv.heading('txn_date',text='txn_date')#show column name that write into text
        tv.heading('txn_amount',text='txn_amount')
        tv.heading('txn_type',text='txn_type')
        tv.heading('updated_bal',text='updated_bal')

        tv['show']='headings'#headins 

        for row in txn_data:#loop
            tv.insert("","end",values=(row[5],row[2],row[3],row[4]))
            tv.insert("","end",values=('','','',''))


    lb1_wel=Label(frm,text='Welcome Customer',font=('arial',20,'bold'),
                  bg='skyblue')
    lb1_wel.place(relx=0,rely=0) 
    Btn_logout=Button(frm,text="Logout",bd=5,font=('arial',12,'bold'),
                      bg="#C6D4EB",command=logout)
    Btn_logout.place(relx=.94,rely=.0)

    def update_img():#1.update img func
        filepath=filedialog.askopenfilename() #2.show filename/path
        shutil.copy(filepath,f'{cust_tup[0]}.jpg')#show window then select images
        img_profile=Image.open(f'{cust_tup[0]}.jpg').resize((150,100))#3.select image but again open window by default show old image 
        img_profilepic=ImageTk.PhotoImage(img_profile,master=root)
        lb1_profilepic=Label(frm,image=img_profilepic)
        lb1_profilepic.image=img_profilepic
        lb1_profilepic.place(relx=0,rely=.1)

    if os.path.exists(f'{cust_tup[0]}.jpg'):#4.if customer image change show updated image
        img_profile=Image.open(f'{cust_tup[0]}.jpg').resize((150,100))
    else: #5.otherwise by default image show
        img_profile=Image.open(r"C:\Users\PC\Downloads\default.jpg").resize((150,100))
    img_profilepic=ImageTk.PhotoImage(img_profile,master=root)
    lb1_profilepic=Label(frm,image=img_profilepic)
    lb1_profilepic.image=img_profilepic
    lb1_profilepic.place(relx=0,rely=.1)

    btn_updatepic=Button(frm,text='🔁',bg="#C6D4EB",bd=5,command=update_img)
    btn_updatepic.place(relx=.13,rely=.21)

    btn_updatepic=Button(frm,text='View Details',bg="#54698B",bd=5,font=
                         ('arial',14,'bold'),width=16,command=view)#7
    btn_updatepic.place(relx=.0,rely=.3)
    btn_updatepic=Button(frm,text='Edit Details',bg="#4AF4B8",bd=5,font=
                         ('arial',14,'bold'),width=16,command=Edit_Details)#8
    btn_updatepic.place(relx=.0,rely=.4)
    btn_updatepic=Button(frm,text='Deposit Amt.',bg="#D35E74",bd=5,font=
                         ('arial',14,'bold'),width=16,command=Deposit)#9
    btn_updatepic.place(relx=.0,rely=.5)
    btn_updatepic=Button(frm,text='Withdraw Amt.',bg="#4DA562",bd=5,font=
                         ('arial',14,'bold'),width=16,command=Withdraw)#10
    btn_updatepic.place(relx=.0,rely=.6)
    btn_updatepic=Button(frm,text='Transfer Amt.',bg="#ABC731",bd=5,font=
                         ('arial',14,'bold'),width=16,command=Transfer)#11
    btn_updatepic.place(relx=.0,rely=.7)
    btn_updatepic=Button(frm,text='View History',bg="#34B434",bd=5,font=
                         ('arial',14,'bold'),width=16,command=History)#12
    btn_updatepic.place(relx=.0,rely=.8)


def admin_frame():
    def cancel():
        frm.destroy()
        admin_frame()
    frm=Frame(root,highlightbackground='black',highlightthickness=2)
    frm.configure(bg="#40D95C")
    frm.place(relx=0,rely=.20,relwidth=1,relheight=.90) 
    def logout():
        frm.destroy()
        main_frame()
    def open():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#538CD3")
        ifrm.place(relx=.1,rely=.16,relwidth=.75,relheight=.70) 

        def save():
            uname=e_name.get()
            uemail=e_mail.get()
            umob=e_mobile.get()
            uadh=e_adh.get()
            upan=e_pan.get()
            uadhar=e_adr.get()
            udob=e_dob.get()
            ubal=0
            upass=generator.generate_password()
            uopendate=time.strftime("%a-%b-%y %r")

            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            query='insert into account values(?,?,?,?,?,?,?,?,?,?,?)'
            curobj.execute(query,(None,uname,upass,uadhar,upan,uemail,umob,ubal,uadh,
                                  udob,uopendate))
            conobj.commit()
            conobj.close()
            messagebox.showinfo('Message','account opened successfully')
            e_name.delete(0,"end")
            e_name.focus()
            e_mail.delete(0,"end")
            e_mobile.delete(0,"end")
            e_adh.delete(0,"end")
            e_pan.delete(0,"end")
            e_adr.delete(0,"end")
            e_dob.delete(0,"end")

            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            query='select max(acno) from account'
            curobj.execute(query)
            uacn=curobj.fetchone()[0]

            usub="Account Opened in ABC Bank"
            utext=f'''Dear {uname},
            We have suuccessfully opened your account in our bank'
            your acn={uacn}
            your pass={upass}
            Thanks
            ABC bank,noida'''
            try:
                mailing.send_acn_cred(uemail,usub,utext)
                messagebox.showinfo("Account","Credential has been sent to your mail")
            except:
                msg="Something went wrong kindly check internet connectivity"
                messagebox.showerror("Account",msg)

        lb1_title=Label(ifrm,text='This open account screen',font=('arial',13,'bold'),bg='skyblue')
        lb1_title.pack()
        lb1_name=Label(ifrm,text='Name',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_name.place(relx=.1,rely=.1)

        e_name=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_name.place(relx=.1,rely=.2)

        lb1_email=Label(ifrm,text='Email',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_email.place(relx=.1,rely=.3)

        e_mail=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_mail.place(relx=.1,rely=.4)

        lb1_Mobile=Label(ifrm,text='Mobile',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_Mobile.place(relx=.1,rely=.5)
        e_mobile=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_mobile.place(relx=.1,rely=.6)

        lb1_adh=Label(ifrm,text='Address',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_adh.place(relx=.1,rely=.7)
        e_adh=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_adh.place(relx=.1,rely=.8)

        lb1_pan=Label(ifrm,text='Pan',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_pan.place(relx=.6,rely=.1)
        e_pan=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_pan.place(relx=.6,rely=.2)

        lb1_adr=Label(ifrm,text='Aadhar',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_adr.place(relx=.6,rely=.3)
        e_adr=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_adr.place(relx=.6,rely=.4)

        def open_calendar(): #3.def open calendar
            top=Toplevel(ifrm)
            top.title("Select Date")
            top.geometry("200x200+800+300")
            top.grab_set()   #make the calendar window
            
            #create a calendar widget
            cal=Calendar(top,selectmode='day',year=date.today().year,
                         month=date.today().month,day=date.today().day,
                         date_pattern='dd-mm-yyyy')
            cal.pack(pady=10)

            #function to get the selected date
            def pick_date():
                selected= cal.get_date()
                e_dob.delete(0,'end')
                e_dob.insert(0,selected)
                top.destroy()

            Button(top,text="select",command=pick_date).pack(pady=5)
        
        btn=Button(ifrm,text="📆",command=open_calendar)
        btn.place(relx=.85,rely=.6)
        lb1_dob=Label(ifrm,text='D.O.B',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_dob.place(relx=.6,rely=.5)
        e_dob=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_dob.place(relx=.6,rely=.6)
        
        Btn_save=Button(ifrm,text="SAVE",bd=5,font=('arial',12,'bold'),
                      bg="#6984AE",command=save)
        Btn_save.place(relx=.7,rely=.8)
        Btn_reset=Button(ifrm,text="RESET",bd=5,font=('arial',12,'bold'),
                      bg="#6984AE")
        Btn_reset.place(relx=.8,rely=.8)
       
        btn_back=Button(frm,text="❌",bd=3,bg='red',fg='white',font=('arial',8)
                    ,command=cancel)
        btn_back.place(relx=.83,rely=.16)            

    def close():
        def cancel():
            frm.destroy()
            admin_frame()
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#538CD3")
        ifrm.place(relx=.1,rely=.16,relwidth=.75,relheight=.70) 

        def send_otp():
            uacn=e_acn.get()
            conobj=sqlite3.connect (database="bank.sqlite")
            curobj=conobj.cursor()
            query='select name,email,password from account where acno=?'
            curobj.execute(query,(uacn,))
            row=curobj.fetchone()
            if row==None:
                messagebox.showerror("view","Record not found")
            else:
               otp=generator.generate_Otp()
               utext=f'''Dear {row[0]},
            Kindly share otp{otp}with bank to close your account in our bank.
            Thanks
            ABC bank,noida'''
               conobj.close()
            try:
                mailing.send_close_otp(row[1],"otp to close account",utext)
                messagebox.showinfo("Account","Accounts has been sent to customer mail")
                
                attempt=1
                while attempt<=3:
                    uotp=simpledialog.askstring("OTP","Enter otp")
                    if str(otp)==uotp:
                        conobj=sqlite3.connect(database="bank.sqlite")
                        curobj=conobj.cursor()
                        query="delete from account where acno=?"
                        curobj.execute(query,(uacn,))
                        conobj.commit()
                        conobj.close()
                        messagebox.showinfo("close","Account Closed")
                        break
                    else:
                        messagebox.showerror("close","Invalid OTP")
                        attempt+=1
                        if attempt==4:
                            messagebox.showerror("close","max attempts completed" )

            except:
                msg="Something went wrong kindly check internet connectivity or mail id"
                messagebox.showerror("Account",msg)
            

        lb1_title=Label(ifrm,text='This close account screen',font=('arial',20,'bold'),
                  bg='skyblue')
        lb1_title.pack()
        lb1_acn=Label(ifrm,text='ACCOUNT NO.',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_acn.place(relx=.2,rely=.2)
        e_acn=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_acn.place(relx=.2,rely=.3)
    
        Btn_otp=Button(ifrm,text="SEND OTP",bd=5,font=('arial',8,'bold'),
                      bg="#6984AE",command=send_otp)
        Btn_otp.place(relx=.4,rely=.6)

        btn_back=Button(frm,text="❌",bd=3,bg='red',fg='white',font=('arial',8)
                    ,command=cancel)
        btn_back.place(relx=.83,rely=.16)  
        

    def view():
        def cancel():
            frm.destroy()
            admin_frame()
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.configure(bg="#538CD3")
        ifrm.place(relx=.1,rely=.16,relwidth=.75,relheight=.70)

        def view_customer():
            uacn=e_acn.get()
            conobj=sqlite3.connect (database="bank.sqlite")
            curobj=conobj.cursor()
            query='select * from account where acno=?'
            curobj.execute(query,(uacn,))
            row=curobj.fetchone()
            if row==None:
                messagebox.showerror("view","Record not found")
            else:
                msg=f'''Name=>{row[1]}
                Bal=>{row[7]}
                Mob=>{row[6]}
                Email=>{row[5]}
                Open date=>{row[10]}
                Adhar=>{row[3]}'''
                messagebox.showinfo("View",msg)
            conobj.close()

        lb1_title=Label(ifrm,text='This view account screen',font=('arial',20,'bold'),
                  bg='skyblue')
        lb1_title.pack()

        lb1_acn=Label(ifrm,text='ACCOUNT NO.',font=('arial',10,'bold'),bg='white',bd=5)
        lb1_acn.place(relx=.2,rely=.2)
        e_acn=Entry(ifrm,font=('arial',14,'bold'),bg='white',bd=5)
        e_acn.place(relx=.2,rely=.3)
        Btn_view=Button(ifrm,text="VIEW",bd=5,font=('arial',10,'bold'),
                      bg="#6984AE",command=view_customer)
        Btn_view.place(relx=.38,rely=.40)
        btn_back=Button(frm,text="❌",bd=3,bg='red',fg='white',font=('arial',8)
                    ,command=cancel)
        btn_back.place(relx=.83,rely=.16)  
    
    lb1_wel=Label(frm,text='Welcome Admin  ',font=('arial',20,'bold'),
                  bg='skyblue')
    lb1_wel.place(relx=0,rely=0) 
    Btn_logout=Button(frm,text="Logout",bd=5,font=('arial',12,'bold'),
                      bg="#C6D4EB",command=logout)
    Btn_logout.place(relx=.94,rely=.0)
    Btn_logout=Button(frm,text="Open Account",bd=5,font=('arial',12,'bold'),
                      bg="#25A46B",fg='white',command=open)
    Btn_logout.place(relx=.2,rely=.10)
    Btn_Close=Button(frm,text=" Close Account",bd=5,font=('arial',12,'bold'),
                     bg="#DBD223",fg='white',command=close)
    Btn_Close.place(relx=.4,rely=.10)
    Btn_View=Button(frm,text=" View Account",bd=5,font=('arial',12,'bold'),
                    bg="#9935CB",fg='white',command=view)
    Btn_View.place(relx=.6,rely=.10)

def main_frame():
    def refresh_captcha():
        nonlocal gen_captcha
        gen_captcha=generator.generate_captcha()
        lb1_captcha.config(text=gen_captcha)

    def call_fp_frame(): 
       frm.destroy() 
       fp_frame()

    def reset():
        e_acn.delete(0,"end")
        e_acn.focus()
        e_pas.delete(0,"end")
        e_captcha.delete(0,"end")

    def login():
        utype=cb_user.get()
        uacn=e_acn.get()
        upass=e_pas.get()
        ucaptcha=e_captcha.get()

        if len(uacn)==0:#1.if acn not fill show this messagebox
            messagebox.showerror("LOGIN","Acn can't be empty")
            return
        if len(upass)==0:#2.if pass not fill show this messagebox
            messagebox.showerror("LOGIN","Password can't be empty")
            return
        
        if ucaptcha!=gen_captcha.replace(' ',''):
            messagebox.showerror("Capctha","Invalid Captcha")
            return
            
        if utype=="admin"and uacn=='-1' and upass=='Admin':
            frm.destroy()
            admin_frame()
        elif utype=="customer":
            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            query='select * from account where acno=? and password=?'
            curobj.execute(query,(uacn,upass))
            tup=curobj.fetchone()
            if tup==None:
                messagebox.showerror("Login","Invalid acn/pass")
            frm.destroy()
            customer_frame(tup)
        else:
            messagebox.showerror("Login","Invalid user type")
    frm=Frame(root,highlightbackground='black',highlightthickness=2)
    frm.configure(bg='#D6B167')
    frm.place(relx=0,rely=.23,relwidth=1,relheight=.70)

    lb1_user=Label(frm,text='  USER TYPE   ',font=('arial',20,'bold'),bg='skyblue')
    lb1_user.place(relx=.20,rely=.10) 

    cb_user=Combobox(frm,values=['customer','admin'],font=('arial',15 ,'bold'))
    cb_user.current(0) 
    cb_user.place(relx=.4,rely=.1)

    gen_captcha=generator.generate_captcha() 
    lb1_captcha=Label(frm,text=gen_captcha,width=10,font=('arial',20,'bold'),bg='black',fg='white')
    lb1_captcha.place(relx=.45,rely=.42) 

    lb1_user_captcha=Label(frm,text="    Captcha    ",font=('arial',20,'bold'),bg='skyblue')
    lb1_user_captcha.place(relx=.20,rely=.55) 
    e_captcha=Entry(frm,font=('arial',15,'bold'),bd=5)
    e_captcha.place(relx=.4,rely=.55)
    
    btn_refresh=Button(frm,text="refresh",bd=3,font=('arial',13),command=refresh_captcha) #create refresh button
    btn_refresh.place(relx=.6,rely=.42)
    
    btn_login=Button(frm,text="LOGIN",bd=4,font=('arial',10,'bold'),bg="skyblue",
                     command=login)
    btn_login.place(relx=.43,rely=.67)
    btn_reset=Button(frm,text="RESET",bd=4,font=('arial',10,'bold'),bg="skyblue",command=reset)
    btn_reset.place(relx=.50,rely=.67)
    btn_fp=Button(frm,text="FORGOT PASSWORD",bd=4,font=('arial',13,'bold')
                  ,bg="skyblue",command=fp_frame)# fg click pe new frame 
    btn_fp.place(relx=.42,rely=.75)

    lb1_acn=Label(frm,text='ACCOUNT NO.',font=('arial',20,'bold'),bg='skyblue')
    lb1_acn.place(relx=.2,rely=.20)

    e_acn=Entry(frm,font=('arial',15,'bold'),bd=5)
    e_acn.place(relx=.4,rely=.2)

    lb1_pass=Label(frm,text='  PASSWORD  ',font=('arial',20,'bold'),bg='skyblue')
    lb1_pass.place(relx=.20,rely=.30)
    e_pas=Entry(frm,font=('arial',15,'bold'),bd=5,show='*')
    e_pas.place(relx=.4,rely=.3)

title=Label(root,text="Banking Automation",font=('arial',30,'bold','underline'),bg="skyblue")
title.pack()

lb_date=Label(root,text='',font=('arial',15,'bold'),bg='skyblue',fg='green')
lb_date.pack()
update_time()

img=Image.open(r"C:\Users\PC\Downloads\logo.jpg").resize((300,100)) #import image
img_pil=ImageTk.PhotoImage(img,master=root) #convert in tk image 
lb1_logo=Label(root,image=img_pil)#image in window b
lb1_logo.place(relx=0,rely=0)
update_logo()
lb1_footer=Label(root,text='Developed by:PRIYA\n📞7567585886'
                 ,font=('arial',12,'bold'),bg='skyblue')
lb1_footer.pack(side='bottom')

main_frame()
root.mainloop()